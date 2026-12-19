#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""카탈로그(tools/laws/catalog.json)의 법령을 국가법령정보센터에서 받아 sources/laws/ 에 저장하거나, 최신 여부를 확인한다.

usage:
  python -I tools/laws/fetch_laws.py [컬렉션id ...]          # 받기 (기본: 전부)
  python -I tools/laws/fetch_laws.py --check [컬렉션id ...]  # 받지 않고 현행 판본과 manifest 비교 → 바뀐 법령 보고 (종료 코드 1)
  python -I tools/laws/fetch_laws.py --force [컬렉션id ...]  # 판본이 같아도 전부 다시 받기

저장
  sources/laws/<컬렉션>/<level>.json  : 법령명·판본정보·제목(편장절관)·조문·별표 목록
  sources/laws/<컬렉션>/<level>.addenda.txt : 부칙 원문(스킬에는 넣지 않음, 경과조치 확인용)
  sources/laws/<컬렉션>/annex/<level>-<별표id>.txt : 별표 PDF 의 텍스트 추출본(표는 줄 구조가 깨질 수 있음)
  sources/laws/<컬렉션>/img/<flSeq>.gif : 본문 속 산식 이미지(조문 텍스트에는 '[이미지 flSeq=N]' 으로 남음, 전사는 tools/laws/image_text.json)
  sources/laws/manifest.json : 법령별 lsiSeq·공포번호·공포일·시행일·확인일(fetched)·본문 해시

중단·재개
  모든 파일은 임시 파일+os.replace 로 원자적으로 쓰고, manifest 는 법령 하나를 끝낼 때마다 갱신한다.
  sources/laws/.fetch_laws.state.json(로컬 전용, git 제외)에 법령별 판본 식별자와 쓴 파일의 sha256 을 기록한다.
  다시 실행하면 현행 판본(lawgo.resolve)은 매번 확인하되, 판본이 같고 저장본 해시가 맞는 본문·별표는 다시 받지 않는다.
  --force 는 저장본을 무시하고 본문·이미지·별표를 모두 다시 받는다.
"""

import datetime
import hashlib
import json
import os
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lawgo

ROOT = pathlib.Path(__file__).resolve().parents[2]
CAT = json.loads((ROOT / "tools" / "laws" / "catalog.json").read_text(encoding="utf-8"))
SRC = ROOT / "sources" / "laws"
MAN = SRC / "manifest.json"
STATE_NAME = ".fetch_laws.state.json"
FAILED = "(PDF 텍스트 추출 실패"


def write_atomic(path, data):
    """Replace path with data; an interruption leaves either the old or the new file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    try:
        with open(tmp, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    finally:
        if tmp.exists():
            tmp.unlink()


def wbytes(path, text):
    write_atomic(path, text.encode("utf-8"))


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def today():
    return datetime.date.today().isoformat()


def dump_manifest(man):
    return json.dumps(dict(sorted(man.items())), ensure_ascii=False, indent=1) + "\n"


def pdf_text(data):
    import pymupdf

    doc = pymupdf.open(stream=data, filetype="pdf")
    return "\n".join(p.get_text() for p in doc)


def body_text(d, r, p):
    out = dict(
        name=d["name"],
        level=d["level"],
        label=d["label"],
        **r,
        headings=p["headings"],
        articles=p["articles"],
        annexes=p["annexes"],
    )
    return json.dumps(out, ensure_ascii=False, indent=1) + "\n"


def articles_hash(articles):
    return hashlib.sha256(
        json.dumps(articles, ensure_ascii=False).encode()
    ).hexdigest()[:16]


def manifest_entry(d, r, p):
    return dict(
        name=d["name"],
        lsId=r["lsId"],
        lsiSeq=r["lsiSeq"],
        ancNo=r["ancNo"],
        ancYd=r["ancYd"],
        efYd=r["efYd"],
        fetched=today(),
        articles=len(p["articles"]),
        annexes=len(p["annexes"]),
        sha256=articles_hash(p["articles"]),
    )


def same_version(old, r):
    """The manifest records this exact current version (written only after all its files)."""
    return bool(old) and all(
        old.get(k) == r[k] for k in ("lsiSeq", "efYd", "ancYd", "ancNo")
    )


def stored_body(body_path, add_path, d, r, files, trusted, old):
    """Return (lsId, parsed) saved for exactly this version, or None when it must be fetched."""
    try:
        raw, add = body_path.read_bytes(), add_path.read_bytes()
        body = json.loads(raw)
        addenda = add.decode("utf-8")
    except (OSError, ValueError):
        return None
    rel_b, rel_a = (x.relative_to(SRC).as_posix() for x in (body_path, add_path))
    if rel_b in files:
        if files[rel_b] != sha256(raw) or files.get(rel_a) != sha256(add):
            return None
    elif not trusted:
        return None
    if (
        not isinstance(body, dict)
        or not isinstance(body.get("lsId"), str)
        or not addenda.endswith("\n")
    ):
        return None
    p = dict(
        headings=body.get("headings"),
        articles=body.get("articles"),
        annexes=body.get("annexes"),
        addenda=addenda[:-1],
    )
    r2 = dict(r, lsId=body["lsId"])
    # The saved bytes must be exactly what this version's fetch would write.
    if body_text(d, r2, p).encode("utf-8") != raw:
        return None
    if rel_b not in files and (
        old.get("sha256") != articles_hash(p["articles"])
        or old.get("lsId") != body["lsId"]
    ):
        return None
    files[rel_b], files[rel_a] = sha256(raw), sha256(add)
    return body["lsId"], p


def annex_done(path, key, files, trusted):
    try:
        data = path.read_bytes()
    except OSError:
        return False
    if data.startswith(FAILED.encode("utf-8")):
        return False  # 추출 실패본은 매번 다시 시도한다.
    if key in files:
        return files[key] == sha256(data)
    if trusted:
        files[key] = sha256(data)
    return trusted


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    check = "--check" in sys.argv
    force = "--force" in sys.argv
    man = json.loads(MAN.read_text(encoding="utf-8")) if MAN.exists() else {}
    state_path = SRC / STATE_NAME
    try:
        state = {} if force else json.loads(state_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        state = {}

    def save_state():
        write_atomic(
            state_path,
            (
                json.dumps(state, ensure_ascii=False, indent=1, sort_keys=True) + "\n"
            ).encode("utf-8"),
        )

    changed = []
    for c in CAT["collections"]:
        if args and c["id"] not in args:
            continue
        for d in c["docs"]:
            key = f"{c['id']}/{d['level']}"
            r = lawgo.resolve(d["name"])
            old = man.get(key, {})
            if check:
                if (old.get("lsiSeq"), old.get("efYd")) != (r["lsiSeq"], r["efYd"]):
                    changed.append(
                        (
                            key,
                            d["name"],
                            old.get("efYd"),
                            r["efYd"],
                            old.get("lsiSeq"),
                            r["lsiSeq"],
                        )
                    )
                continue
            entry = state.get(key)
            if (
                not isinstance(entry, dict)
                or entry.get("identity") != r
                or not isinstance(entry.get("files"), dict)
            ):
                entry = state[key] = dict(identity=dict(r), files={})
            files = entry["files"]
            # Body+addenda and annexes are reused only through this pass's hashes or a manifest entry
            # for the same version; any doubt falls back to fetching.
            trusted = not force and same_version(old, r)
            body_path = SRC / c["id"] / f"{d['level']}.json"
            add_path = SRC / c["id"] / f"{d['level']}.addenda.txt"
            got = (
                None
                if force
                else stored_body(body_path, add_path, d, r, files, trusted, old)
            )
            if got:
                r["lsId"], p = got
            else:
                trusted = False
                files.clear()
                page = lawgo.fetch_body(r["lsiSeq"], r["efYd"])
                lawgo.verify_body(page, d["name"], r["lsiSeq"], r["efYd"])
                r["lsId"] = lawgo.hidden(page, "lsId")
                p = lawgo.parse(page)
                # Addenda first: the body file, written last, commits the pair.
                for path, text in (
                    (add_path, p["addenda"] + "\n"),
                    (body_path, body_text(d, r, p)),
                ):
                    wbytes(path, text)
                    files[path.relative_to(SRC).as_posix()] = sha256(
                        text.encode("utf-8")
                    )
            save_state()
            for fl in sorted(
                {
                    m
                    for a in p["articles"]
                    for input_line in a["lines"]
                    for m in re.findall(r"\[이미지 flSeq=(\d+)\]", input_line)
                }
            ):
                img = SRC / c["id"] / "img" / f"{fl}.gif"
                if not img.exists():  # flSeq 는 파일 고유 번호라 내용이 바뀌지 않는다.
                    write_atomic(img, lawgo.download(fl, r["lsiSeq"]))
            for a in p["annexes"]:
                if a["title"].startswith("[별표") and a["pdf"]:
                    path = SRC / c["id"] / "annex" / f"{d['level']}-{a['id']}.txt"
                    akey = f"{path.relative_to(SRC).as_posix()}?flSeq={a['pdf']}"
                    if not force and annex_done(path, akey, files, trusted):
                        continue
                    try:
                        txt = pdf_text(lawgo.download(a["pdf"], r["lsiSeq"]))
                    except Exception as e:
                        txt = f"{FAILED}: {e})"
                    wbytes(path, txt)
                    if txt.startswith(FAILED):
                        files.pop(akey, None)
                    else:
                        files[akey] = sha256(txt.encode("utf-8"))
                    save_state()
            save_state()
            man[key] = manifest_entry(d, r, p)
            wbytes(MAN, dump_manifest(man))
            print(
                f"{key}: {d['name']} lsiSeq={r['lsiSeq']} 시행 {r['efYd']} 조문 {len(p['articles'])} 별표·서식 {len(p['annexes'])}"
                + (" (저장본 재사용)" if got else ""),
                flush=True,
            )
    if check:
        if changed:
            print("바뀐 법령 (key | 법령명 | 시행일 기존→현행 | lsiSeq 기존→현행):")
            for x in changed:
                print(" | ".join(map(str, x)))
            return 1
        print("모든 법령이 manifest 와 같은 현행 판본입니다.")
        return 0
    wbytes(MAN, dump_manifest(man))
    return 0


if __name__ == "__main__":
    sys.exit(main())
