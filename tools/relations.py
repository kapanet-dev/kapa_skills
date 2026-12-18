#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Generate/check the skill relationship registry without inferring legal applicability."""

import argparse
from collections import defaultdict, deque
from functools import lru_cache
import json
from pathlib import Path, PurePosixPath
import posixpath
import re
import sys
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).resolve().parent))
from graph import REFS, SKIP

ROOT = Path(__file__).resolve().parent.parent
INDEX = "docs/law-index.json"
GRAPH = "docs/graph.json"
CATALOG = "tools/laws/catalog.json"
STALE = "tools/laws/stale_citations.json"
SCHEMA = "tools/relations.schema.json"
OUTPUT = "docs/relations.json"
ENTRY = "skill/00-kapa-start"
GEN = re.compile(
    r"<!-- BEGIN GENERATED:([\w-]+) -->\n(.*?)<!-- END GENERATED:\1 -->", re.S
)
LINK = re.compile(r"(?<![!\\])\[[^\]\n]*\]\(([^\s)]+)\)")
INLINE_CODE = re.compile(r"(?<!`)(`+)(?!`)[^\n]*?(?<!`)\1(?!`)")
READ_WITH = re.compile(
    r"^\s*(?:(?:#{1,6}|[-+*])\s+)?(?:\*\*)?함께 읽을 스킬(?:\*\*)?\s*:?\s*$"
)
ITEM = re.compile(r"^\s*(?:[-+*]|\d+[.)])\s+")
LAW = re.compile(
    r"(law/\d+@(?:\d+|historical))(?:#((?:a|annex)\d+(?:-\d+)?)(?:-p(\d+))?(?:-i(\d+))?(?:-m([가-하]))?)?"
)
SPECIAL = ("사업인정 의제", "재결신청 기간 특례", "토지보상법 준용")
SEMANTIC = {"routes_to", "delegates_to", "applies_by_analogy", "overrides", "same_rule"}
RULE = {"article", "standard"}
LEGAL = {"law", "article", "annex"}
NAV = {"skill", "document"}
# The facets introduction identifies its owning workflow; it is not a return route.
ROUTE_BACKREFERENCES = {
    (
        "document/appraisal-practice-standards/workflows/workflow-appraisal/facets.md",
        "skill/workflow-appraisal",
    ),
}
SIGNATURES = {
    "owned_by": (RULE, {"skill"}),
    "cites": ({"skill"}, {"skill"}),
    "cited_by": ({"skill"}, {"skill"}),
    "coverage_tier": ({"skill"}, {"tier"}),
    "renumbered_to": ({"old_article", "old_annex"}, {"article", "annex"}),
    "routes_to": (NAV, NAV | {"external", "unknown"}),
    "read_with": ({"skill"}, {"skill"}),
    "precedes": ({"skill"} | RULE, {"skill"} | RULE),
    "overrides": (RULE, RULE | {"external", "unknown"}),
    "delegates_to": ({"article"}, LEGAL | {"external", "unknown"}),
    "applies_by_analogy": (RULE, LEGAL | {"external", "unknown"}),
    "same_rule": ({"skill"}, {"skill"}),
}


def quote_json(value):
    return json.dumps(value, ensure_ascii=False)


def record(kind, src, dst, path, clause_id, quote, status="derived"):
    return {
        "type": kind,
        "from": src,
        "to": dst,
        "evidence": dict(path=path, clause_id=clause_id, quote=quote),
        "status": status,
    }


def identity(edge):
    return edge["type"], edge["from"], edge["to"]


def serialize(edges):
    return (
        json.dumps(
            sorted(edges, key=identity), ensure_ascii=False, indent=1, sort_keys=True
        )
        + "\n"
    ).encode("utf-8")


def schema_errors(value, schema, root=None, at="$"):
    """Check the small JSON Schema subset used in the bundled offline schema."""
    root = schema if root is None else root
    if "$ref" in schema:
        _, defs, key = schema["$ref"].split("/")
        yield from schema_errors(value, root[defs][key], root, at)
        return
    types = {"array": list, "object": dict, "string": str}
    if "type" in schema and not isinstance(value, types[schema["type"]]):
        yield f"{at}: expected {schema['type']}"
        return
    if "enum" in schema and value not in schema["enum"]:
        yield f"{at}: expected one of {schema['enum']}"
    if isinstance(value, str) and (
        len(value) < schema.get("minLength", 0)
        or ("pattern" in schema and not re.search(schema["pattern"], value))
    ):
        yield f"{at}: invalid string"
    if isinstance(value, list) and "items" in schema:
        for i, item in enumerate(value):
            yield from schema_errors(item, schema["items"], root, f"{at}[{i}]")
    if isinstance(value, dict) and "properties" in schema:
        props = schema["properties"]
        for key in sorted(set(schema.get("required", ())) - value.keys()):
            yield f"{at}: missing {key}"
        for key, item in value.items():
            if key in props:
                yield from schema_errors(item, props[key], root, f"{at}.{key}")
            elif schema.get("additionalProperties") is False:
                yield f"{at}: unexpected {key}"


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def markdown_lines(text):
    """Keep original strings for evidence, but do not treat fenced code/comments as links."""
    text = re.sub(r"<!--.*?-->", "\n", text, flags=re.S)
    fence = None
    for line in text.splitlines():
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
        if marker:
            if not fence and (marker[1][0] != "`" or "`" not in marker[2]):
                fence = marker[1]
                continue
            if fence and marker[1].startswith(fence) and not marker[2].strip():
                fence = None
                continue
        if not fence:
            yield line


ROUTE_HEADING = re.compile(r"^ {0,3}#{1,6}[ \t]+(.+?)\s*$")
ROUTE_FENCE = re.compile(r"^\s*(?:(?:[-+*]|\d+[.)])[ \t]+)?(`{3,}|~{3,})(.*)$")


def route_basis_sections(text):
    """Index direct body lines under unique ATX headings in hand-written Markdown."""
    # Preserve boundaries: removed blocks must not splice two lines into a new quote.
    text = GEN.sub("\n\n", text)
    text = re.sub(
        r"<(pre|code|script|style|textarea)\b[^>]*>.*?(?:</\1\s*>|\Z)",
        "\n\n",
        text,
        flags=re.I | re.S,
    )
    if text.startswith("---\n"):
        _, end, text = text[4:].partition("\n---\n")
        if not end:
            return {}
    sections = defaultdict(list)
    body, fence = None, None
    # Include list-nested fences; the shared link scanner's fence grammar is unchanged.
    for line in re.sub(r"<!--.*?-->", "\n", text, flags=re.S).splitlines():
        marker = ROUTE_FENCE.fullmatch(line)
        if fence:
            if marker and marker[1].startswith(fence) and not marker[2].strip():
                fence = None
            continue
        if marker and (marker[1][0] != "`" or "`" not in marker[2]):
            fence = marker[1]
            continue
        if heading := ROUTE_HEADING.fullmatch(line):
            title = re.sub(r"[ \t]+#+$", "", heading[1]).rstrip()
            body = []
            sections[title].append(body)
        elif (
            body is not None
            and line.strip()
            and not re.match(r"^(?: {4}| {0,3}\t|\s*[<>])", line)
        ):
            # Indented code, quoted examples and raw HTML are not evidence forms.
            body.append(line)
    return {title: spans[0] for title, spans in sections.items() if len(spans) == 1}


def prose_excerpt(quote, line):
    """Find literal spans not drawn solely from inline code."""
    code = list(INLINE_CODE.finditer(line))
    return (
        hit
        for hit in re.finditer(re.escape(quote), line)
        if not any(m.start() <= hit.start() and hit.end() <= m.end() for m in code)
    )


def excerpt_links(quote, line):
    """Match real links in the full line, not links created by slicing away an escape."""
    spans = list(prose_excerpt(quote, line))
    plain = INLINE_CODE.sub(lambda m: "x" * len(m[0]), line)
    for match in LINK.finditer(plain):
        href = match[1]
        if not re.match(r"[\w+.-]+:|[/#]", href) and any(
            span.start() <= match.start() and match.end() <= span.end()
            for span in spans
        ):
            yield unquote(href.split("#", 1)[0])


def links(line):
    # A backticked label can still be a real link; an entire link inside code cannot.
    plain = INLINE_CODE.sub("code", line)
    return [
        unquote(m.split("#", 1)[0])
        for m in LINK.findall(plain)
        if not re.match(r"[\w+.-]+:|[/#]", m)
    ]


def relative(from_path, target):
    return posixpath.normpath(posixpath.join(posixpath.dirname(from_path), target))


def merge(derived, sidecars, errors):
    merged = {}
    for edge in derived:
        key = identity(edge)
        if key in merged:
            errors.append(f"duplicate derived edge: {key}")
        merged[key] = edge
    seen = set()
    for edge in sidecars:
        key = identity(edge)
        if key in seen or (key in merged and merged[key]["status"] != "candidate"):
            errors.append(f"duplicate confirmed edge: {key}")
        elif key[0] == "routes_to" and key not in merged:
            errors.append(f"confirmed route must have a real navigation link: {key}")
        else:
            merged[key] = edge
        seen.add(key)
    return sorted(merged.values(), key=identity)


class Registry:
    def __init__(self, root):
        self.root = root
        self.skills = {
            f"skill/{p.parent.name}": p.relative_to(root).as_posix()
            for p in sorted(root.rglob("SKILL.md"))
            if not SKIP & set(p.relative_to(root).parts)
        }
        self.paths = {path: node for node, path in self.skills.items()}
        self.skill_names = {node.removeprefix("skill/") for node in self.skills}
        self.navigation = {
            node: path
            for node, path in self.skills.items()
            if node.split("/")[1].startswith("00-")
            or PurePosixPath(path).parent.parent.name == "workflows"
            or node == "skill/workflow-compensation-chain"
        }
        self.navigation_owners = {node: node for node in self.navigation}
        for owner, file in [
            ("workflow-appraisal", "facets.md"),
            ("lookup-clause", "terms.md"),
        ]:
            if skill_path := self.skills.get(f"skill/{owner}"):
                path = relative(skill_path, file)
                if (root / path).is_file():
                    self.paths[path] = node = f"document/{path}"
                    self.navigation[node] = path
                    self.navigation_owners[node] = f"skill/{owner}"
        self.index = self.data(INDEX)
        self.articles = self.index["articles"]
        self.standards = self.index["standards"]
        self.laws = {
            v["name"]: f"law/{k}@{v['current']['lsiSeq']}"
            for k, v in self.index["laws"].items()
        }
        self.law_names = {law.split("@")[0]: name for name, law in self.laws.items()}
        self.standard_version = next(
            iter(sorted({key.split("#")[0] for key in self.standards})), None
        )
        self.versions = set(self.laws.values()) | {
            key.split("#")[0] for key in self.standards
        }
        self.collections = self.data(CATALOG)["collections"]
        self.stales = [
            (key, *key.split("|"), value["current"], value["evidence"])
            for key, value in self.data(STALE).items()
            if not key.startswith("_")
        ]
        self.old_articles = {
            f"{self.laws[law].split('@')[0]}@historical#{self.article(old)}"
            for _, law, old, _, _ in self.stales
        }
        self.evidence_paths = (
            {INDEX, GRAPH, CATALOG, STALE}
            | self.paths.keys()
            | {relative(path, "source.md") for path in self.skills.values()}
        )
        self.errors, self.warnings = [], []

    @lru_cache(maxsize=512)
    def text(self, path):
        p = self.root / path
        if p.resolve() != self.root / PurePosixPath(path):
            raise ValueError(f"not a regular repository path: {path}")
        return p.read_text(encoding="utf-8")

    def data(self, path):
        return json.loads(self.text(path), object_pairs_hook=unique_object)

    @staticmethod
    def article(key):
        return "a" + key.replace("의", "-")

    @lru_cache(maxsize=256)
    def sections(self, path):
        """Index literal heading spans in the generated source, not mentions in prose."""
        sections, active_law, current = {}, None, None
        for line in self.text(path).splitlines(keepends=True):
            if m := re.match(r"^## .* — 「([^」]+)」\s*$", line):
                active_law, current = self.laws.get(m[1]), None
            elif m := re.match(r"^### 제(\d+)(?:조의(\d+)|조)", line):
                current = (
                    f"{active_law}#a{m[1]}" + (f"-{m[2]}" if m[2] else "")
                    if active_law
                    else None
                )
            elif m := re.match(r"^### \[별표\s*(\d+(?:의\d+)?)\]", line):
                current = (
                    f"{active_law}#annex{m[1].replace('의', '-')}"
                    if active_law
                    else None
                )
            elif m := re.match(r"^#{2,6} \[([^\]]+)\]", line):
                current = (
                    f"{self.standard_version}#{m[1]}" if self.standard_version else None
                )
            elif line.startswith("### "):
                current = None
            if current:
                sections.setdefault(current, []).append(line)
        return {key: "".join(parts) for key, parts in sections.items()}

    def anchored(self, path, endpoint):
        m = LAW.fullmatch(endpoint)
        base = f"{m[1]}#{m[2]}" if m and m[2] else endpoint
        text = self.sections(path).get(base, "")
        if m and m[3]:
            n = int(m[3])
            marks = "①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳㉑㉒㉓㉔㉕㉖㉗㉘㉙㉚㉛㉜㉝㉞㉟㊱㊲㊳㊴㊵㊶㊷㊸㊹㊺㊻㊼㊽㊾㊿"
            text = next(
                (
                    p
                    for p in re.split(r"(?m)(?=^\s*[" + marks + "])", text)
                    if 0 < n <= len(marks) and p.lstrip().startswith(marks[n - 1])
                ),
                "",
            )
        for number in (m[4], m[5]) if m else ():
            if number:
                pattern = (
                    r"(?m)(?=^\s*\d+\.)"
                    if number.isdigit()
                    else r"(?m)(?=^\s*[가-하]\.)"
                )
                text = next(
                    (
                        p
                        for p in re.split(pattern, text)
                        if p.lstrip().startswith(number + ".")
                    ),
                    "",
                )
        return text

    def skill_evidence(self, ev, skill_path):
        """Check a literal excerpt in an owned clause, summary, or heading span."""
        path, clause, quote = (ev[k] for k in ("path", "clause_id", "quote"))
        source = relative(skill_path, "source.md")
        if path not in (skill_path, source):
            raise ValueError(f"evidence must belong to {skill_path}")
        if self.kind(clause) in RULE:
            if self.source_for(clause) != source or not self.anchored(source, clause):
                raise ValueError(f"missing or unowned source clause {clause}")
            text = self.anchored(source, clause) if path == source else self.text(path)
        elif path == skill_path and clause.startswith("heading:"):
            spans = re.split(r"(?m)^#{1,6} +(.+)(?:\n|$)", self.text(path))
            text = next(
                (
                    body
                    for heading, body in zip(spans[1::2], spans[2::2])
                    if heading == clause.removeprefix("heading:") and quote in body
                ),
                "",
            )
        else:
            raise ValueError(f"invalid clause_id {clause}")
        if quote not in text:
            raise ValueError(f"evidence quote missing at {path}#{clause}")
        return clause

    def route_basis_path(self, dst):
        """Map only registered local destinations; a supplied path never selects a file."""
        if self.kind(dst) == "document":
            return self.skills.get(self.navigation_owners.get(dst))
        if (path := self.skills.get(dst)) and not (
            self.root / relative(path, "source.md")
        ).is_file():
            return path
        return None

    def check_route_basis(self, basis, expected, source, dst):
        path, heading, quote = (basis[k] for k in ("path", "clause_id", "quote"))
        if path != expected:
            raise ValueError(f"expected registered destination basis path {expected}")
        if path == source:
            raise ValueError(
                "source and destination basis must be in different documents"
            )
        documents = {
            p for node, p in self.navigation.items() if self.kind(node) == "document"
        }
        allowed_code = self.skill_names | documents
        lines = []
        disallowed_code = False
        for line in route_basis_sections(self.text(path)).get(heading, ()):
            if re.match(r"^\s*(?:(?:[-+*]|\d+[.)])\s+)?(?:\*\*)?예\s*:", line):
                continue
            code = list(INLINE_CODE.finditer(line))
            for hit in prose_excerpt(quote, line):
                # Inspect the original line so cutting off delimiters cannot turn code into prose.
                if "`" in INLINE_CODE.sub("", quote) or any(
                    not (
                        hit.start() <= m.start()
                        and m.end() <= hit.end()
                        and m[0][len(m[1]) : -len(m[1])] in allowed_code
                    )
                    for m in code
                    if m.start() < hit.end() and hit.start() < m.end()
                ):
                    disallowed_code = True
                    continue
                lines.append(line)
                break
        if not lines and disallowed_code:
            raise ValueError(
                "inline code must be an exact registered skill name or document path"
            )
        if not lines:
            raise ValueError(
                f"quote must match body text under a unique heading at {path}#{heading}"
            )
        if self.kind(dst) == "document" and not any(
            relative(path, href) == self.navigation[dst]
            for line in lines
            for href in excerpt_links(quote, line)
        ):
            raise ValueError("quote must link to the registered lookup table")

    def source_for(self, node):
        if m := LAW.fullmatch(node):
            if m[2] and m[2].startswith("annex"):
                for path in sorted(self.evidence_paths):
                    if path.endswith(
                        "/source.md"
                    ) and f"{m[1]}#{m[2]}" in self.available_sections(path):
                        return path
            elif m[2] and (item := self.articles.get(f"{m[1]}#{m[2]}")):
                return relative(item["skill"], "source.md")
        if item := self.standards.get(node):
            return relative(item["skill"], "source.md")
        return None

    def available_sections(self, path):
        return self.sections(path) if (self.root / path).is_file() else {}

    def kind(self, node):
        if node.startswith(("skill/", "document/", "tier/")):
            return node.split("/")[0]
        if node in self.standards or node.startswith("apps@"):
            return "standard"
        if node == "unknown":
            return node
        if re.fullmatch(r"external/https?://[^\s]+", node):
            return "external"
        if m := LAW.fullmatch(node):
            kind = (
                "law"
                if not m[2]
                else "annex"
                if m[2].startswith("annex")
                else "article"
            )
            return "old_" + kind if m[1].endswith("@historical") else kind
        return None

    def exists(self, node, kind, evidence):
        if kind == "skill":
            return node in self.skills
        if kind == "document":
            return node in self.navigation
        if kind == "tier":
            return node in {"tier/A", "tier/B", "tier/C"}
        if kind == "law":
            return node in self.versions
        if kind == "old_article":
            return node in self.old_articles
        if kind == "old_annex":
            m = LAW.fullmatch(node)
            if any(m.groups()[2:]):
                return False
            name = self.law_names.get(m[1].split("@")[0])
            no = m[2][5:].replace("-", "의")
            return bool(
                name
                and re.search(
                    re.escape(name) + rf"」?\s*<?\s*별표\s*{re.escape(no)}(?!\d|의\d)",
                    evidence["quote"],
                )
            )
        if kind in LEGAL | {"standard"}:
            match = LAW.fullmatch(node)
            if match and (
                (kind == "annex" and any(match.groups()[2:]))
                or (match[5] and not match[4])
            ):
                return False
            path = self.source_for(node)
            return bool(
                path and (self.root / path).is_file() and self.anchored(path, node)
            )
        return kind in {"unknown", "external"}

    def derive(self):
        for node, item in sorted((self.articles | self.standards).items()):
            yield record(
                "owned_by",
                node,
                f"skill/{PurePosixPath(item['skill']).parent.name}",
                INDEX,
                node,
                '"skill": ' + quote_json(item["skill"]),
            )
        for item in self.data(GRAPH):
            src, dst = f"skill/{item['src']}", f"skill/{item['dst']}"
            quote = "\n".join(
                " " + line
                for line in json.dumps(item, ensure_ascii=False, indent=1).splitlines()
            ).strip()
            anchor = f"{item['src']}→{item['dst']}"
            yield record("cites", src, dst, GRAPH, anchor, quote)
            yield record("cited_by", dst, src, GRAPH, anchor, quote)
        for c in self.collections:
            for node, path in self.skills.items():
                if path.startswith(f"laws/{c['id']}/"):
                    yield record(
                        "coverage_tier",
                        node,
                        "tier/" + c["tier"],
                        CATALOG,
                        c["id"],
                        '"tier": ' + quote_json(c["tier"]),
                    )
        for key, law, old, current, quote in self.stales:
            version = self.laws[law]
            yield record(
                "renumbered_to",
                version.split("@")[0] + "@historical#" + self.article(old),
                version + "#" + self.article(current),
                STALE,
                key,
                quote_json(quote)[1:-1],
                "confirmed",
            )
        for node, path in self.skills.items():
            list_indent, seen = None, set()
            for line in markdown_lines(GEN.sub("", self.text(path))):
                item = ITEM.match(line)
                indent = len(line) - len(line.lstrip())
                if READ_WITH.match(line):
                    list_indent = indent + 1 if item else indent
                    continue
                if list_indent is not None and not line.strip():
                    continue
                if list_indent is None or not item or indent < list_indent:
                    list_indent = None
                    continue
                refs = [self.paths.get(relative(path, href)) for href in links(line)]
                refs += [
                    "skill/" + name for name in re.findall(r"`([a-z0-9-]+)`", line)
                ]
                for dst in sorted(set(refs) & self.skills.keys() - {node} - seen):
                    seen.add(dst)
                    yield record("read_with", node, dst, path, "함께 읽을 스킬", line)
        for node, path in self.navigation.items():
            seen = set()
            for section, line, dst in self.route_links(node):
                if dst not in seen:
                    seen.add(dst)
                    yield record(
                        "routes_to",
                        node,
                        dst,
                        path,
                        section or PurePosixPath(path).stem,
                        line,
                        "candidate",
                    )

    def route_links(self, node):
        path = self.navigation.get(node)
        if path is None:
            return
        section = None
        text = GEN.sub(
            lambda m: "" if m[1] in {"refs", "incoming"} else m[0], self.text(path)
        )
        for line in markdown_lines(text):
            if heading := re.match(r"^#{1,6}\s+(.*)", line):
                section = heading[1]
            for href in links(line):
                dst = self.paths.get(relative(path, href))
                if dst and dst != node and (node, dst) not in ROUTE_BACKREFERENCES:
                    yield section, line, dst

    def sidecars(self):
        schema = self.data(SCHEMA)
        for node, path in self.skills.items():
            sidecar = relative(path, "relations.json")
            if not (self.root / sidecar).exists():
                continue
            try:
                data = self.data(sidecar)
            except (OSError, ValueError) as exc:
                self.errors.append(f"{sidecar}: {exc}")
                continue
            errors = list(schema_errors(data, schema))
            if errors:
                self.errors.extend(f"{sidecar}: {error}" for error in errors)
                continue
            for edge in data:
                evidence = edge["evidence"]
                src = edge["from"]
                if edge["type"] == "routes_to":
                    if self.navigation_owners.get(src) != node:
                        self.errors.append(
                            f"{sidecar}: navigation source must be owned by {node}"
                        )
                else:
                    if evidence["path"] not in {path, relative(path, "source.md")}:
                        self.errors.append(
                            f"{sidecar}: evidence must be owned by {node}"
                        )
                    if self.kind(src) == "skill" and src != node:
                        self.errors.append(f"{sidecar}: from must be owned by {node}")
                if edge["type"] in {
                    "renumbered_to",
                    "same_rule",
                    "delegates_to",
                    "applies_by_analogy",
                    "overrides",
                }:
                    if not evidence["path"].endswith("/source.md"):
                        self.errors.append(f"{sidecar}: source.md evidence required")
                    if self.kind(src) in RULE and evidence["clause_id"] != src:
                        self.errors.append(
                            f"{sidecar}: clause_id must identify the source rule"
                        )
                yield edge

    def lint(self, edge):
        t, src, dst = identity(edge)
        ev = edge["evidence"]
        issues = self.warnings if edge["status"] == "candidate" else self.errors
        label = f"{t} {src} → {dst}"
        kinds = self.kind(src), self.kind(dst)
        if any(k not in allowed for k, allowed in zip(kinds, SIGNATURES[t])):
            issues.append(f"{label}: invalid endpoint type")
        for node, kind in zip((src, dst), kinds):
            if not self.exists(node, kind, ev):
                issues.append(f"{label}: missing endpoint {node}")
            elif kind in {"external", "unknown"}:
                self.warnings.append(f"{label}: unverified endpoint {node}")
        if t == "renumbered_to" and (
            kinds not in {("old_article", "article"), ("old_annex", "annex")}
            or src.split("@")[0] != dst.split("@")[0]
        ):
            issues.append(f"{label}: renumbering must preserve law and endpoint kind")
        confirmed_route = t == "routes_to" and edge["status"] == "confirmed"
        expected_basis = self.route_basis_path(dst) if confirmed_route else None
        if "route_basis" in edge:
            if expected_basis is None:
                self.errors.append(
                    f"{label}: route_basis allowed only for confirmed routes to destinations without source.md"
                )
            else:
                try:
                    self.check_route_basis(
                        edge["route_basis"],
                        expected_basis,
                        self.navigation.get(src),
                        dst,
                    )
                except (ValueError, OSError) as exc:
                    self.errors.append(f"{label}: invalid route_basis: {exc}")
        elif expected_basis is not None:
            self.errors.append(
                f"{label}: confirmed route to a destination without source.md requires route_basis"
            )
        if t not in SEMANTIC and edge.keys() - {
            "type",
            "from",
            "to",
            "evidence",
            "status",
            "route_basis",
        }:
            issues.append(f"{label}: semantic fields not permitted")
        if "target_evidence" in edge:
            if t != "same_rule" or dst not in self.skills:
                issues.append(
                    f"{label}: target_evidence requires a same_rule destination skill"
                )
            else:
                try:
                    self.skill_evidence(edge["target_evidence"], self.skills[dst])
                except (ValueError, OSError) as exc:
                    issues.append(f"{label}: invalid target evidence: {exc}")
        version = edge.get("source_version")
        if version and (
            version not in self.versions or version != ev["clause_id"].split("#")[0]
        ):
            issues.append(f"{label}: invalid source_version {version}")
        path = ev["path"]
        if confirmed_route:
            if not edge.get("when", "").strip():
                issues.append(f"{label}: confirmed route requires when")
            quoted_targets = {
                self.paths.get(relative(path, href)) for href in links(ev["quote"])
            }
            if (
                self.navigation.get(src) != path
                or dst not in quoted_targets
                or not any(
                    section == ev["clause_id"] and target == dst and ev["quote"] in line
                    for section, line, target in self.route_links(src)
                )
            ):
                issues.append(
                    f"{label}: evidence must match the destination link under a real heading in its navigation document"
                )
            return
        text = ""
        if path in self.evidence_paths and (self.root / path).is_file():
            text = (
                self.anchored(path, ev["clause_id"])
                if path.endswith("/source.md")
                else self.text(path)
            )
        if ev["quote"] not in text:
            issues.append(
                f"{label}: missing evidence quote at {path}#{ev['clause_id']}"
            )

    def cross_checks(self, edges):
        stale = {
            (name, self.article(old)): self.article(cur)
            for _, name, old, cur, _ in self.stales
        }
        for c in self.collections:
            node = f"skill/00-{c['prefix']}-start"
            if node not in self.skills:
                continue
            path = self.skills[node]
            blocks = dict(GEN.findall(self.text(path)))
            if c["tier"] == "C" or "special" in blocks:
                header = next(
                    (
                        line
                        for line in blocks.get("special", "").splitlines()
                        if line.startswith("|")
                    ),
                    "",
                )
                for field in SPECIAL:
                    if not any(
                        field in col and "미확정" in col for col in header.split("|")
                    ):
                        self.errors.append(
                            f"{path}: special 표의 {field} 열에 미확정 표시 없음"
                        )
            if c["tier"] == "B":
                self.cross_context(path, blocks.get("cited", ""))
        for edge in edges:
            if (
                edge["type"] == "renumbered_to"
                and (src := LAW.fullmatch(edge["from"]))
                and src[2].startswith("annex")
            ):
                stale[self.law_names[src[1].split("@")[0]], src[2]] = LAW.fullmatch(
                    edge["to"]
                )[2]
        for path in self.skills.values():
            human = GEN.sub("\n\n", self.text(path))
            missing = {
                mention
                for paragraph, child in paragraph_contexts(human)
                for mention in stale_mentions(paragraph, stale, child)
            }
            for law, old, current in sorted(missing):
                self.warnings.append(
                    f"{path}: {law} {display(old)} → {display(current)} 현행 대응 표시 없음"
                )

    def cross_context(self, path, block):
        for line in block.splitlines():
            cells = line.split("|")[1:-1]
            if len(cells) != 4 or "개정 전 번호" not in cells[1]:
                continue
            names, citation, sources, targets = cells
            dest = next(
                (self.paths.get(relative(path, href)) for href in links(targets)), None
            )
            law = re.findall(r"「([^」]+)」", names)[-1:]
            expected = re.search(
                r"(제\s*\d+\s*조(?:의\d+)?|별표\s*\d+(?:의\d+)?)\s*\(개정 전 번호\s*→\s*현행\s*(.*?)\)",
                citation,
            )
            for code in re.findall(r"실무기준 \[([^\]]+)\]", sources):
                owner = next(
                    (
                        s["skill"]
                        for key, s in self.standards.items()
                        if key.split("#")[1] == code
                    ),
                    None,
                )
                refs = REFS.search(self.text(owner)) if owner else None
                if not (
                    dest
                    and expected
                    and law
                    and refs
                    and any(
                        row.startswith("- `")
                        and dest
                        in {
                            self.paths.get(relative(owner, href)) for href in links(row)
                        }
                        and context_match(row, law[0], expected[1], expected[2].strip())
                        for row in refs[1].splitlines()
                    )
                ):
                    self.errors.append(
                        f"{path}: 실무기준 [{code}] 생성 refs에 {names.strip()} {citation.strip()} 대응 없음"
                    )

    def build(self):
        edges = merge(self.derive(), self.sidecars(), self.errors)
        for edge in edges:
            self.lint(edge)
        if not self.errors:
            self.cross_checks(edges)
        problems, orphans, dead = graph_checks(
            edges, set(self.skills), set(self.navigation)
        )
        self.errors.extend(problems)
        return edges, orphans, dead


ALIASES = {
    "도시 및 주거환경정비법": ["도정법", "도시정비법"],
    "주식회사 등의 외부감사에 관한 법률": [
        "외감법",
        "외부감사법",
        "주식회사의 외부감사에 관한 법률",
    ],
}


def law_name(law):
    return (
        r"(?:"
        + "|".join(
            re.escape(n).replace(r"\ ", r"\s*") for n in [law, *ALIASES.get(law, [])]
        )
        + r")"
    )


def display(key):
    return (
        "별표 " + key[5:]
        if key.startswith("annex")
        else re.sub(r"^a(\d+)", r"제\1조", key)
    ).replace("-", "의")


def exact_number(label):
    label = re.sub(r"제\s*(\d+)\s*조", r"제 \1 조", label)
    return re.escape(label).replace(r"\ ", r"\s*") + r"(?!\d|\s*의\s*\d)"


def context_match(line, name, old, current):
    return bool(
        re.search(
            law_name(name)
            + r"」?\s*"
            + exact_number(old)
            + r"\s*\(개정 전 번호\s*→\s*현행\s*"
            + exact_number(current),
            line,
        )
    )


def paragraphs(text):
    para = []
    for line in markdown_lines(text):
        if not line.strip() or ITEM.match(line) or re.match(r"^\s*[#|]", line):
            if para:
                yield " ".join(para)
                para = []
        if line.strip():
            para.append(line)
    if para:
        yield " ".join(para)


def paragraph_contexts(text):
    """Yield a paragraph and, at most, its immediately following nested list item."""
    blocks = list(paragraphs(text))
    for i, para in enumerate(blocks):
        child = blocks[i + 1] if i + 1 < len(blocks) else ""
        parent_item, child_item = ITEM.match(para), ITEM.match(child)
        nested = (
            parent_item
            and child_item
            and len(child) - len(child.lstrip()) > len(para) - len(para.lstrip())
        )
        yield para, child if nested else ""


# Inline explicit law labels reset the context before an unrelated current number.
LAW_LABEL = re.compile(
    r"「[^」]+」|(?<![가-힣])[가-힣]+법(?:\s+시행(?:령|규칙))?(?![가-힣])"
)
CURRENT_MARK = re.compile(
    r"저장소\s+수록\s+판본(?:에서(?:는)?|상)?|현행|→|내용상\s*대응"
)


def stale_mentions(paragraph, stale, child=""):
    paragraph = paragraph.replace("`", "").replace("**", "")
    child = child.replace("`", "").replace("**", "")
    for (law, old), current in stale.items():
        prefix = r"(?<![가-힣])" + law_name(law) + r"」?\s*"
        # A law label governs the immediately following article list, not the whole paragraph.
        sequence = (
            r"(?:구\s*)?(?:(?:제\s*\d+\s*조(?:의\d+)?(?:\s*제\d+[항호])*|별표\s*\d+)"
            r"(?:\s*관련)?(?:\([^()]*\))?\s*(?:[·ㆍ,]|및|와|과)?\s*(?:구\s+)?)*"
        )
        if not (
            mention := re.search(
                prefix + sequence + exact_number(display(old)), paragraph
            )
        ):
            continue
        tail = paragraph[mention.end() :] + ("\n" + child if child else "")
        exact = re.compile(exact_number(display(current)))
        marker = False
        context = True  # Inherited from the explicit old-number citation.
        cursor = 0
        for token in sorted(
            [
                *LAW_LABEL.finditer(tail),
                *CURRENT_MARK.finditer(tail),
                *exact.finditer(tail),
            ],
            key=lambda m: m.start(),
        ):
            if token.start() < cursor:
                continue
            cursor = token.end()
            if LAW_LABEL.fullmatch(token[0]):
                context = bool(re.fullmatch(law_name(law), token[0].strip("「」")))
                if not context:
                    marker = False
            elif CURRENT_MARK.fullmatch(token[0]):
                marker = True
            elif context and marker:
                break
        else:
            yield law, old, current


def cycles(graph):
    """Kahn elimination; report remaining nodes (cycles and their dependents)."""
    degree = dict.fromkeys(graph, 0)
    for destinations in graph.values():
        for node in destinations:
            degree[node] = degree.get(node, 0) + 1
    queue = deque(k for k, d in degree.items() if not d)
    while queue:
        for node in graph.get(queue.popleft(), ()):
            degree[node] -= 1
            if degree[node] == 0:
                queue.append(node)
    return sorted(k for k, d in degree.items() if d)


def reachable(graph, seeds):
    seen, queue = set(seeds), deque(seeds)
    while queue:
        for node in graph.get(queue.popleft(), ()):
            if node not in seen:
                seen.add(node)
                queue.append(node)
    return seen


def graph_checks(edges, skills, navigation):
    problems = []
    routes, reverse = defaultdict(set), defaultdict(set)
    known = skills | navigation
    cites, cited_by = set(), set()
    ordered = defaultdict(lambda: defaultdict(set))
    for edge in edges:
        kind, src, dst = identity(edge)
        if kind == "routes_to" and src in navigation and dst in known:
            routes[src].add(dst)
            reverse[dst].add(src)
        if kind == "cites":
            cites.add((src, dst, quote_json(edge["evidence"])))
        if kind == "cited_by":
            cited_by.add((dst, src, quote_json(edge["evidence"])))
        if kind in {"precedes", "overrides"} and edge["status"] == "confirmed":
            ordered[kind, edge.get("decision", "")][src].add(dst)
    if cites != cited_by:
        problems.append("cited_by is not the inverse view of cites")
    for (kind, scope), graph in sorted(ordered.items()):
        if remaining := cycles(graph):
            problems.append(
                f"{kind} cycle ({scope or 'unscoped'}): {', '.join(remaining)}"
            )
    reached = reachable(routes, [ENTRY]) if ENTRY in skills else set()
    orphans = sorted(skills - reached)
    dead = sorted(navigation - reachable(reverse, skills - navigation))
    if orphans:
        problems.append(f"route orphans ({len(orphans)}): {', '.join(orphans)}")
    if dead:
        problems.append(f"route dead ends ({len(dead)}): {', '.join(dead)}")
    return problems, orphans, dead


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--verbose", action="store_true", help="show all lint warnings")
    args = parser.parse_args()
    try:
        registry = Registry(ROOT)
        edges, orphans, dead = registry.build()
        data = serialize(edges)
        path = ROOT / OUTPUT
        if args.check and (not path.exists() or path.read_bytes() != data):
            registry.errors.append(f"{OUTPUT} 갱신 필요")
        if not args.check and not registry.errors:
            path.write_bytes(data)
    except (OSError, KeyError, ValueError) as exc:
        print("ERROR relations:", exc)
        return 1
    candidates = sum(edge["status"] == "candidate" for edge in edges)
    for warning in registry.warnings if args.verbose else registry.warnings[:10]:
        print("WARN", warning)
    if candidates:
        print(f"WARN routes_to 후보 {candidates}개: 경로의 가드·적용 범위 미확정")
    for error in registry.errors:
        print("ERROR", error)
    print(
        f"relations: edges {len(edges)}, warnings {len(registry.warnings) + candidates}, errors {len(registry.errors)}; "
        f"reachable {len(registry.skills) - len(orphans)}/{len(registry.skills)}, orphans {len(orphans)}, dead ends {len(dead)}"
    )
    return int(bool(registry.errors))


if __name__ == "__main__":
    sys.exit(main())
