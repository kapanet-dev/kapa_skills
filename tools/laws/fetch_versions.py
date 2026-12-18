#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Fetch Korean law histories; --check reports changes and scheduled amendments without writing.

An interrupted write run resumes: documents finished in that run are recorded in
sources/laws/.fetch_versions.partial.json (local, git-ignored) with the manifest identity and
the sha256 of the written history, and are not requested again while both still match; their
date-dependent statuses are recomputed offline for the resume date (classify). The journal keeps
the union of selected collections and is removed only after a run without failures leaves every
document in that scope done; --force ignores it and fetches every document.
"""

import argparse
import datetime
import html
import json
import pathlib
import re
import sys
import time
import urllib.parse

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lawgo
from fetch_laws import SRC, MAN, CAT, wbytes, sha256

JOURNAL_NAME = ".fetch_versions.partial.json"


def norm(name):
    return re.sub(r"\s+", "", name)


def resolve_title(seq, ef):
    """Resolve each staged body independently; truncated prefixes are not identities."""
    body = lawgo.fetch_body(seq, ef)
    time.sleep(1)
    name = lawgo.hidden(body, "lsNm")
    if not name or name.endswith("..."):
        raise ValueError("연혁 전체 법령명 확인 실패")
    # Repealed historical bodies may have no parsed articles; title resolution
    # needs the verified response identity, not a nonempty article collection.
    lawgo.verify_identity(body, seq, ef)
    return name


def korea_today(now=None):
    """Korean legal calendar date; fixed UTC+9 needs no host tz database."""
    now = now if now is not None else datetime.datetime.now(datetime.timezone.utc)
    return now.astimezone(datetime.timezone(datetime.timedelta(hours=9))).date()


def parse_history(
    page, name, seq, today=None, anchor_ef=None, title_resolver=None, stored_versions=()
):
    today = today or korea_today().strftime("%Y%m%d")
    # Keep staged effective dates and all promulgation metadata in the cache key.
    fields = ("lsiSeq", "efYd", "ancYd", "ancNo", "kind")
    stored_titles = {}
    for row in stored_versions:
        title = row.get("name")
        if isinstance(title, str) and title.strip() and not title.endswith("..."):
            stored_titles.setdefault(tuple(row.get(k) for k in fields), set()).add(
                title
            )
    versions = []
    for item in re.findall(r"<li\b[^>]*>(.*?)</li>", page, re.S):
        call = re.search(r"lsViewLsHst2\((.*?)\)", item)
        if not call:
            continue
        vals = re.findall(r"'([^']*)'", html.unescape(call.group(1)))
        if len(vals) == 7:
            s, anc, no, ef, _, _, kind = vals
        elif len(vals) == 6:
            s, anc, no, ef, _, _ = vals
            label = re.search(r'<div class="subtit1_1">(.*?)</div>', item, re.S)
            kind_match = (
                re.search(r",\s*([가-힣]+)\s*\]$", lawgo._text(label.group(1)))
                if label
                else None
            )
            if not kind_match:
                raise ValueError("연혁 개정 유형 누락")
            kind = kind_match.group(1)
        else:
            raise ValueError("연혁 인자 형식 변경")
        title = re.search(r"<b>(.*?)</b>", item, re.S)
        if not title or not all(re.fullmatch(r"\d+", x) for x in (s, anc, no, ef)):
            raise ValueError("연혁 필수 필드 누락")
        shown = re.sub(r"^\d+\.\s*", "", lawgo._text(title.group(1)))
        if shown.endswith("..."):
            titles = stored_titles.get((s, ef, anc, no, kind), set())
            # A changed visible prefix or ambiguous stored title needs a live check.
            cached = next(iter(titles)) if len(titles) == 1 else None
            if cached and norm(cached).startswith(norm(shown[:-3])):
                shown = cached
            else:
                shown = (title_resolver or resolve_title)(s, ef)
        same = norm(shown) == norm(name)
        versions.append(
            dict(
                lsiSeq=s,
                efYd=ef,
                ancYd=anc,
                ancNo=no,
                name=name if same else shown,
                kind=kind,
                status="past" if same else "predecessor",
            )
        )
    return classify(versions, name, seq, today, anchor_ef)


def classify(versions, name, seq, today, anchor_ef=None):
    """Order rows and assign date-dependent statuses; rows start as past/predecessor."""
    anchor = [
        v
        for v in versions
        if v["lsiSeq"] == seq
        and (v["efYd"] == anchor_ef if anchor_ef is not None else v["efYd"] <= today)
    ]
    if not anchor or not any(v["name"] == name for v in anchor):
        raise ValueError("연혁 법령명/현행 lsiSeq 불일치 (잘못된 lsId 가능)")
    # Same-day parallel amendments can have a larger lsiSeq than the
    # canonical current body; use the verified anchor to break that tie.
    versions.sort(
        key=lambda v: (
            v["efYd"],
            v["ancYd"],
            v["lsiSeq"] == seq and v["efYd"] == anchor_ef,
            int(v["lsiSeq"]),
        ),
        reverse=True,
    )
    active = False
    repealed = False
    for v in versions:
        if v["ancYd"] > today:
            raise ValueError("공포일이 미래인 연혁")
        # A future row in this lsId lineage is an amendment, even if renamed.
        if v["efYd"] > today:
            v["status"] = "scheduled"
        elif not active and lawgo.is_repeal(v["kind"]):
            v["status"] = "repealed"
            active = True
            repealed = True
        elif repealed:
            v["status"] = "past"
        elif v["status"] == "predecessor":
            continue
        elif not active:
            v["status"] = "current"
            active = True
    return versions


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("collections", nargs="*", choices=None)
    parser.add_argument("--check", action="store_true")
    parser.add_argument(
        "--force",
        action="store_true",
        help="ignore an interrupted run journal and fetch all",
    )
    args = parser.parse_args()
    known = {c["id"] for c in CAT["collections"]}
    if set(args.collections) - known:
        parser.error("unknown collection")
    man = json.loads(MAN.read_text(encoding="utf-8"))
    failures, changed, count, scheduled = [], [], 0, 0
    title_requests = 0
    journal_path = SRC / JOURNAL_NAME
    selected = sorted(args.collections or known)
    journal = dict(started=korea_today().isoformat(), scope=selected, done={})
    if not args.check and not args.force:
        try:
            loaded = json.loads(journal_path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict) and isinstance(loaded.get("done"), dict):
                journal = loaded
                old_scope = loaded.get("scope")
                # A journal without a scope predates scoping; keep it until a full run finishes.
                old_scope = old_scope if isinstance(old_scope, list) else sorted(known)
                journal["scope"] = sorted((set(old_scope) & known) | set(selected))
                print(
                    f"resuming run started {journal.get('started')}: {len(journal['done'])} documents done "
                    "(--force to restart)",
                    flush=True,
                )
        except (OSError, ValueError):
            pass

    def identity(meta):
        return [meta.get("lsiSeq"), meta.get("efYd"), meta.get("lsId")]

    def finished(key, meta, path):
        rec = journal["done"].get(key)
        if (
            args.check
            or not isinstance(rec, dict)
            or rec.get("identity") != identity(meta)
        ):
            return None
        try:
            return rec if rec.get("sha256") == sha256(path.read_bytes()) else None
        except OSError:
            return None

    def live_title(seq, ef):
        nonlocal title_requests
        title_requests += 1
        return resolve_title(seq, ef)

    for c in CAT["collections"]:
        if args.collections and c["id"] not in args.collections:
            continue
        for d in c["docs"]:
            key = f"{c['id']}/{d['level']}"
            try:
                meta = man[key]
                path = SRC / c["id"] / "versions" / f"{d['level']}.json"
                rec = finished(key, meta, path)
                versions = None
                if rec:
                    # Reuse the fetched rows, but classify them for today: a resume on a later
                    # date must not keep statuses that a scheduled amendment or repeal changed.
                    try:
                        stored = json.loads(path.read_text(encoding="utf-8"))
                        rows = [
                            dict(
                                v,
                                status="past"
                                if norm(v["name"]) == norm(d["name"])
                                else "predecessor",
                            )
                            for v in stored["versions"]
                        ]
                        versions = classify(
                            rows,
                            d["name"],
                            meta["lsiSeq"],
                            korea_today().strftime("%Y%m%d"),
                            meta["efYd"],
                        )
                    except (OSError, ValueError, KeyError, TypeError, AttributeError):
                        versions = None
                if versions is not None:
                    result = dict(
                        lsId=stored["lsId"],
                        name=d["name"],
                        fetched=korea_today().isoformat(),
                        versions=versions,
                    )
                    text = json.dumps(result, ensure_ascii=False, indent=1) + "\n"
                    moved = versions != stored["versions"]
                    if text.encode("utf-8") != path.read_bytes():
                        wbytes(path, text)
                    if rec.get("changed") or moved:
                        changed.append(key)
                        print(f"CHANGED {key}")
                    for v in versions:
                        if v["status"] == "scheduled":
                            scheduled += 1
                            print(
                                f"SCHEDULED {key} {v['lsiSeq']} 공포 {v['ancYd']} 시행 {v['efYd']} — 부칙·경과조치 확인 필요"
                            )
                    journal["done"][key] = dict(
                        rec,
                        sha256=sha256(text.encode("utf-8")),
                        changed=bool(rec.get("changed") or moved),
                    )
                    wbytes(
                        journal_path,
                        json.dumps(
                            journal, ensure_ascii=False, indent=1, sort_keys=True
                        )
                        + "\n",
                    )
                    count += 1
                    print(
                        f"SKIP {key}: done in this run; statuses reclassified for today",
                        flush=True,
                    )
                    continue
                # Read identifiers from the actual body, never infer lsId from lsiSeq.
                page = lawgo.fetch_body(meta["lsiSeq"], meta["efYd"])
                time.sleep(1)
                lawgo.verify_body(page, d["name"], meta["lsiSeq"], meta["efYd"])
                law_id = lawgo.hidden(page, "lsId")
                if not re.fullmatch(r"\d{6}", law_id):
                    raise ValueError("invalid lsId")
                if meta.get("lsId", law_id) != law_id:
                    raise ValueError("manifest lsId mismatch")
                if not args.check:
                    meta["lsId"] = law_id
                    wbytes(
                        MAN,
                        json.dumps(
                            dict(sorted(man.items())), ensure_ascii=False, indent=1
                        )
                        + "\n",
                    )
                data = urllib.parse.urlencode(
                    dict(lsiSeq=meta["lsiSeq"], lsId=law_id, chrClsCd="010202")
                ).encode()
                history = lawgo._get(lawgo.BASE + "/LSW/lsHstListR.do", data).decode(
                    "utf-8", "replace"
                )
                time.sleep(1)
                old = (
                    json.loads(path.read_text(encoding="utf-8"))
                    if path.exists()
                    else {}
                )
                versions = parse_history(
                    history,
                    d["name"],
                    meta["lsiSeq"],
                    anchor_ef=meta["efYd"],
                    title_resolver=live_title,
                    stored_versions=old.get("versions", ())
                    if old.get("lsId") == law_id
                    else (),
                )
                result = dict(
                    lsId=law_id,
                    name=d["name"],
                    fetched=korea_today().isoformat(),
                    versions=versions,
                )
                if old.get("versions") != versions or old.get("lsId") != law_id:
                    changed.append(key)
                    print(f"CHANGED {key}")
                for v in versions:
                    if v["status"] == "scheduled":
                        scheduled += 1
                        print(
                            f"SCHEDULED {key} {v['lsiSeq']} 공포 {v['ancYd']} 시행 {v['efYd']} — 부칙·경과조치 확인 필요"
                        )
                if not args.check:
                    text = json.dumps(result, ensure_ascii=False, indent=1) + "\n"
                    wbytes(path, text)
                    meta["lsId"] = law_id
                    wbytes(
                        MAN,
                        json.dumps(
                            dict(sorted(man.items())), ensure_ascii=False, indent=1
                        )
                        + "\n",
                    )
                    journal["done"][key] = dict(
                        identity=identity(meta),
                        sha256=sha256(text.encode("utf-8")),
                        changed=key in changed,
                    )
                    wbytes(
                        journal_path,
                        json.dumps(
                            journal, ensure_ascii=False, indent=1, sort_keys=True
                        )
                        + "\n",
                    )
                count += 1
                print(f"OK {key}: {len(versions)} versions", flush=True)
            except Exception as exc:
                failures.append(key)
                print(f"FAIL {key}: {exc}", flush=True)
    scope_keys = {
        f"{c['id']}/{d['level']}"
        for c in CAT["collections"]
        if c["id"] in journal.get("scope", ())
        for d in c["docs"]
    }
    if (
        not args.check
        and not failures
        and journal_path.exists()
        and scope_keys <= set(journal["done"])
    ):
        journal_path.unlink()
    print(f"live title requests: {title_requests}")
    print(f"documents: {count}; changed: {len(changed)}; failures: {len(failures)}")
    return 1 if failures or (args.check and changed) else 0


if __name__ == "__main__":
    sys.exit(main())
