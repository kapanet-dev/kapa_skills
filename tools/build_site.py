#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Stage tracked Markdown for MkDocs without modifying canonical documents."""

import argparse
from collections import defaultdict
import html
import json
from pathlib import Path
import posixpath
import re
import shutil
import subprocess
import sys
from urllib.parse import quote, unquote, urlsplit, urlunsplit

import yaml
from markdown.extensions.toc import slugify
from mkdocs.utils.meta import get_data, YAML_RE, SafeLoader

sys.path.insert(0, str(Path(__file__).resolve().parent))
from markdown_prose import prose_parts

ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/kapanet-dev/kapa_skills"
HEADER = "<!-- SPDX-License-Identifier: AGPL-3.0-only -->\n\n"
INLINE = re.compile(r"(!?\[[^\]\n]*\]\()(?P<url><[^>]+>|[^\s)]+)(?P<tail>[^\n)]*\))")
REFERENCE = re.compile(r"(?m)^( {0,3}\[[^\]\n]+\]:\s*)(?P<url><[^>]+>|\S+)")
HTML_URL = re.compile(r"(?P<prefix>\b(?:href|src)=[\"\x27])(?P<url>[^\"\x27]+)", re.I)


def tracked_files(root):
    data = subprocess.check_output(["git", "-C", str(root), "ls-files", "-z"])
    return {Path(p) for p in data.decode("utf-8").split("\0") if p}


def relative(target, source):
    return posixpath.relpath(target.as_posix(), source.parent.as_posix())


def rewrite_links(text, source, root, pages, tracked, broken):
    """Rewrite local Markdown/HTML/reference links, leaving code examples intact."""

    # Cache only mapped pages within this document. Keep diagnostics per occurrence.
    page_paths = {}

    def url(value):
        angled = value.startswith("<") and value.endswith(">")
        value = value[1:-1] if angled else value
        parts = urlsplit(html.unescape(value))
        if parts.scheme or parts.netloc or not parts.path:
            return "<" + value + ">" if angled else value
        raw = unquote(parts.path)
        if raw in page_paths:
            path = page_paths[raw]
        else:
            target = Path(
                posixpath.normpath(posixpath.join(source.parent.as_posix(), raw))
            )
            if raw.startswith("/") or target.as_posix().startswith("../"):
                broken.append(f"{source}: outside repository: {value}")
                return value
            if target in pages:
                path = quote(
                    relative(pages[target], pages.get(source, source)), safe="/.-_"
                )
                page_paths[raw] = path
            elif target in tracked and (root / target).is_file():
                if target.suffix.lower() in {
                    ".png",
                    ".jpg",
                    ".jpeg",
                    ".gif",
                    ".svg",
                    ".webp",
                }:
                    path = quote(
                        relative(target, pages.get(source, source)), safe="/.-_"
                    )
                else:
                    # Non-document source data/code is browsed on GitHub, never loaded as text.
                    path = REPO + "/blob/main/" + quote(target.as_posix(), safe="/.-_")
            else:
                broken.append(f"{source}: missing target: {value}")
                return value
        result = urlunsplit(("", "", path, parts.query, parts.fragment))
        return "<" + result + ">" if angled else result

    def prose(part):
        part = INLINE.sub(lambda m: m[1] + url(m["url"]) + m["tail"], part)
        part = REFERENCE.sub(lambda m: m[1] + url(m["url"]), part)
        return HTML_URL.sub(lambda m: m["prefix"] + url(m["url"]), part)

    # prose_parts intentionally protects HTML blocks; handle their attributes separately.
    return "".join(
        prose(part)
        if active
        else HTML_URL.sub(lambda m: m["prefix"] + url(m["url"]), part)
        if part.lstrip().startswith("<")
        else part
        for active, part in prose_parts(text)
    )


SKILL_CATEGORIES = {
    "appraisal-practice-standards": "실무기준",
    "assets": "물건별 감정평가",
    "income-and-loss": "수익·가치하락",
    "industrial": "산업 자산",
    "intangibles": "권리·무형자산",
    "movables": "동산·운송수단",
    "real-estate": "부동산",
    "foundations": "공통 기준",
    "overlays": "특칙",
    "compensation": "보상평가",
    "purpose": "목적별 감정평가",
    "workflows": "작업 절차",
    "laws": "관계법령",
    "rules": "읽기·갱신 규칙",
}


def skill_name(path, text, standard_titles):
    """Use the Korean subtitle, generated standard title, or law topic lead."""
    body, metadata = get_data(text)
    heading = re.search(r"(?m)^# ([^\n]+)\n(?:\n> ([^\n]+))?", body)
    if heading:
        title = heading[1].removeprefix(path.parent.name + " — ")
        if re.search("[가-힣]", title):
            return title
    if path in standard_titles:
        return standard_titles[path]
    if heading and heading[2] and re.search("[가-힣]", heading[2]):
        return heading[2].split(" — ", 1)[0]
    return metadata.get("description") or path.parent.name


def skill_index(skills, documents, collection_titles):
    groups = defaultdict(list)
    # The first row for each skill names its primary standard section.
    standards = documents.get(Path("appraisal-practice-standards/README.md"), "")
    standard_titles = {}
    for title, path in re.findall(
        r"(?m)^\| \[[^\n]+?\] \| ([^|\n]+) \| \[[^\n]+?\]\(([^\n)]+/SKILL\.md)\) \|$",
        standards,
    ):
        standard_titles.setdefault(
            Path("appraisal-practice-standards") / path, title.strip()
        )
    for path in sorted(skills):
        category = "/".join(path.parts[:-2]) or "입구"
        groups[category].append(path)
    labels = {**SKILL_CATEGORIES, **collection_titles}
    lines = [
        HEADER + "# 스킬 색인",
        "분류별 입구·작업 절차·내용 스킬. 원문과 판본을 함께 확인한다.",
    ]
    for category, paths in sorted(groups.items()):
        if category == "입구":
            heading = category
        else:
            label = " · ".join(labels.get(part, part) for part in category.split("/"))
            # Keep the fragments MkDocs used for the former path headings.
            heading = f"{label} {{ #{slugify(category, '-')} }}"
        lines += ["", "## " + heading, ""]
        for path in paths:
            title = skill_name(path, documents[path], standard_titles)
            label = html.escape(title).replace("[", "&#91;").replace("]", "&#93;")
            lines.append(f"- [{label}]({path.as_posix()}) · `{path.parent.name}`")
    return "\n".join(lines) + "\n"


def article_number(article_id):
    # a2-3 is 제2조의3; compare numeric components, not the raw key.
    return tuple(map(int, article_id.removeprefix("a").split("-")))


def law_index(index):
    lines = [
        HEADER + "# 법령·실무기준 색인",
        "수집된 현행 판본의 색인이다. 현시점의 법적 유효성을 보증하지 않는다. 법령별 조문 목록을 펼쳐 확인한다.",
    ]
    articles = defaultdict(list)
    for key, article in index["articles"].items():
        law_version, article_id = key.split("#", 1)
        articles[law_version].append((article_number(article_id), article))
    for law_id, law in sorted(
        index["laws"].items(), key=lambda pair: (pair[1]["collection"], pair[1]["name"])
    ):
        seq = law["current"]["lsiSeq"]
        entries = sorted(articles[f"law/{law_id}@{seq}"], key=lambda pair: pair[0])
        lines += [
            "",
            "## " + law["name"],
            "",
            f"시행일: {law['current']['efYd']} · lsiSeq: {seq} · [국가법령정보센터 원문](https://www.law.go.kr/LSW/lsInfoP.do?lsiSeq={seq})",
        ]
        if not entries:
            continue
        lines += [
            "",
            '<details markdown="1">',
            f"<summary>수록 조문 {len(entries)}개 보기</summary>",
            "",
        ]
        for (number, *suffix), article in entries:
            label = (
                f"제{number}조"
                + "".join(f"의{part}" for part in suffix)
                + " "
                + article["title"]
            )
            if article.get("deleted"):
                label += " (삭제)"
            lines.append(f"- [{label}]({article['skill']})")
        lines += ["", "</details>"]
    lines += [
        "",
        "## 감정평가 실무기준",
        "",
        '<details markdown="1">',
        f"<summary>수록 조항 {len(index['standards'])}개 보기</summary>",
        "",
    ]
    for key, section in sorted(index["standards"].items()):
        lines.append(
            f"- [{key.split('#', 1)[1]} {section['title']}]({section['skill']})"
        )
    lines += ["", "</details>"]
    return "\n".join(lines) + "\n"


LEGACY_PLAIN_FIELDS = {"description:", "annex:"}


def normalize_front_matter(text, source):
    """Use MkDocs metadata parsing, repairing invalid legacy scalar values."""
    text = text.removeprefix("﻿")
    match = YAML_RE.match(text)
    if not match:
        return text
    try:
        if isinstance(yaml.load(match[1], Loader=SafeLoader), dict):
            return text
    except yaml.YAMLError:
        pass
    # Default-deny: repair only the known legacy shape. The block has no blank lines, at least two
    # top-level keys, every non-indented line is a key or a comment, and every invalid value belongs
    # to a legacy plain-text field (description, annex). Anything else stays as body, as in MkDocs.
    block_lines = match[1].split("\n")[:-1]
    keys = [line for line in block_lines if re.match(r"[A-Za-z0-9_-]+:([ \t]|$)", line)]
    if (
        not block_lines
        or any(not line.strip() for line in block_lines)
        or len(keys) < 2
        or any(
            not line[0].isspace() and not line.startswith("#") and line not in keys
            for line in block_lines
        )
    ):
        return text
    repaired_lines = 0
    foreign_invalid = False

    def quote_invalid(m):
        # Quote only a value that is itself invalid YAML; valid values of any type stay byte-identical.
        nonlocal repaired_lines, foreign_invalid
        value = m[2].strip()
        if not value or value[0] in "'\"|>" or value.startswith("#"):
            return m[0]
        try:
            yaml.load("k: " + value, Loader=SafeLoader)
            return m[0]
        except yaml.YAMLError:
            if m[1] not in LEGACY_PLAIN_FIELDS:
                foreign_invalid = True
                return m[0]
            repaired_lines += 1
            return m[1] + " " + json.dumps(value, ensure_ascii=False)

    repaired = re.sub(
        r"^([A-Za-z0-9_-]+:)[ \t]+(.*)$", quote_invalid, match[1], flags=re.M
    )
    if not repaired_lines or foreign_invalid:
        # Not repairable metadata (e.g. a leading rule plus a Setext heading): MkDocs keeps it as body.
        return text
    text = text[: match.start(1)] + repaired + text[match.end(1) :]
    body, meta = get_data(text)
    if not meta:
        raise ValueError(f"{source}: invalid front matter")
    return text


def build(root=ROOT, output=None, strict=False):
    root = root.resolve()
    output = (output or root / ".site-src").resolve()
    # Only this dedicated, disposable staging directory may be removed.
    if output != root / ".site-src":
        raise ValueError("output must be the repository .site-src directory")
    if output.is_symlink():
        raise ValueError("staging directory must not be a symlink")
    tracked = tracked_files(root)
    markdown = sorted(
        p
        for p in tracked
        if p.suffix.lower() == ".md"
        and not any(part.startswith(".") for part in p.parts)
        and p.parts[0] not in {"packaging", "plugins"}
    )  # plugin packaging partition
    pages = {
        p: p.with_name("overview.md") if p.name == "README.md" else p for p in markdown
    }
    directories = {Path(".")}
    for p in markdown:
        directories.update(p.parents)
    generated = {}
    for directory in sorted(directories):
        readme = directory / "README.md"
        dest = pages[readme] if readme in pages else directory / "index.md"
        pages[directory] = dest
        if readme not in pages:
            children = [p for p in markdown if p.parent == directory]
            subdirs = sorted(
                d for d in directories if d != directory and d.parent == directory
            )
            generated[dest] = (
                HEADER
                + "# "
                + (directory.as_posix() if directory != Path(".") else "문서")
                + "\n\n"
                + "\n".join(
                    f"- [{p.name}]({relative(p, dest)})" for p in children + subdirs
                )
                + "\n"
            )
    skills = {p.parent.name: p for p in markdown if p.name == "SKILL.md"}
    graph = json.loads((root / "docs/graph.json").read_text(encoding="utf-8"))
    related = defaultdict(set)
    for edge in graph:
        if edge["src"] not in skills or edge["dst"] not in skills:
            raise ValueError(f"graph references unknown skill: {edge}")
        related[edge["src"]].add(edge["dst"])
        related[edge["dst"]].add(edge["src"])
    documents = {p: (root / p).read_text(encoding="utf-8-sig") for p in markdown}
    documents = {
        p: normalize_front_matter(text, p.as_posix()) for p, text in documents.items()
    }
    catalog = json.loads((root / "tools/laws/catalog.json").read_text(encoding="utf-8"))
    collection_titles = {item["id"]: item["title"] for item in catalog["collections"]}
    generated[Path("skills-index.md")] = skill_index(
        skills.values(), documents, collection_titles
    )
    generated[Path("law-index.md")] = law_index(
        json.loads((root / "docs/law-index.json").read_text(encoding="utf-8"))
    )
    # Root README links share the home's base directory. Keep its introduction, minus the self-link.
    intro = documents[Path("README.md")].split("\n## ", 1)[0]
    heading, _, intro = intro.partition("\n")
    intro = re.sub(
        r"(?m)^\[[^\n]+?\]\(https://kapanet-dev\.github\.io/kapa_skills/\) · ",
        "",
        intro,
    )
    tasks = "\n".join(
        [
            "- [실무자 안내](docs/PRACTITIONER.md)",
            "- [거래사례 비교표 만들기](docs/PRACTITIONER-COMPARABLES.md)",
            "- [시점수정 계산표 확인하기](docs/PRACTITIONER-TIME-ADJUSTMENT.md)",
        ]
    )
    start = documents[Path("00-kapa-start/SKILL.md")]
    description = get_data(start)[1].get("description")
    generated[Path("index.md")] = (
        HEADER
        + heading
        + "\n\n"
        + tasks
        + "\n\n"
        + intro.strip()
        + "\n\n## 업무별 시작\n\n"
        + (description + "\n\n" if description else "")
        + "\n".join(
            [
                "- [저장소 안내](README.md)",
                "- [업무별 시작 스킬](00-kapa-start/SKILL.md)",
                "- [스킬 목록](https://kapanet-dev.github.io/skills/)",
                "- [법령·실무기준 색인](law-index.md)",
                "- [읽기 규칙](rules/skill-reading-rules/SKILL.md)",
                "- [라이선스와 출처·면책](NOTICE.md)",
            ]
        )
        + "\n"
    )
    pages.update({p: p for p in generated})
    for p in markdown:
        if p.name == "SKILL.md" and related[p.parent.name]:
            documents[p] += (
                "\n## 관련 스킬 (인용 그래프)\n\n"
                + "\n".join(
                    f"- [{name}]({relative(skills[name], p)})"
                    for name in sorted(related[p.parent.name])
                )
                + "\n"
            )
    # Generated views have no editable source; overview aliases edit the canonical README.
    for p, text in list(documents.items()):
        if not YAML_RE.match(text):
            documents[p] = f"---\nedit_uri: {p.as_posix()}\n---\n\n" + text
    descriptions = {
        Path(
            "index.md"
        ): "감정평가 업무별 시작 스킬과 거래사례 비교표, 시점수정 계산표 사용법을 안내합니다.",
        Path(
            "skills-index.md"
        ): "감정평가 스킬을 분야별로 찾아 각 스킬의 내용과 사용 방법을 확인합니다.",
        Path(
            "law-index.md"
        ): "관계법령 조문과 감정평가 실무기준 항목별로 관련 스킬을 찾습니다.",
    }
    for p, text in generated.items():
        meta = '---\nedit_uri: ""\n'
        if p in descriptions:
            meta += (
                "description: " + json.dumps(descriptions[p], ensure_ascii=False) + "\n"
            )
        documents[p] = meta + "---\n\n" + text
    broken = []
    rendered = {
        pages[p]: rewrite_links(text, p, root, pages, tracked, broken)
        for p, text in documents.items()
    }
    for issue in broken:
        print(issue)
    if strict and broken:
        raise ValueError(f"{len(broken)} broken local links")
    if output.exists():
        shutil.rmtree(output)
    output.mkdir()
    for p, text in rendered.items():
        dest = output / p
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(text, encoding="utf-8", newline="\n")
    for p in tracked:
        if p.parts[0] == "sources" and p.suffix.lower() in {
            ".png",
            ".jpg",
            ".jpeg",
            ".gif",
            ".svg",
            ".webp",
        }:
            dest = output / p
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(root / p, dest)
    print(f"Staged {len(rendered)} pages; {len(broken)} broken local links")
    return len(rendered), broken


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args()
    try:
        build(strict=args.strict)
    except (ValueError, OSError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
