# SPDX-License-Identifier: AGPL-3.0-only
"""Generate and check the offline land comparison page and its machine index."""

import argparse
from collections import defaultdict
from copy import deepcopy
import hashlib
import json
from pathlib import Path, PurePosixPath
import posixpath
import re
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools import check_land_baseline as baseline, graph, relations
from tools.land_router import require

ROOT = Path(__file__).resolve().parents[1]
INDEX = "docs/comparison-index.json"
REPO = "https://github.com/kapanet-dev/kapa_skills/blob"
SYMMETRIC = {"same_asset_other_purpose", "see_also"}
# The pinned inventory identifies individual requirements by semantic tags but
# does not encode their modality. Article 14(4) requires 적용하되 and permits
# 고려하여 감정평가할 수 있다 in the same sentence.
CONTEXT_REQUIREMENT_EFFECTS = {
    "collateral-gate.3": {
        "제1항부터 제3항까지의 규정을 적용": "must",
        "임대료, 조성비용 등을 고려": "may",
    },
}
PUBLIC_USE_ROWS = (
    ("토지 자체 사용", {"whole-land"}, None),
    (
        "지하·지상공간의 한시적 사용",
        {"subsurface-space", "aboveground-space"},
        "temporary",
    ),
    (
        "지하·지상공간의 사실상 영구 사용",
        {"subsurface-space", "aboveground-space"},
        "permanent",
    ),
)
DISCLAIMER = (
    "> **비공식 프로젝트입니다.** 한국산업인력공단(Q-Net), 국토교통부, 한국감정평가사협회와 무관하며, 이들 기관의 승인·후원을 받지 않았습니다. "
    "공식 정답·법령 해석·감정평가 결과를 보증하지 않으니 중요한 판단은 원문과 공식 자료로 확인하세요.\n>\n"
    "> *Unofficial project — not affiliated with or endorsed by HRDK (Q-Net), the Ministry of Land, Infrastructure and Transport (MOLIT), or the Korea Association of Property Appraisers.*"
)


def read(path):
    return json.loads(
        (ROOT / path).read_bytes(), object_pairs_hook=baseline.unique_keys
    )


def encode(obj):
    return (
        json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    ).encode("utf-8")


def digest(value):
    return hashlib.sha256(value).hexdigest()


def check_schema(data, name):
    schema = read("tools/comparisons.schema.json")
    errors = list(relations.schema_errors(data, schema["$defs"][name], root=schema))
    require(not errors, "\n".join(errors))


def check_path(path):
    p = PurePosixPath(path)
    require(
        p.as_posix() == path
        and not p.is_absolute()
        and ".." not in p.parts
        and re.fullmatch(r"[a-zA-Z0-9._/-]+", path),
        f"invalid repository path: {path}",
    )
    f = ROOT / p
    require(f.resolve() == f and f.is_file(), f"missing or non-regular path: {path}")
    return f


def equal_warnings(actual, approved):
    require(len(approved) == len(set(approved)), "duplicate approved warning ID")
    actual, approved = set(actual), set(approved)
    new, gone = actual - approved, approved - actual
    require(
        not (new or gone),
        f"comparison warning baseline changed; new={sorted(new)}; resolved={sorted(gone)}",
    )


def registries():
    citation = [
        dict(src=s, dst=d, labels=sorted(labels))
        for (s, d), labels in sorted(graph.edges(graph.skills()).items())
    ]
    require(
        (ROOT / "docs/graph.json").read_bytes()
        == (json.dumps(citation, ensure_ascii=False, indent=1) + "\n").encode("utf-8"),
        "citation graph JSON does not match graph.py",
    )
    reg = relations.Registry(ROOT)
    edges, _, _ = reg.build()
    require(not reg.errors, "\n".join(reg.errors))
    require(
        (ROOT / "docs/relations.json").read_bytes() == relations.serialize(edges),
        "relationship registry differs from generated sources",
    )
    warnings = [
        f"route_candidate:{e['from']}:{e['to']}"
        for e in edges
        if e["type"] == "routes_to" and e["status"] == "candidate"
    ]
    stale = r"([^:]+): (.+) ((?:제|별표)[^ ]*(?: \d+)?) → ((?:제|별표)[^ ]*(?: \d+)?) 현행 대응 표시 없음"
    for message in reg.warnings:
        match = re.fullmatch(stale, message)
        require(match is not None, f"unclassified relationship warning: {message}")
        warnings.append("stale:" + ":".join(match.groups()))
    equal_warnings(warnings, read("comparisons/warnings.json"))
    return reg, edges


def exact_locator(eid, bound, path, pinned):
    """Resolve pilot-specific subunits the approved inventory stores by line."""
    quote, line = bound["quote"], bound["line"]
    source = pinned.splitlines()[line - 1]
    if eid == "actual-gate.1":
        require(
            re.match(r"^12의2\. ", source)
            and baseline.norm(source) == baseline.norm(quote),
            "actual transaction definition is not section 2 item 12-2",
        )
        return {
            "kind": "law",
            "version": bound["version"],
            "article": 2,
            "item": 12,
            "item_branch": 2,
        }
    if eid in {"space-temporary.2", "space-permanent.2"}:
        item = 1 if eid == "space-temporary.2" else 2
        require(
            source.startswith(f"{item}. ")
            and baseline.norm(source) == baseline.norm(quote),
            f"{eid}: wrong [820-5.2.1] item",
        )
        return {
            "kind": "standard",
            "version": bound["version"],
            "section": "820-5.2.1",
            "item": item,
        }
    if eid == "tax-reference.1" and line == 17:
        parts = baseline.norm(source).split(" 이 경우 ")
        require(
            len(parts) == 2
            and parts[0].startswith("② ")
            and "이 경우 " + parts[1] == baseline.norm(quote),
            "tax reference is not the latter sentence of section 10 paragraph 2",
        )
        return {
            "kind": "law",
            "version": bound["version"],
            "article": 10,
            "paragraph": 2,
            "sentence_part": "latter_sentence",
        }
    if eid in {"building-legal.1", "building-cap.1", "illegal-land-change.2"}:
        article = 6 if eid == "illegal-land-change.2" else 5
        locator = {
            "kind": "addendum",
            "version": bound["version"],
            "instrument": "건설교통부령",
            "number": 344,
            "promulgated": "2002-12-31",
            "article": article,
        }
        marker = "부 칙 <건설교통부령 제344호, 2002. 12. 31.>"
        require(bound["promulgation"] == marker, f"{eid}: wrong promulgation")
        pack = baseline.norm(source).split(marker, 1)[1].split("부 칙 <", 1)[0]
        heads = []
        for head in re.finditer(r"(?:^| )제(\d+)조 ?\([^)]*\)", pack):
            if int(head[1]) == len(heads) + 1:
                heads.append(head)
        require(len(heads) >= article, f"{eid}: missing addendum article in {path}")
        end = heads[article].start() if len(heads) > article else len(pack)
        unit = pack[heads[article - 1].end() : end]
        if article == 5:
            paragraph = 1 if eid == "building-legal.1" else 2
            tokens = "①②③"
            require(
                unit.count(tokens[paragraph - 1]) == 1,
                f"{eid}: missing/ambiguous addendum paragraph",
            )
            unit = unit.split(tokens[paragraph - 1], 1)[1].split(tokens[paragraph], 1)[
                0
            ]
            locator["paragraph"] = paragraph
        require(
            baseline.norm(quote) in baseline.norm(unit),
            f"{eid}: citation outside the named addendum subunit",
        )
        return locator
    return None


PINNED_ACT = "law/009295@289333"
CURRENT_ACT = "law/009295@286797"
ACT_EXCERPTS = {"B1", "B2", "B3"}
OLD_HEADER = "공포 2026. 9. 8. 제21901호 · 시행 2026. 9. 8. · <https://www.law.go.kr/LSW/lsInfoP.do?lsiSeq=289333&efYd=20260908>"
NEW_HEADER = "공포 2026. 6. 16. 제21810호 · 시행 2026. 12. 17. · <https://www.law.go.kr/LSW/lsInfoP.do?lsiSeq=286797&efYd=20261217>"


def verify_counterpart(key, pinned, live, current, entries):
    """Compare reviewed counterparts without changing historical evidence IDs."""
    expected = pinned.replace("\r\n", "\n")
    if key in ACT_EXCERPTS | {"AA"}:
        require(
            current
            == dict(lsiSeq="286797", efYd="20261217", ancNo="21810", ancYd="20260616"),
            "unreviewed act edition",
        )
        if key == "AA":
            # Separate full-text hashes: the pinned extract contains old HTML controls.
            require(
                digest(pinned.encode())
                == "b5c3edc18a054bf6e1824c398d0907077f0d6626c074b3881adee0770bd63d13",
                "pinned addenda changed",
            )
            require(
                digest(live.encode())
                == "233beb82bcda2a5e71eefc077693cace289f35c34449ea76365a51510f55d8f0",
                "current addenda changed",
            )
            for entry in entries:
                marker = entry["addendum"]
                require(live.count(marker) == 1, "ambiguous addendum")
                unit = live.split(marker)[1].split("부 칙 <", 1)[0]
                require(
                    baseline.norm(entry["quote"]) in baseline.norm(unit),
                    "current addendum quote missing",
                )
            return
        require(expected.count(OLD_HEADER) == 1, "wrong historical header")
        expected = expected.replace(OLD_HEADER, NEW_HEADER)
    require(live == expected, f"{key}: source changed; re-audit comparison pins")


def evidence_records(d, context=()):
    rows = {}
    index = read("docs/law-index.json")
    indexed_versions = {k.split("#")[0] for k in index["articles"]}
    # These independently verified inventory quotes include line+clause scope even
    # for the older multi-sentence/supplementary evidence IDs in the approved file.
    names = {
        "AA": PINNED_ACT,
        "DA": "law/009451@291739",
        "BA": "law/009471@261727",
    }
    inventory = dict(d["requirement_inventory"]["by_evidence"])
    evidence = dict(d["evidence"])
    for eid, row in sorted(dict(context).items()):
        require(
            eid.startswith("context.") and eid not in evidence,
            f"duplicate or unregistered context evidence: {eid}",
        )
        path = d["sources"][row["source"]]
        scope = row["scope"]
        ev = {
            "source": row["source"],
            "kind": "source",
            "locator_label": row["label"],
            "inventory_scope": [scope],
        }
        span = baseline.heading_span(path, scope["heading"], scope["instrument"])
        entry = {k: row[k] for k in ("line", "quote")}
        baseline.check_inventory_quote(path, ev, entry, (span,))
        require(
            baseline.blob(path).splitlines()[entry["line"] - 1] == entry["quote"],
            f"{eid}: context is not the exact pinned source line",
        )
        evidence[eid], inventory[eid] = ev, [entry]
    for eid, ev in sorted(evidence.items()):
        path = d["sources"][ev["source"]]
        check_path(path)
        pinned = baseline.blob(path)
        if ev["kind"] == "source":
            verify_counterpart(
                ev["source"],
                pinned,
                (ROOT / path).read_text(encoding="utf-8"),
                index["laws"]["009295"]["current"],
                inventory[eid],
            )
        locator = ev.get("locator")
        sentences = []
        for entry in inventory[eid]:
            bound = {k: entry[k] for k in ("line", "quote")}
            if "addendum" in entry:
                bound.update(
                    kind="addendum",
                    promulgation=entry["addendum"],
                    version=names[ev["source"]],
                )
            else:
                scopes = [
                    s
                    for s in ev["inventory_scope"]
                    if (
                        span := baseline.heading_span(
                            path, s["heading"], s.get("instrument")
                        )
                    )
                    and span[0] < entry["line"] <= span[1]
                ]
                require(
                    len(scopes) == 1, f"{eid}: inventory line outside unique provision"
                )
                scope = scopes[0]
                bound.update(scope)
                if "instrument" in scope:
                    start, end = baseline.heading_span(path, scope["instrument"])
                    segment = "\n".join(pinned.splitlines()[start:end])
                    seqs = set(re.findall(r"lsiSeq=(\d+)", segment.split("### ", 1)[0]))
                    require(len(seqs) == 1, f"{eid}: unknown law version")
                    seq = seqs.pop()
                    if ev["source"] in ACT_EXCERPTS and seq == PINNED_ACT.split("@")[1]:
                        require(
                            CURRENT_ACT in indexed_versions,
                            "current act missing from index",
                        )
                        versions = {PINNED_ACT}
                    else:
                        versions = {
                            k for k in indexed_versions if k.endswith("@" + seq)
                        }
                    require(len(versions) == 1, f"{eid}: law version not indexed")
                    bound.update(kind="law", version=versions.pop())
                elif ev["kind"] == "navigation":
                    bound.update(kind="heading")
                else:
                    seq = re.search(r"admRulSeq=(\d+)", pinned).group(1)
                    bound.update(kind="standard", version=f"apps@{seq}")
            subunit = exact_locator(eid, bound, path, pinned)
            if subunit:
                bound["locator"] = subunit
            sentences.append(bound)
        rows[eid] = {
            "id": eid,
            "path": path,
            "kind": ev["kind"],
            "locator_label": ev["locator_label"],
            "snapshot_commit": d["skills_commit"],
            "source_sha256": digest(pinned.encode("utf-8")),
            "sentences": sentences,
        }
        if locator:
            rows[eid].update(locator=locator, quote=ev["quote"])
    return rows


def edge_identity(edge):
    return tuple(edge[k] for k in ("type", "from", "to"))


def unique_index(records, key):
    out = {r[key]: r for r in records}
    require(len(records) == len(out), f"duplicate {key}")
    return out


def validate_context_requirements(claims, inventory):
    expected = {
        (eid, tag): effect
        for eid, entries in CONTEXT_REQUIREMENT_EFFECTS.items()
        for tag, effect in entries.items()
    }
    for eid, entries in CONTEXT_REQUIREMENT_EFFECTS.items():
        items = [item for row in inventory[eid] for item in row["items"]]
        require(
            len(items) == len(entries)
            and {tuple(item["semantic_tags"]) for item in items}
            == {(tag,) for tag in entries},
            f"{eid}: contextual requirement inventory changed",
        )
    covered = set()
    for cid, claim in claims.items():
        refs = claim.get("requirement_refs", {})
        require(
            isinstance(refs, dict)
            and refs.keys()
            == set(claim["evidence_refs"]) & CONTEXT_REQUIREMENT_EFFECTS.keys(),
            f"{cid}: missing or unexpected inventoried requirement references",
        )
        for eid, tags in refs.items():
            require(
                isinstance(tags, list)
                and tags
                and all(isinstance(tag, str) for tag in tags),
                f"{cid}: missing or invalid requirement tags",
            )
            for tag in tags:
                key = (eid, tag)
                require(
                    key in expected and expected[key] == claim["effect"],
                    f"{cid}: claim effect does not match requirement modality: {key}",
                )
                require(
                    key not in covered,
                    f"{cid}: duplicate contextual requirement: {key}",
                )
                covered.add(key)
    require(covered == expected.keys(), "missing contextual requirements")


def validate_model(scope, pilot, d, reg, registry_edges, evidence):
    check_schema(scope, "scope")
    check_schema(pilot, "pilot")
    require(
        scope["asset_id"] == pilot["asset_id"] == d["asset_id"] == "land"
        and scope["in_scope"] is True
        and scope["page"] == "docs/comparisons/land.md",
        "only the land pilot is implemented",
    )
    require(pilot["review"]["legal_verified"] is False, "pilot never verifies a case")
    for purpose, paths in pilot["external_checks"].items():
        require(
            purpose in scope["required_purposes"] and isinstance(paths, list) and paths,
            "invalid external check scope",
        )
        for path in paths:
            check_schema(path, "external")
    require(
        set(pilot["entrypoints"]) == {"docs/PRACTITIONER.md", d["sources"]["W1"]},
        "missing workflow or practitioner entry",
    )
    uses = unique_index(pilot["uses"], "id")
    required = {
        "general",
        "public-acquisition",
        "public-use",
        "collateral",
        "execution-auction",
        "tax",
    }
    require(
        set(scope["required_purposes"])
        == required
        == {u["purpose"] for u in uses.values()}
        and len(uses) == len(required),
        "missing/duplicate land purpose",
    )
    checks = unique_index(pilot["checks"], "id")
    owners = {
        mid: u for u in uses.values() for m in u["method_uses"] for mid in [m["id"]]
    }
    methods = unique_index([m for u in uses.values() for m in u["method_uses"]], "id")
    supplement = pilot["context_claims"]
    require(
        not (supplement.keys() & d["claims"].keys())
        and all(cid.startswith("land.context.") for cid in supplement),
        "documentation context must not override the approved decision claims",
    )
    for cid, claim in supplement.items():
        require(
            claim.keys() - {"requirement_refs"}
            == {"kind", "effect", "conditions", "text", "status", "evidence_refs"}
            and claim["kind"] == "law"
            and all(
                isinstance(claim[k], str) and claim[k].strip()
                for k in ("conditions", "text")
            )
            and claim["evidence_refs"]
            and set(claim["evidence_refs"]) <= evidence.keys(),
            f"{cid}: invalid context claim",
        )
        baseline.check_claim_strength(
            claim, {e for e, row in evidence.items() if row["kind"] == "source"}, cid
        )
    validate_context_requirements(supplement, d["requirement_inventory"]["by_evidence"])
    claims = d["claims"] | supplement
    require(
        set().union(*(set(u["claim_refs"]) for u in uses.values())) == claims.keys(),
        "page has unreferenced claims",
    )
    for uid, use in uses.items():
        require(uid == "use/land/" + use["purpose"], f"invalid use ID: {uid}")
        require(
            use["skill_ids"] and set(use["skill_ids"]) <= reg.skills.keys(),
            f"{uid}: unknown/missing skill",
        )
        require(
            use["claim_refs"] and set(use["context_refs"]) <= set(use["claim_refs"]),
            f"{uid}: no claims or invalid context",
        )
        if use["coverage"] != "direct":
            require(
                not use["method_uses"]
                and set(use["claim_refs"]) <= {"land.tax.gateway", "land.tax.method"},
                f"{uid}: nondirect use exposes methods or governing claims",
            )
        for m in use["method_uses"]:
            require(
                m["id"].startswith("method_" + uid + "/")
                and m["claim_refs"]
                and set(m["claim_refs"]) <= set(use["claim_refs"]),
                f"{m['id']}: method outside use or missing claims",
            )
            applies = m.get("applies_when")
            if use["purpose"] == "public-use":
                require(
                    applies
                    and applies["scope"]
                    and len(set(applies["scope"])) == len(applies["scope"]),
                    f"{m['id']}: public-use method must have unique object scopes",
                )
                if "duration" in applies:
                    require(
                        "whole-land" not in applies["scope"],
                        f"{m['id']}: only space formulas depend on duration",
                    )
            else:
                require(
                    applies is None,
                    f"{m['id']}: scoped method not implemented for this purpose",
                )
    require(
        uses["use/land/tax"]["coverage"] == "gateway_only"
        and pilot["external_checks"].get("tax"),
        "tax must be gateway only",
    )
    for key, check in checks.items():
        require(
            key.startswith("check/land/")
            and check["allowed_values"]
            and all(
                type(x) in (bool, int, str, type(None)) for x in check["allowed_values"]
            )
            and check["claim_refs"]
            and set(check["claim_refs"]) <= claims.keys(),
            f"{key}: invalid prerequisite",
        )
    index = read("docs/law-index.json")
    rules = index["articles"] | index["standards"]
    seen = set()
    prereqs = defaultdict(list)
    arcs = []
    for edge in sorted(pilot["edges"], key=edge_identity):
        kind, src, dst = key = edge_identity(edge)
        refs = edge["claim_refs"]
        require(
            key not in seen and src != dst and set(refs) <= claims.keys(),
            f"invalid or duplicate edge: {key}",
        )
        seen.add(key)
        if kind == "same_asset_other_purpose":
            require(
                src in uses and dst in uses and src < dst and not refs,
                f"invalid symmetric pair: {key}",
            )
        elif kind == "prerequisite":
            require(
                src in (uses | methods | checks) and dst in checks and refs,
                f"invalid prerequisite: {key}",
            )
            if src in checks:
                prereqs[src].append(dst)
        elif kind == "alternative_method":
            require(
                src in methods
                and dst in methods
                and owners[src] is owners[dst]
                and methods[src]["role"] == "primary"
                and methods[dst]["role"] == "conditional"
                and refs
                and all(
                    claims[c]["kind"] == "law" and claims[c]["effect"] == "may"
                    for c in refs
                ),
                f"invalid alternative: {key}",
            )
        elif kind in {"governed_by", "reference"}:
            require(
                src in (uses | methods)
                and dst in rules
                and not rules[dst].get("deleted")
                and refs,
                f"invalid relation endpoint: {key}",
            )
            if kind == "governed_by":
                use = owners.get(src, uses.get(src))
                require(
                    use["coverage"] == "direct"
                    and "role" in edge
                    and all(
                        c in use["claim_refs"] and claims[c]["kind"] == "law"
                        for c in refs
                    ),
                    f"invalid legal edge: {key}",
                )
                source_path = str(
                    PurePosixPath(rules[dst]["skill"]).with_name("source.md")
                )
                version, section = dst.split("#")
                article = re.fullmatch(r"a(\d+)(?:-(\d+))?", section)
                token = (
                    (
                        f"제{article[1]}조"
                        + (f"의{article[2]}" if article[2] else "")
                        + "("
                    )
                    if article
                    else f"[{section}]"
                )
                require(
                    all(
                        any(
                            evidence[e]["path"] == source_path
                            and any(
                                s.get("version") == version
                                and token in s.get("heading", "")
                                for s in evidence[e]["sentences"]
                            )
                            for e in claims[c]["evidence_refs"]
                        )
                        for c in refs
                    ),
                    f"governing rule not bound to claim sentence: {key}",
                )
        else:
            raise ValueError(f"unsupported land comparison edge: {key}")
        arcs.append(edge)
        if kind in SYMMETRIC:
            arcs.append(edge | {"from": dst, "to": src})
    require(not relations.cycles(prereqs), "comparison prerequisite cycle")
    pairs = {frozenset((s, t)) for k, s, t in seen if k == "same_asset_other_purpose"}
    require(
        len(pairs) == len(uses) * (len(uses) - 1) // 2,
        "purpose comparison reverse views incomplete",
    )
    owned = {edge_identity(e) for e in reg.sidecars()}
    registered = {
        edge_identity(e) for e in registry_edges if e["status"] == "confirmed"
    }
    fk = [edge_identity(e) for e in pilot["relation_refs"]]
    require(
        fk and len(fk) == len(set(fk)) and set(fk) <= owned & registered,
        "unresolved/duplicate relation registry key",
    )
    return arcs


def compile_data(scope, pilot, d, reg, registry_edges):
    evidence = evidence_records(d, pilot["context_evidence"])
    arcs = validate_model(scope, pilot, d, reg, registry_edges, evidence)
    origins = defaultdict(set)
    for rid, rule in d["rules"].items():
        for key, (_, claims, _) in rule.get("outputs", {}).items():
            for cid in claims:
                origins[cid].add((rid, key))
    claims = []
    conditions, texts = pilot["condition_labels"], pilot["claim_texts"]
    for key, supplements in [("conditions", conditions), ("text", texts)]:
        require(
            supplements.keys()
            == {cid for cid, c in d["claims"].items() if key not in c}
            and all(isinstance(v, str) and v.strip() for v in supplements.values()),
            f"missing/extra historical {key}",
        )
    for cid, record in sorted((d["claims"] | pilot["context_claims"]).items()):
        claim = deepcopy(record)
        claim["claim_id"] = cid
        if "text" not in claim:
            claim["text"] = texts[cid]
        claim["conditions"] = {
            "summary": (record.get("conditions") or conditions[cid]),
            "decision_branches": [list(o) for o in sorted(origins[cid])],
        }
        claims.append(claim)
    public = {
        key: val
        for key, val in pilot.items()
        if key
        not in {"condition_labels", "claim_texts", "context_claims", "context_evidence"}
    }
    return (
        public
        | {
            "page": scope["page"],
            "aliases": scope["aliases"],
            "claims": claims,
            "evidence": list(evidence.values()),
            "edges": arcs,
        },
        reg.skills,
    )


def render(pilot, skills, pin):
    def local(path):
        return posixpath.relpath(path, posixpath.dirname(pilot["page"]))

    def cell(text):
        return text.replace("|", "&#124;").replace("\n", " ")

    def anchor(text, namespace):
        return namespace + "-" + re.sub(r"[^a-z0-9-]", "-", text.lower())

    lines = [
        "<!-- SPDX-License-Identifier: AGPL-3.0-only -->",
        "",
        "# 토지 감정평가 — 목적별 비교·선택",
        "",
        DISCLAIMER,
        "",
        "**토지 파일럿 · 승인된 r12 결정 계약**. 가격·지수 산출이나 의뢰별 적용 판정은 하지 않는다 (`legal_verified=false`).",
        "",
        f"인용 원문은 저장소의 `{pin}` 고정본이다. 의뢰의 적용판본·부칙·특례는 별도 대조한다.",
        "",
        f"먼저 [평가 수행 F1–F6]({local(skills['skill/workflow-appraisal'])})에서 목적·물건·기준가치·조건·기준시점을 확인한다. 목적이 여럿이면 확인·분리하고, "
        f"공익사업은 [보상 근거법 → 특례 → 토지보상법령]({local(skills['skill/workflow-compensation-chain'])})부터 읽는다. "
        f"[거래사례 안내]({local('docs/PRACTITIONER-COMPARABLES.md')})와 [시점수정 안내]({local('docs/PRACTITIONER-TIME-ADJUSTMENT.md')})는 이 결정의 대안이 아니다.",
        "",
        "## 목적별 비교",
        "",
        "같은 필지라도 의뢰를 바꿔 비교하는 표다. 같은 방법·가격·권리범위라는 뜻이 아니며 이 표가 목적을 변경하지 않는다.",
        "",
        "| 목적 | 범위·먼저 확인할 사실 | 시작할 스킬 | 주된 방법·대안·검토 자료 |",
        "|---|---|---|---|",
    ]
    claims = {x["claim_id"]: x for x in pilot["claims"]}
    roles = {
        "primary": "주된 경로",
        "conditional": "조건부",
        "cross_check": "별도 비교",
        "adjustment_input": "보정 자료",
    }
    for use in pilot["uses"]:
        p = use["purpose"]
        links = ", ".join(
            f"[{sid.split('/')[1]}]({local(skills[sid])})" for sid in use["skill_ids"]
        )
        rows = (
            PUBLIC_USE_ROWS
            if p == "public-use"
            else ((use["object_scope"], None, None),)
        )
        for label, scopes, duration in rows:
            methods = (
                "; ".join(
                    f"[{cell(m['label'])}](#{anchor(m['claim_refs'][0], 'claim')}) ({roles[m['role']]})"
                    for m in use["method_uses"]
                    if scopes is None
                    or (
                        scopes <= set(m["applies_when"]["scope"])
                        and m["applies_when"].get("duration", duration) == duration
                    )
                )
                or "방법·대안·적용근거 미제공"
            )
            lines.append(
                f"| [{use['label']}](#purpose-{p}) | {cell(label)} · {cell(use['intake'])} | {links} | {methods} |"
            )
    labels = {u["id"]: u["label"] for u in pilot["uses"]}
    for use in pilot["uses"]:
        p = use["purpose"]
        related = [
            e["to"]
            for e in pilot["edges"]
            if e["type"] == "same_asset_other_purpose" and e["from"] == use["id"]
        ]
        lines.extend(
            [
                "",
                f'<a id="purpose-{p}"></a>',
                "",
                "### " + use["label"],
                "",
                "**같은 토지의 다른 의뢰:** "
                + ", ".join(
                    f"[{labels[u]}](#purpose-{u.split('/')[-1]})" for u in related
                ),
                "",
                "**판단·보류·참고 기록:** "
                + ", ".join(f"[{c}](#{anchor(c, 'claim')})" for c in use["claim_refs"]),
            ]
        )
        for cid in use["context_refs"]:
            lines.append(f"- [{claims[cid]['text']}](#{anchor(cid, 'claim')})")
        for x in pilot["external_checks"].get(p, ()):
            label = f"[{x['label']}]({x['url']})" if "url" in x else x["label"]
            lines.append(f"- 저장소 미수록 — 외부 원문/기관 확인: {label}")
    lines.extend(
        [
            "",
            "## 같은 필지의 선택 예시",
            "",
            "- 매도 전 확인: 평가서를 원하면 **일반 시가**, 조언만 원하면 상담·자문 경로를 먼저 확인한다.",
            "- 공익사업: 취득인지 사용인지 구별하기 전에 근거법·특례·판본을 확인하고 미상 사실을 기록한다.",
            "- 세무 검토: 세목을 특정하고 공개된 지가 자료와 해당 세법의 가액 인정 여부를 구별한다.",
            "",
            f"[주장별 근거표](#claims) · [합성 결정표·검증 fixture]({local(pilot['fixture'])}) · [기계 색인]({local(INDEX)})",
            "",
            '<a id="claims"></a>',
            "",
            "## 주장별 근거표",
            "",
            "`law`만 법적 효과가 있다. `pilot_policy`는 프로젝트의 탐색·확인·후보 비채택이고, `out_of_scope`는 범위 밖이라 보류한다. "
            "`source_checked`는 고정 원문 대조 상태이지 사건 적용 또는 현행성 보증이 아니다.",
            "",
            "| 주장 ID | 종류 / 효과 | 발동 조건 → 표시 문구 | 근거 | 상태 |",
            "|---|---|---|---|---|",
        ]
    )
    for c in pilot["claims"]:
        cid = c["claim_id"]
        effect = c["effect"] or "—"
        refs = "; ".join(f"[{e}](#{anchor(e, 'evidence')})" for e in c["evidence_refs"])
        lines.append(
            f'| <a id="{anchor(cid, "claim")}"></a>`{cid}` | {c["kind"]} / {effect} | '
            f"{cell(c['conditions']['summary'])} → {cell(c['text'])} | {refs} | {c['status']} |"
        )
    lines.extend(
        [
            "",
            "## 고정 원문 문장과 탐색 근거",
            "",
            "지정 문장 범위만 아래에 발췌했다. `navigation`은 경로 안내이지 법적 효력의 근거가 아니다.",
        ]
    )
    for e in pilot["evidence"]:
        eid, path = e["id"], e["path"]
        lines.extend(
            [
                "",
                f'<a id="{anchor(eid, "evidence")}"></a>',
                "",
                f"### `{eid}` — {e['locator_label']}",
                "",
                f"`{e['kind']}`",
            ]
        )
        for s in e["sentences"]:
            label = s.get("version", "탐색")
            if "promulgation" in s:
                label += " · " + s["promulgation"]
            lines.append(
                f"- [{label} · 원문 {s['line']}행]({REPO}/{pin}/{path}#L{s['line']}): «{s['quote']}»"
            )
    lines.extend(
        [
            "",
            "---",
            "",
            "English summary: Compare land appraisal paths by assignment purpose and trace each claim to its pinned evidence. "
            "The tax gateway supplies references only; this pilot is not an appraisal or legal verification.",
        ]
    )
    return ("\n".join(lines) + "\n").encode("utf-8")


def check_entry_links(pilot):
    for src in pilot["entrypoints"]:
        dest = posixpath.relpath(pilot["page"], posixpath.dirname(src))
        require(
            f"]({dest})" in check_path(src).read_text(encoding="utf-8"),
            f"{src}: no actual land comparison link",
        )


def assemble():
    scopes = read("comparisons/scope.json")
    require(
        scopes.keys() == {"assets"} and len(scopes["assets"]) == 1,
        "expected exactly one pilot asset",
    )
    pilot = read("comparisons/land.json")
    require(
        pilot["fixture"] == "comparisons/fixtures/pilot-land-fixtures.json",
        "unapproved fixture path",
    )
    fixture = baseline.load_fixture()
    baseline.check_evidence(fixture)
    baseline.check_inventory(fixture)
    baseline.check_claim_strengths(fixture)
    reg, edges = registries()
    scope = scopes["assets"][0]
    cooked, skills = compile_data(scope, pilot, fixture, reg, edges)
    check_entry_links(cooked)
    page = render(cooked, skills, fixture["skills_commit"])
    data = {
        "schema_version": 1,
        "license": "AGPL-3.0-only",
        "source_commit": fixture["skills_commit"],
        "fixture_sha256": baseline.FIXTURE_SHA256,
        "page_sha256": digest(page),
        "law_index_sha256": digest((ROOT / "docs/law-index.json").read_bytes()),
        "relations_sha256": digest((ROOT / "docs/relations.json").read_bytes()),
        "assets": [cooked],
    }
    return {scope["page"]: page, INDEX: encode(data)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check", action="store_true", help="check generated bytes; do not write files"
    )
    args = parser.parse_args()
    for path, result in assemble().items():
        dest = ROOT / path
        if args.check:
            require(
                check_path(path).read_bytes() == result,
                f"{path}: regenerate with tools/comparisons.py",
            )
        else:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(result)
    print(
        "comparisons: land page and index match the approved claims, links and sources"
    )


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except (OSError, ValueError, KeyError) as error:
        sys.exit(f"FAIL: {error}")
