# SPDX-License-Identifier: AGPL-3.0-only
"""Offline author checks for the land pilot, not the production router.

Run: python -I -B tools/check_land_baseline.py
The approved r12 author checks now exercise the production router for all
non-mutated decisions. Only pinned Git objects are used for source checks.
"""

from collections import Counter, defaultdict
from contextlib import contextmanager
from copy import deepcopy
from datetime import date, timedelta
from functools import lru_cache
from itertools import chain, combinations, product
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.land_router import (
    Decisions as RouterDecisions,
    Invalid,
    anniversary,
    date_state,
    rule_links,
    scope_matches,
    table_data,
    value_at,
    MISSING,
    require,
    DATE_OUTCOMES,
    FIXTURE,
    FIXTURE_SHA256,
)

CLONE = Path(__file__).resolve().parents[1]
PILOT = CLONE / "docs/comparisons/land.md"

PIN = "4d1412d9d9d29d06a034277097264b2c65193de5"


def unique_keys(pairs):
    obj = dict(pairs)
    require(len(pairs) == len(obj), "duplicate JSON key")
    return obj


def unique(items, message):
    require(len(items) == len(set(items)), message)


@lru_cache(maxsize=None)
def blob(path):
    return subprocess.check_output(
        ["git", "--no-replace-objects", "-C", str(CLONE), "show", f"{PIN}:{path}"]
    ).decode("utf-8")


def norm(s):
    return " ".join(s.split())


def marked(text, token, next_token):
    """Select a unique indexed paragraph/item in its already scoped parent."""
    pattern = rf"(?m)^\s*{token}\s*([^\n]+)"
    hits = list(re.finditer(pattern, text))
    require(len(hits) == 1, f"missing/ambiguous marker {token}")
    m = hits[0]
    end = re.search(rf"(?m)^\s*(?:{next_token})", text[m.end() :])
    return (
        m[1] + text[m.end() : m.end() + end.start()] if end else m[1] + text[m.end() :]
    ).strip()


def section(text, heading):
    hit = list(re.finditer(rf"(?m)^#{{2,6}} {heading}[^\n]*\n", text))
    require(len(hit) == 1, f"missing/ambiguous heading {heading}")
    tail = text[hit[0].end() :]
    return re.split(r"(?m)^#{2,6} ", tail, maxsplit=1)[0].strip()


def check_evidence(d):
    precise = 0
    for eid, e in d["evidence"].items():
        text = blob(d["sources"][e["source"]])
        if "locator" not in e:
            require("quote" not in e, f"{eid}: unscoped quote")
            continue
        precise += 1
        loc = e["locator"]
        k = loc["kind"]
        require(
            k in {"heading", "law", "standard", "addendum"},
            f"{eid}: unknown locator kind",
        )
        if k == "heading":
            require(isinstance(loc.get("heading"), str), f"{eid}: missing heading")
            require(
                len(
                    re.findall(
                        r"(?m)^#{1,6} " + re.escape(loc["heading"]) + r"\s*$", text
                    )
                )
                == 1,
                f"{eid}: missing/ambiguous navigation heading",
            )
            require(
                e["kind"] == "navigation"
                and loc["heading"] == e["quote"] == e["locator_label"],
                f"{eid}: wrong heading",
            )
            continue
        version_seq = loc["version"].split("@", 1)[1]
        par, item = loc.get("paragraph"), loc.get("item")
        if k == "law":
            # The pinned excerpt can contain multiple instruments with the same article number.
            heads = re.split(r"(?m)(?=^## )", text)
            instrument = [
                b for b in heads if re.search(r"lsiSeq=" + version_seq + r"\b", b)
            ]
            require(len(instrument) == 1, f"{eid}: wrong instrument version")
            unit = section(instrument[0], rf"제{loc['article']}조\(")
        elif k == "standard":
            require(
                re.search(r"admRulSeq=" + version_seq + r"\b", text),
                f"{eid}: wrong standard version",
            )
            unit = section(text, re.escape(f"[{loc['section']}]"))
        elif k == "addendum":
            archives = {
                "AA": "law/009295@289333",
                "DA": "law/009451@291739",
                "BA": "law/009471@261727",
            }
            require(
                loc["version"] == archives.get(e["source"]),
                f"{eid}: wrong addendum archive version",
            )
            y, mo, day = date.fromisoformat(loc["promulgated"]).isoformat().split("-")
            title = f"부 칙 <{loc['instrument']} 제{loc['number']}호, {y}. {int(mo)}. {int(day)}.>"
            parts = text.split(title)
            require(len(parts) == 2, f"{eid}: wrong/ambiguous promulgation")
            unit = (
                parts[1].split("부 칙 <", 1)[0].split("'); return false;", 1)[0].strip()
            )
            if "article" in loc:
                number = loc["article"]
                hits = list(re.finditer(rf"(?:^|\s)제{number}조\s*\([^)]*\)\s*", unit))
                require(len(hits) == 1, f"{eid}: wrong addendum article")
                unit = re.split(r"\s제\d+조\s*\(", unit[hits[0].end() :], maxsplit=1)[0]
            if par:
                chars = "①②③④⑤⑥⑦⑧⑨⑩"
                unit = unit.split(chars[par - 1], 1)[1].split(chars[par], 1)[0]
                unit = re.sub(r"^\([^)]*\)\s*", "", unit)
                par = None
        else:
            raise Invalid(f"{eid}: unsupported precise locator {k}")
        if par:
            letters = "①②③④⑤⑥⑦⑧⑨⑩"
            unit = marked(unit, letters[par - 1], f"[{letters}]")
        if item:
            unit = marked(unit, rf"{item}\. ", r"\d+(?:의\d+)?\. ")
        unit = norm(re.sub(r"\s*<개정 [^>]*>", "", unit))
        part = loc.get("sentence_part")
        if part:
            parts = unit.split(" 다만, ", 1)
            require(len(parts) == 2, f"{eid}: no body/proviso boundary")
            unit = parts[0] if part == "body" else "다만, " + parts[1]
        quote = norm(e["quote"])
        if k == "addendum":  # excerpt of the identified sentence, never the entire act
            require(quote in unit, f"{eid}: quote outside resolved addendum sentence")
        else:
            # For a standard body/proviso immediately preceding an enumerated list,
            # the item text is not part of either sentence.
            if k == "standard" and part == "proviso" and item is None:
                unit = re.split(r" (?=1\. )", unit, maxsplit=1)[0]
            if k == "law" and par and part == "proviso":
                unit = re.split(r" (?=1\. )", unit, maxsplit=1)[0]
                unit = re.sub(r"\s*<개정 [^>]*>\s*$", "", unit)
            require(
                quote == unit,
                f"{eid}: quote differs from resolved sentence: {unit[:115]}",
            )
    return precise


CLAIM_LABELS = {"law", "pilot_policy", "out_of_scope"}


def check_documents(d, pilot, entry):
    """Bind the rendered claim rows and actual table link to the approved data."""
    require(
        entry.count("](#claims)") == 1 and pilot.count('<a id="claims"></a>') == 1,
        "comparison claim-table link missing/ambiguous",
    )
    rows = re.findall(
        r'^\| <a id="[^"]+"></a>`(land\.[^`]+)` \| ([^|]+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \|',
        pilot,
        re.M,
    )
    unique([r[0] for r in rows], "duplicate claim table row")
    require(
        {r[0] for r in rows if not r[0].startswith("land.context.")}
        == d["claims"].keys(),
        "table/claims differ",
    )
    for cid, strength, wording, references, state in rows:
        if cid not in d["claims"]:
            continue  # Exact sources for documentation-only context are checked by the compiler.
        c = d["claims"][cid]
        condition, text = (x.strip() for x in wording.split(" → ", 1))
        require(condition and text, f"{cid}: missing condition or text")
        if "text" in c:
            require(
                text == c["text"].replace("|", "&#124;").replace(chr(10), " "),
                f"{cid}: displayed wording differs",
            )
        if "conditions" in c:
            require(
                condition
                == c["conditions"].replace("|", "&#124;").replace(chr(10), " "),
                f"{cid}: condition differs",
            )
        require(
            strength.strip() == f"{c['kind']} / {c['effect'] or '—'}"
            and state.strip() == c["status"],
            f"{cid}: displayed effect or status differs",
        )
        refs = re.findall(r"\[([^\]]+)\]\(#(evidence-[a-z0-9-]+)\)", references)
        require(
            [eid for eid, _ in refs] == c["evidence_refs"]
            and all(pilot.count(f'<a id="{anchor}"></a>') == 1 for _, anchor in refs),
            f"{cid}: evidence link differs",
        )


ABSENT = "not_occurred"
DATE_STATES = ("before", "pass", "absent", "unknown")
ORDER_STATES = ("before", "on", "after", "absent", "unknown")
OPS = {"and", "or"}
NOT = {True: False, False: True, None: None}


def combine(op, values, premature_hold=False):
    values = tuple(values)
    decisive = op == "or"
    if premature_hold and None in values:
        return None
    if decisive in values:
        return decisive
    return None if None in values else not decisive


def predicate(
    expr, atoms, mutation=None, path=(), premature_hold=None, strict_unknown=False
):
    if expr is True:
        return True
    op, *args = expr
    if op == "is":
        actual, expected = atoms[args[0]], args[1]
        return (
            None
            if actual is None and (strict_unknown or expected is not None)
            else actual == expected
        )
    if op in ("not", "not-confirmed"):
        child = predicate(
            args[0], atoms, mutation, path + (0,), premature_hold, strict_unknown
        )
        return NOT[child] if op == "not" or strict_unknown else child is not True
    if mutation == path:
        op = "or" if op == "and" else "and"
    return combine(
        op,
        (
            predicate(arg, atoms, mutation, path + (i,), premature_hold, strict_unknown)
            for i, arg in enumerate(args)
        ),
        premature_hold == path,
    )


def operators(expr, path):
    if expr is not True:
        if expr[0] in OPS:
            yield path
        if expr[0] in OPS or expr[0] in ("not", "not-confirmed"):
            for i, arg in enumerate(expr[1:]):
                yield from operators(arg, path + (i,))


class Decisions(RouterDecisions):
    """Production evaluator with mutation hooks confined to the audit harness."""

    def __init__(self, d):
        super().__init__(table_data(d))

    def evaluate(self, facts, mutation=None, row_override=None):
        if mutation is None and row_override is None:
            return super().evaluate(facts)

        @lru_cache(maxsize=None)
        def one(rid):
            rule = (
                row_override[1]
                if row_override and rid == row_override[0]
                else self.rules[rid]
            )
            mode, target, extra = (
                mutation[1:] if mutation and rid == mutation[0] else (None, None, None)
            )
            atoms = {}
            for name, spec in rule["conditions"].items():
                if mode in ("event-source", "rule-source") and name == target:
                    spec = spec | (
                        {"field": extra}
                        if mode == "event-source"
                        else {"source": extra}
                    )
                if mode == "stage-rule-source" and name == target:
                    switch = spec["stage_substitutions"][extra]
                    if value_at(facts, switch["field"]) == switch["value"]:
                        spec = spec | {"source": switch["source"], "in": switch["in"]}
                val = self.atom(spec, facts, one)
                if mode == "keep-only" and name not in rule["keep_only"][extra]:
                    val = True
                if name == target:
                    if mode == "force":
                        val = extra
                    elif mode == "early-null":
                        val = None
                    elif mode == "future-as-over-age" and val == "future":
                        val = "over-age"
                    elif mode == "future-event-as-occurred":
                        val = date_state(value_at(facts, spec["field"]), spec["cutoff"])
                    elif (
                        mode == "after-as-unknown"
                        and date_state(
                            value_at(facts, spec["field"]), spec["cutoff"], True
                        )
                        == "after"
                    ):
                        val = "unknown"
                    elif mode == "reference-exclusive" and value_at(
                        facts, spec["field"]
                    ) == value_at(facts, spec["as_of"]):
                        val = "future"
                    elif mode == "anniversary-exclusive" and val == "within":
                        region = value_at(facts, spec["area"])
                        threshold = anniversary(
                            date.fromisoformat(value_at(facts, spec["as_of"])),
                            self.age_contract["years"][region],
                        )
                        if value_at(facts, spec["field"]) == threshold.isoformat():
                            val = "over-age"
                    elif mode == "swap-region-years":
                        region = value_at(facts, spec["area"])
                        if region in self.age_contract["years"]:
                            (other,) = self.age_contract["years"].keys() - {region}
                            val = self.atom(spec, facts | {spec["area"]: other}, one)
                    elif mode == "negate":
                        if spec["op"] == "date":
                            val = {"before": "pass", "pass": "before"}.get(val, val)
                        elif type(val) is bool:
                            val = not val
                    elif mode == "threshold-exclusive":
                        if (
                            spec["op"] == "date"
                            and value_at(facts, spec["field"]) == spec["cutoff"]
                        ):
                            val = "before"
                        elif (
                            spec["op"] == "ge"
                            and value_at(facts, spec["field"]) == spec["value"]
                        ):
                            val = False
                    elif mode == "swap-unknown-absent":
                        val = {"unknown": "absent", "absent": "unknown"}.get(val, val)
                atoms[name] = val
            if "date" in rule:
                contract = rule["date"]
                x, y = (atoms[k] for k in contract["axes"])
                profile = contract["profile"]
                if mode == "date-profile":
                    profile = extra
                status = self.profiles[profile][DATE_STATES.index(x)][
                    DATE_STATES.index(y)
                ]
                if x in ("pass", "before") and y in ("pass", "before"):
                    pick = None
                    if mode == "only-event":
                        pick = (x, y)[extra]
                    elif mode == "date-extremum":
                        pick = (
                            ("pass" if "pass" in (x, y) else "before")
                            if extra == "later"
                            else ("before" if "before" in (x, y) else "pass")
                        )
                    if pick is not None:
                        status = {
                            "pass": "trigger_met",
                            "before": "before_effective_date",
                        }[pick]
                return status, atoms
            return self.row_outcome(
                rule,
                atoms,
                extra if mode == "swap-connective" else None,
                extra if mode == "premature-hold" else None,
            ), atoms

        return one

    @staticmethod
    def row_outcome(rule, atoms, swap=None, premature_hold=None):
        for i, (expr, outcome) in enumerate(rule["rows"]):
            if predicate(expr, atoms, swap, (i,), premature_hold) is True:
                return outcome
        raise Invalid("no matching decision row")


def atom_inputs(engine, spec):
    if spec["op"] == "rule":
        return engine.inputs(spec["source"]) | (
            {spec["equals_field"]} if "equals_field" in spec else set()
        )
    return {
        spec[k] for k in ("field", "other", "as_of", "area", "observed_on") if k in spec
    }


def check_matrix(engine, samples):
    """Static expected keys + actual full-decision outputs; never generate test answers here."""
    by_rule = defaultdict(list)
    for name, facts, expected, finals in samples:
        one = engine.evaluate(facts)
        for rid, key in expected.items():
            actual, atoms = one(rid)
            require(actual == key, f"{name}/{rid}: expected {key!r}, got {actual!r}")
            by_rule[rid].append((name, facts, atoms, key, finals.get(rid)))
        for rid, want in finals.items():
            require(
                engine.output(rid, one(rid)[0], facts, one) == want,
                f"{name}/{rid}: final output differs",
            )
    proofs = {}
    for rid, r in engine.rules.items():
        entries = by_rule[rid]
        require(entries, f"{rid}: no test cases")
        names = list(r["conditions"])
        for name, spec in r["conditions"].items():
            witness = None
            inputs = atom_inputs(engine, spec)
            for (an, af, aa, ak, aout), (bn, bf, ba, bk, bout) in combinations(
                entries, 2
            ):
                if (
                    ak == bk
                    or aa[name] == ba[name]
                    or ("outputs" in r and aout == bout)
                ):
                    continue
                if spec["op"] == "date":
                    if {aa[name], ba[name]} != {"before", "pass"}:
                        continue
                elif (
                    spec["op"] not in {"enum", "rule", "transaction-age"}
                    or "in" in spec
                    or "equals_field" in spec
                ):
                    if {aa[name], ba[name]} != {False, True}:
                        continue
                elif aa[name] is None or ba[name] is None:
                    continue
                if any(aa[n] != ba[n] for n in names if n != name):
                    continue
                diff = {
                    k
                    for k in af.keys() | bf.keys()
                    if af.get(k, MISSING) != bf.get(k, MISSING)
                }
                if len(diff) != 1 or not diff <= {p.split(".", 1)[0] for p in inputs}:
                    continue
                witness = (an, bn)
                break
            require(witness, f"{rid}/{name}: no unique-cause flipping pair")
            proofs[rid, name] = witness
    ordering_count = 0
    stage_count = 0
    for rid, r in engine.rules.items():
        if "date" not in r:
            continue
        fields = [r["conditions"][a] for a in r["date"]["axes"]]
        require(
            len(fields) == 2 and fields[0]["cutoff"] == fields[1]["cutoff"],
            f"{rid}: bad event axes",
        )
        cutoff = fields[0]["cutoff"]
        keys = [x["field"] for x in fields]

        def order(facts):
            vals = [value_at(facts, k) for k in keys]
            require(
                MISSING not in vals,
                f"{rid}: date classes require explicitly supplied event status",
            )
            classes = tuple(date_state(v, cutoff, True) for v in vals)
            order = None
            if classes[0] == classes[1] and classes[0] in ("before", "after"):
                order = (
                    "lt" if vals[0] < vals[1] else "gt" if vals[0] > vals[1] else "eq"
                )
            return classes + (order,)

        required = {
            (x, y, z)
            for x, y in product(ORDER_STATES, repeat=2)
            for z in (
                ("lt", "eq", "gt") if x == y and x in ("before", "after") else (None,)
            )
        }
        date_contract = r["date"]
        consumer = date_contract["consumer"]
        diagnose = date_contract["diagnostic"]
        eligible_facts = [
            f
            for _, f, exp, finals in samples
            if rid in exp
            and {consumer, diagnose} <= finals.keys()
            and finals[consumer] is not None
            and finals[diagnose] is not None
        ]
        # Designated applicability context and same *actual* facts across stages,
        # not merely identical coarse ordering classes.
        if "stages" in date_contract:
            stage_field, stages, active = date_contract["stages"]
            per_facts = defaultdict(set)
            for f in eligible_facts:
                per_facts[
                    json.dumps(
                        {k: v for k, v in f.items() if k != stage_field}, sort_keys=True
                    )
                ].add(f.get(stage_field, MISSING))
            matched = {sig for sig, seen in per_facts.items() if set(stages) <= seen}
            eligible_facts = [
                json.loads(sig) | {stage_field: active} for sig in matched
            ]
            stage_count += len(required)
        observed = {order(f) for f in eligible_facts}
        expect_combinations(observed, required, f"{rid} date ordering classes")
        ordering_count += len(required)
    return proofs, ordering_count, stage_count


def substitute_group(rule, path, expr):
    rows = deepcopy(rule["rows"])
    if len(path) == 1:
        rows[path[0]][0] = expr
    else:
        node = rows[path[0]][0]
        for index in path[1:-1]:
            node = node[index + 1]
        node[path[-1] + 1] = expr
    return rule | {"rows": rows}


def check_decisive_groups(d, engine, samples):
    """Generate each immediate operand as decisive, with every peer explicitly null."""
    cases = kills = row_replays = rule_changes = 0
    for rid, rule in engine.rules.items():
        contexts = {}
        for _, facts, keys, _ in samples:
            if rid in keys:
                atoms = engine.evaluate(facts)(rid)[1]
                contexts.setdefault(tuple(atoms.items()), atoms)
        for i, (expr, _) in enumerate(rule.get("rows", [])):
            for path in operators(expr, (i,)):
                group = expr
                for j in path[1:]:
                    group = group[j + 1]
                op, *children = group
                require(len(children) >= 2, f"{rid}/{path}: singleton condition group")
                decisive = op == "or"
                names = [f"@operand{j}" for j in range(len(children))]
                probes = [op, *[["is", name, True] for name in names]]
                partial_rule = substitute_group(rule, path, probes)
                decided_rule = substitute_group(rule, path, ["is", "@decided", True])
                for winner in names:
                    partial = dict.fromkeys(names) | {winner: decisive}
                    # Literal group oracle plus replay through the original ordered decision rows.
                    require(
                        predicate(probes, partial) is decisive,
                        f"{rid}/{path}/{winner}: decisive value held",
                    )
                    require(
                        predicate(probes, partial, premature_hold=()) is not decisive,
                        f"{rid}/{path}/{winner}: premature hold mutant survived",
                    )
                    for atoms in contexts.values():
                        expected = engine.row_outcome(
                            decided_rule, atoms | {"@decided": decisive}
                        )
                        require(
                            engine.row_outcome(partial_rule, atoms | partial)
                            == expected,
                            f"{rid}/{path}/{winner}: full rule did not take the decided outcome",
                        )
                        row_replays += 1
                    cases += 1
                    kills += 1
                if any(
                    engine.row_outcome(rule, atoms, premature_hold=path)
                    != engine.row_outcome(rule, atoms)
                    for atoms in contexts.values()
                ):
                    rule_changes += 1
    # Pin downstream decisions when a confirmed conjunct fails before unrelated unknowns.
    partial_cases = partial_kills = 0
    anchors = {name: (facts, finals) for name, facts, _, finals in samples}
    for rid, contract in d["decisive_fact_contracts"].items():
        rule = engine.rules[rid]
        for name, preserve in contract["anchors"].items():
            facts, outputs = anchors[name]
            consumer, outcome = contract["consumer"], contract["outcome"]
            want = outputs[consumer]
            require(
                want and want[0] != "hold",
                f"{name}: decisive oracle must be a final consumer decision",
            )
            atoms = engine.evaluate(facts)(rid)[1]
            require(
                any(atoms[k] is False for k in preserve),
                f"{name}: no confirmed negative",
            )
            fields = {
                rule["conditions"][k]["field"]
                for k in contract["criteria"]
                if k not in preserve
            }
            require(fields, f"{name}: no unknown peers")
            partial = facts | dict.fromkeys(fields)
            one = engine.evaluate(partial)
            require(
                one(rid)[0] == outcome
                and engine.output(consumer, one(consumer)[0], partial, one) == want,
                f"{name}: confirmed failure did not select the decided consumer output",
            )
            partial_cases += 1
            for failing in (k for k in preserve if atoms[k] is False):
                mutant = engine.evaluate(partial, (rid, "early-null", failing, None))
                require(
                    engine.output(consumer, mutant(consumer)[0], partial, mutant)
                    != want,
                    f"{name}/{failing}: dropped decisive fact survived",
                )
                partial_kills += 1
    return cases, kills, row_replays, rule_changes, partial_cases, partial_kills


def replace_fact(facts, field, value):
    key, sep, rest = field.partition(".")
    if sep:
        return facts | {key: replace_fact(facts[key], rest, value)}
    if value is MISSING:
        return {k: v for k, v in facts.items() if k != key}
    return facts | {key: value}


USE_SCOPES = ("subsurface-space", "aboveground-space", "whole-land")
ACQUIRED_SCOPES = ("land", "land-only-confirmed", "land-and-improvements-confirmed")
FAMILIES = {
    "statutory-space": USE_SCOPES[:2],
    "land-itself-use": USE_SCOPES[2:],
    "compensable-use": USE_SCOPES,
    "confirmed-acquired-land": ACQUIRED_SCOPES,
}


def require_rejection(check, label):
    try:
        check()
    except Invalid:
        return 1
    raise Invalid(f"{label}: mutant survived")


def expect_combinations(observed, expected, label):
    observed = list(observed)
    unique(observed, f"{label}: duplicate combination")
    actual = set(observed)
    require(
        actual == set(expected),
        f"{label}: missing {sorted(set(expected) - actual, key=str)[:8]}; "
        f"unexpected {sorted(actual - set(expected), key=str)[:8]}",
    )


def check_fixed_combinations(d):
    manifest = d["coverage_expected"]
    pairs = {g["id"]: [c["id"] for c in g["cases"]] for g in d["pairs"]}
    fixed = {
        suite: [row[0] for row in spec["cases"]]
        for suite, spec in d["coverage_cases"].items()
    }
    legal = {
        "legal-use-scopes": {
            f"{i}-{j}-{k}" for i, j, k in product(range(4), range(3), range(3))
        },
        "legal-acquisition-scopes": {
            f"{i}-{j}" for i, j in product(range(4), range(3))
        },
    }
    count = kills = 0
    for observed, expected in (
        (pairs, manifest["pairs"]),
        (fixed, manifest["fixed"] | legal),
    ):
        expect_combinations(observed, expected, "coverage suites")
        for name, ids in observed.items():
            want = set(expected[name])
            expect_combinations(ids, want, name)
            for i in range(len(ids)):
                kills += require_rejection(
                    lambda: expect_combinations(ids[:i] + ids[i + 1 :], want, name),
                    f"{name} deletion of {ids[i]}",
                )
            count += len(ids)
    # Validate the facts themselves, not just labels, on the crossed legal scope axes.
    for suite, fields, domains in (
        (
            "legal-use-scopes",
            ("scope", "duration", "phase"),
            (
                USE_SCOPES + (None,),
                ("temporary", "permanent", None),
                ("use-award", "agreement", None),
            ),
        ),
        (
            "legal-acquisition-scopes",
            ("scope", "phase"),
            (ACQUIRED_SCOPES + (None,), ("acquisition-award", "agreement", None)),
        ),
    ):
        expect_combinations(
            (
                tuple(row[1][f] for f in fields)
                for row in d["coverage_cases"][suite]["cases"]
            ),
            set(product(*domains)),
            suite + " fact classes",
        )
    return count, kills


def scope_contracts(d):
    expectations = {}
    for spec in d["scope_expectations"].values():
        for output in spec["outputs"]:
            rid, key = output.split("/")
            require(
                (rid, key) not in expectations, f"{output}: duplicate scope expectation"
            )
            expectations[rid, key] = {
                field: FAMILIES[values["family"]]
                if isinstance(values, dict)
                else values
                for field, values in spec["fields"].items()
            }
    return expectations


def check_scope_cases(d, engine, samples):
    vocab = d["scope_vocabulary"]
    expect_combinations(vocab, FAMILIES, "statutory scope families")
    for family, types in FAMILIES.items():
        expect_combinations(vocab[family]["members"], types, family)
        require(vocab[family]["basis"], f"{family}: no statutory basis")
        for eid, phrase in vocab[family]["basis"].items():
            require(
                d["evidence"][eid]["kind"] == "source"
                and any(
                    norm(phrase) in norm(row["quote"])
                    for row in d["requirement_inventory"]["by_evidence"][eid]
                ),
                f"{family}/{eid}: scope wording is not quoted",
            )
    witnesses, expectations = {}, scope_contracts(d)
    for _, facts, expect, finals in samples:
        for rid, output in finals.items():
            if output is not None:
                witnesses.setdefault((rid, expect[rid]), facts)
    expect_combinations(witnesses, expectations, "scope outputs")
    domains = d["scope_domains"]
    expect_combinations(
        domains, {f for spec in expectations.values() for f in spec}, "scope axes"
    )
    expect_combinations(
        domains["scope"], (*USE_SCOPES, *ACQUIRED_SCOPES, None), "scope enum"
    )
    cases = []
    widened = narrowed = 0
    expected_cases = {
        (rid, key, field, value)
        for (rid, key), axes in expectations.items()
        for field in axes
        for value in (*domains[field], "__unsupported_value__", MISSING)
    }
    for (rid, key), expected in expectations.items():
        facts = witnesses[rid, key]
        actual = engine.scope(rid, key)
        expect_combinations(actual, expected, f"{rid}/{key} scope axes")
        for field, good in expected.items():
            require(
                set(good) <= set(domains[field]),
                f"{rid}/{key}/{field}: legal value outside domain",
            )
            for value in (*domains[field], "__unsupported_value__", MISSING):
                changed = replace_fact(facts, field, value)
                one = engine.evaluate(changed)
                allowed = scope_matches({field: good}, changed)
                require(
                    (engine.output(rid, key, changed, one) is not None) == allowed,
                    f"{rid}/{key}: wrong scope classification for {field}={value!r}",
                )
                # Mutate only the applicable field of the real output gate.
                if allowed:
                    edited = [
                        v
                        for v in actual[field]
                        if type(v) is not type(value) or v != value
                    ]
                    narrowed += 1
                else:
                    edited = [*actual[field], value]
                    widened += 1
                require(
                    (
                        engine.output(
                            rid,
                            key,
                            changed,
                            one,
                            scope_override=actual | {field: edited},
                        )
                        is not None
                    )
                    != allowed,
                    f"{rid}/{key}: scope mutant survived for {field}={value!r}",
                )
                cases.append((rid, key, field, value))
            expect_combinations(
                actual[field], good, f"{rid}/{key}/{field} allowed members"
            )
    expect_combinations(cases, expected_cases, "generated scope tests")
    return len(witnesses), len(cases), widened, narrowed


DUTY_CLASSES = {
    ("compensable-use", None, "use-date", None),
    ("compensable-use", None, "use-crosscheck", "compare_with_other_method"),
    (
        "confirmed-acquired-land",
        None,
        "acquire-crosscheck",
        "compare_with_other_method",
    ),
    (
        "confirmed-acquired-land",
        "acquisition-award",
        "acquire-price-date",
        "set_price_date",
    ),
}


@contextmanager
def patched(mapping, key, replacement=MISSING):
    previous = mapping[key]
    if replacement is MISSING:
        del mapping[key]
    else:
        mapping[key] = replacement
    try:
        yield
    finally:
        mapping[key] = previous


def check_always_emit(d, engine, samples, obligations):
    expect_combinations(obligations, DUTY_CLASSES, "inventory duties")
    ownership = {
        suite: spec["base_group"] for suite, spec in d["coverage_cases"].items()
    }
    groups = set(engine.roots)
    cases = scope_kills = action_kills = route_kills = 0
    for family, phase, rid, action in sorted(obligations, key=str):
        witnesses, owners = set(), set()
        purpose = "public-use" if family == "compensable-use" else "public-acquisition"
        members = FAMILIES[family]
        gate_names = (
            "project_law_verified",
            "special_rule_reviewed",
            "applicable_versions_reviewed_except_named_transition_under_test",
        )
        # Apply the source predicate independently of the emitting route's own allow list.
        for name, facts, _, _ in samples:
            source = name.split("/")[0]
            gid = ownership.get(source, source)
            if gid not in groups or not scope_matches(
                {
                    "purpose": [purpose],
                    "scope": members,
                    **{f"entry_gates.{g}": [True] for g in gate_names},
                    **({"phase": [phase]} if phase else {}),
                },
                facts,
            ):
                continue
            one = engine.evaluate(facts)
            required_action, code = action, None
            if rid == "use-date":
                required_action, code = {
                    "use-award": ("set_price_date", "use_award"),
                    "agreement": ("set_price_date", "agreement_concluded"),
                }.get(facts.get("phase"), ("ask", "compensation_phase"))

            def verify():
                decs = [dec for dec, rule in engine.roots[gid].items() if rule == rid]
                require(
                    len(decs) == 1,
                    f"{name}: missing route binding for unconditional {rid}",
                )
                output = engine.emitted(gid, facts, one).get(decs[0])
                require(
                    output is not None
                    and any(
                        a[1] == required_action and (code is None or a[2] == code)
                        for a in output[2]
                    ),
                    f"{name}: missing unconditional {rid}/{required_action}/{code}",
                )
                return decs[0]

            dec = verify()
            cases += 1
            member = facts["scope"]
            witness = (member, code)
            if witness not in witnesses:
                key = one(rid)[0]
                scope = engine.scope(rid, key)
                with patched(
                    scope, "scope", [v for v in scope["scope"] if v != member]
                ):
                    scope_kills += require_rejection(
                        verify, f"{family}/{member}/{rid}/{key} scope omission"
                    )
                outputs = engine.rules[rid]["outputs"]
                result, claims, rows = outputs[key]
                with patched(
                    outputs,
                    key,
                    [result, claims, [a for a in rows if a[1] != required_action]],
                ):
                    action_kills += require_rejection(
                        verify, f"{family}/{member}/{rid}/{key} action omission"
                    )
            if gid not in owners:
                with patched(engine.roots[gid], dec):
                    route_kills += require_rejection(
                        verify, f"{gid}/{rid} route omission"
                    )
            witnesses.add(witness)
            owners.add(gid)
        codes = (
            ("use_award", "agreement_concluded", "compensation_phase")
            if rid == "use-date"
            else (None,)
        )
        expect_combinations(
            witnesses, set(product(members, codes)), f"{family}/{rid} duty members"
        )
    return len(obligations), cases, scope_kills, action_kills, route_kills


def check_generated_dates(d, engine, samples):
    event_cases, observations = [], []
    event_kills = age_kills = future_kills = 0
    for rid, rule in engine.rules.items():
        dates = [
            (name, spec)
            for name, spec in rule["conditions"].items()
            if spec["op"] == "date"
        ]
        for name, spec in dates:
            for label, delta in (("before", -1), ("on", 0), ("after", 1)):
                center = date.fromisoformat(spec["cutoff"])
                rest = -1 if rule["date"]["profile"] == "either" else 0
                facts = {
                    a["field"]: (
                        date.fromisoformat(a["cutoff"]) + timedelta(days=rest)
                    ).isoformat()
                    for _, a in dates
                }
                facts[spec["field"]] = (center + timedelta(days=delta)).isoformat()
                facts[spec["observed_on"]] = (center + timedelta(days=30)).isoformat()
                expected = (
                    "before_effective_date" if label == "before" else "trigger_met"
                )
                require(
                    engine.evaluate(facts)(rid)[0] == expected,
                    f"{rid}/{name}: {label} event misclassified",
                )
                mode = {
                    "before": "negate",
                    "on": "threshold-exclusive",
                    "after": "after-as-unknown",
                }[label]
                require(
                    engine.evaluate(facts, (rid, mode, name, None))(rid)[0] != expected,
                    f"{rid}/{name}: {label} date mutant survived",
                )
                event_cases.append((rid, name, label))
                event_kills += 1
            # The effective-day cutoff is not the date on which occurrence is being assessed.
            observed = center + timedelta(days=30)
            for delta in (-1, 0, 1):
                facts[spec["field"]] = (observed + timedelta(days=delta)).isoformat()
                expected = "unknown" if delta == 1 else "trigger_met"
                require(
                    engine.evaluate(facts)(rid)[0] == expected,
                    f"{rid}/{name}: event observation date misclassified",
                )
                observations.append((rid, name, delta))
                if delta == 1:
                    one = engine.evaluate(
                        facts, (rid, "future-event-as-occurred", name, None)
                    )
                    require(
                        one(rid)[0] != expected,
                        f"{rid}/{name}: future event accepted as occurred",
                    )
                    future_kills += 1
    slots = [
        (rid, name)
        for rid, r in engine.rules.items()
        if "date" in r
        for name in r["date"]["axes"]
    ]
    expect_combinations(
        event_cases,
        {(*slot, label) for slot, label in product(slots, ("before", "on", "after"))},
        "generated effective-date cases",
    )
    expect_combinations(
        observations,
        {(*slot, delta) for slot, delta in product(slots, (-1, 0, 1))},
        "generated observation-date cases",
    )
    age = [row for row in samples if row[0].startswith("generated-age/")]
    expected_ages = {
        f"generated-age/{rid}/{region}/{label}"
        for rid, region, label in product(
            d["transaction_age_contract"]["consumers"],
            ("urban", "nonurban"),
            (
                "reference-before",
                "reference-on",
                "reference-after",
                "anniversary-before",
                "anniversary-on",
                "anniversary-after",
            ),
        )
    }
    age_ids = [row[0] for row in age]
    expect_combinations(age_ids, expected_ages, "regional transaction boundaries")
    age_deletions = sum(
        require_rejection(
            lambda: expect_combinations(
                age_ids[:i] + age_ids[i + 1 :],
                expected_ages,
                "regional transaction boundaries",
            ),
            name,
        )
        for i, name in enumerate(age_ids)
    )
    claim_ages = {
        cid: c["transaction_age"]
        for cid, c in d["claims"].items()
        if "transaction_age" in c
    }
    require(
        len(claim_ages) == 2 * len(d["transaction_age_contract"]["consumers"]),
        "missing claim date classes",
    )
    for name, facts, _, finals in age:
        _, rid, region, label = name.split("/")
        classification = d["transaction_age_contract"]["classes"][label]
        result = finals[rid]
        if classification in ("over-age", "future"):
            require(
                result and classification in {claim_ages.get(c) for c in result[1]},
                f"{name}: selected claim date class differs",
            )
        key = next(
            k
            for k, v in engine.rules[rid]["conditions"].items()
            if v["op"] == "transaction-age"
        )
        for mode in (
            "future-as-over-age",
            "reference-exclusive",
            "anniversary-exclusive",
            "swap-region-years",
        ):
            # Each control is checked against an independent downstream output snapshot on applicable cases.
            target = {
                "future-as-over-age": "reference-after",
                "reference-exclusive": "reference-on",
                "anniversary-exclusive": "anniversary-on",
                "swap-region-years": "anniversary-before"
                if region == "urban"
                else "anniversary-on",
            }[mode]
            if label != target:
                continue
            one = engine.evaluate(facts, (rid, mode, key, None))
            require(
                any(
                    engine.output(r, one(r)[0], facts, one) != out
                    for r, out in finals.items()
                ),
                f"{name}: {mode} date mutant survived",
            )
            age_kills += 1
    return (
        len(event_cases),
        event_kills,
        len(observations),
        future_kills,
        len(age),
        age_kills,
        age_deletions,
    )


def check_review6_pairs(engine, samples):
    """Require the exact one-fact counterexamples for the omitted source conditions."""
    checks = (
        (
            "crosscheck-case",
            "reported",
            "actual-price-date-adoption/crosscheck-report-reported",
            "actual-price-date-adoption/crosscheck-report-unreported",
            "record",
            "unreported",
        ),
        (
            "appraisal-unit",
            "scope",
            "land-and-improvements-unit/joint-1",
            "land-and-improvements-unit/unknown-scope-joint-case-confirmed",
            "joint",
            "scope",
        ),
        (
            "recognition-date",
            "added",
            "supplemental-notice/expansion",
            "supplemental-notice/expansion-target-original",
            "expansion",
            "original",
        ),
        (
            "restriction-state",
            "kind",
            "direct-project-restriction/direct",
            "direct-project-restriction/direct-change",
            "direct",
            "pre-change",
        ),
        (
            "restriction-state",
            "procedure",
            "direct-project-restriction/ordinary-change",
            "direct-project-restriction/procedure-change",
            "current",
            "pre-change",
        ),
    )
    by_name = {name: (facts, finals) for name, facts, _, finals in samples}
    for rid, condition, left, right, first, second in checks:
        require(
            left in by_name and right in by_name,
            f"{rid}/{condition}: missing round-6 pair",
        )
        af, afinals = by_name[left]
        bf, bfinals = by_name[right]
        ak, aa = engine.evaluate(af)(rid)
        bk, ba = engine.evaluate(bf)(rid)
        require(
            (ak, bk) == (first, second) and afinals[rid] != bfinals[rid],
            f"{rid}/{condition}: no final-decision flip",
        )
        require(
            {k for k in aa if aa[k] != ba[k]} == {condition},
            f"{rid}/{condition}: not unique cause",
        )
        require(
            {
                k
                for k in af.keys() | bf.keys()
                if af.get(k, MISSING) != bf.get(k, MISSING)
            }
            == {engine.rules[rid]["conditions"][condition]["field"]},
            f"{rid}/{condition}: not one changed fact",
        )
    return len(checks)


def mutations_for(d, engine):
    for rid, r in engine.rules.items():
        for name, a in r["conditions"].items():
            if a["op"] == "date":
                for status in ("before", "pass"):
                    yield rid, "force", name, status
                yield rid, "negate", name, None
                yield rid, "swap-unknown-absent", name, None
                yield rid, "threshold-exclusive", name, None
                for field in d["event_fields"]:
                    if (
                        field != a["field"]
                        and field in r["date"]["event_substitutions"]
                    ):
                        yield rid, "event-source", name, field
            elif a["op"] in {"enum", "transaction-age"} or (
                a["op"] == "rule" and "in" not in a and "equals_field" not in a
            ):
                for status in a["values"]:
                    yield rid, "force", name, status
            else:
                for value in (False, True):
                    # Forcing this atom true cannot bypass the identical sales-target output scope.
                    if (rid, name, value) == ("crosscheck-case", "sales", True):
                        continue
                    yield rid, "force", name, value
                yield rid, "negate", name, None
            if a["op"] == "ge":
                yield rid, "threshold-exclusive", name, None
            if a["op"] == "rule":
                for substitute in a.get("substitutes", []):
                    yield rid, "rule-source", name, substitute
                for label in a.get("stage_substitutions", {}):
                    yield rid, "stage-rule-source", name, label
        for label in r.get("keep_only", {}):
            yield rid, "keep-only", None, label
        for i, (expr, _) in enumerate(r.get("rows", [])):
            for path in operators(expr, (i,)):
                yield rid, "swap-connective", None, path
        if "date" in r:
            modes = {"and": "either", "either": "and", "first": "and"}
            yield rid, "date-profile", None, modes[r["date"]["profile"]]
            if r["date"]["profile"] == "first":
                yield rid, "date-profile", None, "either"
            for i in range(2):
                yield rid, "only-event", None, i
            # 'either' already implements the later on a known pair; omit that equivalent edit.
            if r["date"]["profile"] != "either":
                yield rid, "date-extremum", None, "later"
            else:
                yield rid, "date-extremum", None, "first"


def check_mutants(d, engine, samples):
    generated = list(mutations_for(d, engine))
    unique(generated, "duplicate behavioral mutant")
    killed = {}
    final_kills = {}
    for mutant in generated:
        rid, mode, target, extra = mutant
        for name, facts, _, finals in samples:
            # Only observed user-facing result/action/claim changes kill a mutant.
            one = engine.evaluate(facts, mutant)
            changed = {
                r
                for r, want in finals.items()
                if engine.output(r, one(r)[0], facts, one) != want
            }
            if changed:
                killed.setdefault(mutant, name)
                final_consumer = engine.rules[rid].get("date", {}).get("consumer")
                if final_consumer in changed or rid in changed:
                    final_kills.setdefault(mutant, name)
    require(
        len(killed) == len(generated),
        "behavioral mutants survived: "
        + str(sorted(set(generated) - killed.keys(), key=str)),
    )
    for m in generated:
        contract = engine.rules[m[0]].get("date")
        # Missing vs absent in conjunctive rules is intentionally diagnostic-only.
        if (
            contract
            and contract.get("final_mutation_policy")
            == "required-except-diagnostic-status"
            and m[1] != "swap-unknown-absent"
        ):
            require(m in final_kills, f"{m}: no downstream final-decision kill")
    review = d["review_counterexamples"]
    require(
        {r["finding"] for r in review}
        == {"5.1", "5.2", "5.3", "5.4/type", "5.4/area", "5.4/relative"},
        "round-5 regression inventory incomplete",
    )
    for record in review:
        rid, op, slots, extra = record["mutant"]
        mutations = [(rid, op, slot, extra) for slot in slots]
        if compound := record.get("compound"):
            mutations.append(tuple(compound))
        consumer = record["consumer"]
        facts = record["facts"]
        fixed = [
            ff[consumer] for _, f, _, ff in samples if f == facts and consumer in ff
        ]
        require(fixed, f"{record['finding']}: named counterexample not a fixed case")
        for mutation in mutations:
            require(
                mutation in killed, f"{record['finding']}: review mutant not killed"
            )
            one = engine.evaluate(facts, mutation)
            actual = engine.output(consumer, one(consumer)[0], facts, one)
            baseline = engine.evaluate(facts)
            for protected in record.get("unchanged", []):
                require(
                    engine.output(protected, one(protected)[0], facts, one)
                    == engine.output(
                        protected, baseline(protected)[0], facts, baseline
                    ),
                    f"{record['finding']}: unrelated output changed: {protected}",
                )
            require(
                all(actual != want for want in fixed),
                f"{record['finding']}: exact final-decision mutant survived",
            )
    return killed, final_kills


# Legacy input hypotheses for cases intentionally omitting a different decision.
OMIT = {
    ("actual-price-date-adoption", "four-years-special-reason-verified"): {
        "general-main-method"
    },
    ("actual-price-date-adoption", "four-years-special-reason-unverified"): {
        "general-main-method"
    },
    **{
        ("same-1989-building-2013-cap", n): {"building-area-cap"}
        for n in ("later-building", "later-permitted", "later-permit-unknown")
    },
}


def oracle_decision(x):
    return (
        x["result"],
        x["selected_claim_ids"],
        [
            (
                a["claim_id"],
                a["action"],
                a["code"],
                {
                    k: v
                    for k, v in a.items()
                    if k not in ("claim_id", "action", "code", "effect")
                },
            )
            for a in x["required_action"]
        ],
    )


def check_claim_strength(claim, quoted_sources, cid):
    kind, effect, state = (claim.get(k) for k in ("kind", "effect", "status"))
    require(kind in CLAIM_LABELS, f"{cid}: invalid claim strength")
    if kind == "law":
        require(
            effect in {"may", "must", "must-not"}
            and state in {"source_checked", "reviewed"}
            and set(claim["evidence_refs"]) & quoted_sources,
            f"{cid}: legal effect without verified source quote",
        )
    else:
        require(
            effect is None
            and state == ("hold" if kind == "out_of_scope" else "candidate"),
            f"{cid}: non-law claim exposes a legal effect or source_checked status",
        )
    if (
        claim.get("transaction_age") == "future"
        or cid == "land.acquire.alternative.adoption-guidance"
    ):
        require(
            kind == "pilot_policy",
            f"{cid}: conditional guidance/non-adoption is a pilot policy",
        )


def check_claim_strengths(d):
    # The inventory checker also independently matches these body excerpts against the pinned Git blobs.
    quoted = {
        eid
        for eid, e in d["evidence"].items()
        if e["kind"] == "source"
        and any(
            norm(q["quote"])
            for q in d["requirement_inventory"]["by_evidence"].get(eid, ())
        )
    }
    counts, kills = Counter(), 0
    for cid, c in d["claims"].items():
        check_claim_strength(c, quoted, cid)
        counts[c["kind"]] += 1
        mutants = (
            [(c, set()), (c | {"kind": "pilot_policy"}, quoted)]
            if c["kind"] == "law"
            else [
                (c | {"status": "source_checked"}, quoted),
                (c | {"effect": "must"}, quoted),
                (c | {"effect": "must-not"}, quoted),
            ]
        )
        if c.get("transaction_age") == "future":
            mutants.append(
                (
                    c
                    | {"kind": "law", "effect": "must-not", "status": "source_checked"},
                    quoted,
                )
            )
        if cid == "land.acquire.alternative.adoption-guidance":
            mutants.append(
                (
                    c | {"kind": "law", "effect": "must", "status": "source_checked"},
                    quoted,
                )
            )
        for mutant, sources in mutants:
            try:
                check_claim_strength(mutant, sources, cid)
            except Invalid:
                kills += 1
            else:
                raise Invalid(f"{cid}: claim strength mutant survived")
    return counts, kills


def check_result_strength(result, selected, claims, label):
    require(
        result in {"select", "hold", "forbid"}
        and selected
        and set(selected) <= claims.keys(),
        f"{label}: invalid decision strength/claims",
    )
    if result == "forbid":
        require(
            any(
                claims[c]["kind"] == "law" and claims[c]["effect"] == "must-not"
                for c in selected
            ),
            f"{label}: legal prohibition without a must-not law claim",
        )


def check_cases(d, engine):
    claims, evidence = d["claims"], d["evidence"]
    selected, cited = set(), set()
    samples = []
    counts = Counter(groups=len(d["pairs"]), claims=len(claims), evidence=len(evidence))
    unique([g["id"] for g in d["pairs"]], "duplicate group")
    for cid, c in claims.items():
        rs = c["evidence_refs"]
        unique(rs, f"{cid}: duplicate evidence ref")
        require(
            rs and set(rs) <= evidence.keys(), f"{cid}: unknown/empty evidence refs"
        )
        cited.update(rs)
    require(cited == evidence.keys(), "unreferenced evidence")
    for g in d["pairs"]:
        gid = g["id"]
        unique([c["id"] for c in g["cases"]], f"{gid}: duplicate case")
        for c in g["cases"]:
            counts["cases"] += 1
            name = gid + "/" + c["id"]
            decisions = c["expect"]
            counts["decisions"] += len(decisions)
            ids = [x["decision_id"] for x in decisions]
            unique(ids, f"{name}: duplicate decision")
            facts = g["common_facts"] | c["facts_patch"]
            one = engine.evaluate(facts)
            oracle = engine.emitted(gid, facts, one)
            public = {r["decision_id"]: r for r in engine.decide(gid, facts)}
            require(
                set(ids) == oracle.keys() - OMIT.get((gid, c["id"]), set()),
                f"{name}: missing/extra decision",
            )
            observed = {}
            for x in decisions:
                key = name + "/" + x["decision_id"]
                r, cs, actions, es = (
                    x[k]
                    for k in (
                        "result",
                        "selected_claim_ids",
                        "required_action",
                        "evidence",
                    )
                )
                require(r in {"hold", "select", "forbid"}, f"{key}: invalid result")
                unique(cs, f"{key}: duplicate selected claim")
                unique(es, f"{key}: duplicate evidence")
                check_result_strength(r, cs, claims, key)
                require(
                    set(es) == {e for cid in cs for e in claims[cid]["evidence_refs"]},
                    f"{key}: evidence != selected union",
                )
                selected.update(cs)
                triples = []
                for b in actions:
                    cid = b["claim_id"]
                    require(
                        cid in cs and b["effect"] == claims[cid]["effect"],
                        f"{key}: action claim/effect mismatch",
                    )
                    if b["action"] == "ask":
                        require(b["effect"] is None, f"{key}: ask is not legal effect")
                    triples.append((cid, b["action"], b["code"]))
                unique(triples, f"{key}: duplicate action")
                require(
                    oracle_decision(x) == oracle[x["decision_id"]],
                    f"{key}: unexpected outcome/claim/action",
                )
                require(
                    public[x["decision_id"]] == (x | {"evidence": sorted(es)}),
                    f"{key}: serialized output differs",
                )
                observed[engine.roots[gid][x["decision_id"]]] = oracle_decision(x)
            # A legacy regression may intentionally omit a decision; do not treat omission as a kill.
            observed.update(
                {
                    rid: None
                    for dec, rid in engine.roots[gid].items()
                    if dec not in oracle
                }
            )
            samples.append((name, facts, {r: one(r)[0] for r in observed}, observed))
    return counts, selected, samples


def coverage_samples(d):
    groups = {g["id"]: g["common_facts"] for g in d["pairs"]}
    known = {}
    for suite, spec in d["coverage_cases"].items():
        unique([row[0] for row in spec["cases"]], f"{suite}: duplicate coverage case")
        for cid, patch, expected, outputs in spec["cases"]:
            name, facts = f"{suite}/{cid}", groups[spec["base_group"]] | patch
            known[name] = facts
            yield name, facts, expected, outputs
    age = d["transaction_age_contract"]
    require(
        age["years"] == {"urban": 3, "nonurban": 5},
        "regional 3/5-year source contract changed",
    )
    require(
        age["classes"]
        == {
            "reference-before": "within",
            "reference-on": "within",
            "reference-after": "future",
            "anniversary-before": "over-age",
            "anniversary-on": "within",
            "anniversary-after": "within",
        },
        "date window class contract changed",
    )
    by_rule = {
        rid: spec
        for rid, rule in d["rules"].items()
        for spec in rule["conditions"].values()
        if spec["op"] == "transaction-age"
    }
    require(
        by_rule.keys() == age["consumers"].keys(),
        "date window oracle missing a consumer",
    )
    for rid, spec in by_rule.items():
        contract = age["consumers"][rid]
        anchor = known[contract["anchor"]]
        reference = date.fromisoformat(value_at(anchor, spec["as_of"]))
        for region, years in age["years"].items():
            # Shift the year directly; the October test anchor requires no leap-day adjustment.
            boundaries = {
                "reference": reference,
                "anniversary": reference.replace(year=reference.year - years),
            }
            for boundary, center in boundaries.items():
                for label, delta in (("before", -1), ("on", 0), ("after", 1)):
                    kind = age["classes"][f"{boundary}-{label}"]
                    expected = contract[kind]
                    require(rid in expected, f"{rid}: missing age-output expectation")
                    patch = {
                        spec["area"]: region,
                        spec["field"]: (center + timedelta(days=delta)).isoformat(),
                    }
                    yield (
                        f"generated-age/{rid}/{region}/{boundary}-{label}",
                        anchor | patch,
                        expected,
                        {
                            rule: f"{rule}/{outcome}" if outcome is not None else None
                            for rule, outcome in expected.items()
                        },
                    )


CONDITION_WITNESSES = {
    "art24_use_change_version": {"not-occurred-clearing-unconfirmed"},
    "building-price-method": {"condo-fact-unsupplied"},
    "use-change-land-use": {
        f"{d}-{p}-{v}"
        for d, p, v in product(("yes", "unknown"), (True, False, None), (True, False))
    },
}

# These are structural impossibilities, not exclusions derived from surviving fixtures.
IMPOSSIBLE_CONDITION_PAIRS = {
    "controlling-publication-date": {
        ("stage", None, "act", True)
    },  # Art. 70 stage itself must pass.
    "general-crosscheck": {
        ("proposed", False, "same", True)
    },  # No proposed method cannot equal the primary one.
    "building-price-method": {
        ("in_scope", False, "condo", b) for b in (True, False)
    },  # Missing can only yield null.
}


def condition_levels(spec):
    op = spec["op"]
    if op == "date":
        return DATE_STATES
    if op in ("enum", "transaction-age"):
        return (*spec["values"], spec.get("unknown"))
    if op == "rule" and "in" not in spec and "equals_field" not in spec:
        return tuple(spec["values"])
    if "equals_field" in spec:
        return (True, False, None)
    if op in ("rule", "present", "supplied") or spec.get("unknown") is False:
        return (True, False)
    return (True, False, None)


def final_pair_samples(d, engine):
    groups = {g["id"]: g["common_facts"] for g in d["pairs"]}
    suites = d["pairwise_contracts"]
    witness = d["condition_pair_witnesses"]
    expect_combinations(witness, CONDITION_WITNESSES, "extra condition witness suites")
    required = {rid: engine.inputs(rid) for rid in engine.rules if engine.inputs(rid)}
    expect_combinations(suites, required, "pairwise decision tables")
    for rid, suite in suites.items():
        axes = tuple(suite["axes"])
        expect_combinations(axes, required[rid], f"{rid} pairwise input axes")
        values = tuple(suite["axes"].values())
        for axis, levels in zip(axes, values):
            require(
                None in levels and len(levels) > 1,
                f"{rid}/{axis}: missing explicit unknown or known fact",
            )
            unique(levels, f"{rid}/{axis}: duplicate representative fact")
        rule = engine.rules[rid]
        selected = [rid]
        if "outputs" not in rule:
            selected.append(
                rule["date"]["consumer"]
                if "date" in rule
                else {
                    "1989-building-qualification": "construction-land-use",
                    "decree38-substantive": "controlling-publication-date",
                }[rid]
            )
        require(
            suite["observed"] == selected
            and any("outputs" in engine.rules[r] for r in selected),
            f"{rid}: pairwise oracle must pin a real final consumer",
        )
        output_tables = [r for r in selected if "outputs" in engine.rules[r]]
        base = groups[suite["base_group"]] | suite["defaults"]
        cardinality = 2 if len(axes) > 1 else 1
        patches = {}
        for pair in combinations(range(len(axes)), cardinality):
            for indexes in product(*(range(len(values[i])) for i in pair)):
                case = ";".join(f"{i}:{j}" for i, j in zip(pair, indexes))
                patches[case] = {axes[i]: values[i][j] for i, j in zip(pair, indexes)}
        expect_combinations(suite["cases"], patches, f"{rid} concrete pairs")
        expect_combinations(
            set(suite["cases"].values()),
            range(len(suite["palette"])),
            f"{rid} oracle palette",
        )
        for case, patch in patches.items():
            keys, refs = suite["palette"][suite["cases"][case]]
            require(
                len(keys) == len(selected) and len(refs) == len(output_tables),
                f"{rid}/{case}: invalid indexed oracle",
            )
            yield (
                f"pairwise/{rid}/{case}",
                base | patch,
                dict(zip(selected, keys)),
                dict(zip(output_tables, refs)),
            )
        if rid in witness:
            expect_combinations(
                (row[0] for row in witness[rid]),
                CONDITION_WITNESSES[rid],
                f"{rid} extra condition witnesses",
            )
            for case, patch, key, ref in witness[rid]:
                yield f"pairwise/{rid}/{case}", base | patch, {rid: key}, {rid: ref}


def check_final_pairs(d, engine, pairwise):
    """Test concrete facts, then insert competing real rows before normal branch selection."""
    interceptions = {}
    seen = defaultdict(set)
    for name, _, _, _ in pairwise:
        _, rid, case = name.split("/")
        require(case not in seen[rid], f"{name}: duplicate generated pair")
        seen[rid].add(case)
    fixed = d["pairwise_contracts"]
    expect_combinations(seen, fixed, "generated pairwise suites")
    deletion_kills = 0
    for rid, cases in seen.items():
        expected = {*fixed[rid]["cases"], *CONDITION_WITNESSES.get(rid, ())}
        expect_combinations(cases, expected, f"{rid} generated pairs")
        removed = min(expected)
        deletion_kills += require_rejection(
            lambda: expect_combinations(cases - {removed}, expected, rid),
            f"{rid} concrete pair deletion",
        )
    required = {
        ("restriction-state", "direct", "procedure", "zoning-facts"),
        ("actual-basis-eligibility", "reported", "adequate", "report"),
    }
    examples = {}
    observed = defaultdict(set)
    for name, facts, keys, finals in pairwise:
        one = engine.evaluate(facts)
        for rid, key in keys.items():
            require(
                one(rid)[0] == key,
                f"{name}/{rid}: expected {key!r}, got {one(rid)[0]!r}",
            )
        for rid, want in finals.items():
            require(
                engine.output(rid, one(rid)[0], facts, one) == want,
                f"{name}/{rid}: pinned final output differs",
            )
        rid = next(iter(keys))
        rule = engine.rules[rid]
        atoms = one(rid)[1]
        observed[rid].update(
            (a, atoms[a], b, atoms[b]) for a, b in combinations(atoms, 2)
        )
        if not (want := finals.get(rid)) or want[0] == "hold" or "rows" not in rule:
            continue
        for unknown in (n for n, val in atoms.items() if val is None):
            for decided, val in atoms.items():
                if val is None:
                    continue
                for _, target in rule["rows"]:
                    if (rule["outputs"].get(target) or [None])[0] != "hold":
                        continue
                    if not scope_matches(engine.scope(rid, target), facts):
                        continue
                    signature = (rid, unknown, decided, val, target)
                    intercept = ["and", ["is", unknown, None], ["is", decided, val]]
                    interceptions.setdefault(
                        signature, (facts, want, intercept, target)
                    )
                    control = (rid, unknown, decided, target)
                    if (
                        control in required
                        and val is (rid == "restriction-state")
                        and (
                            keys[rid]
                            == (
                                "pre-change"
                                if rid == "restriction-state"
                                else "inadequate"
                            )
                        )
                    ):
                        examples.setdefault(
                            control, (facts, want, ["is", unknown, None], target)
                        )
    for rid, witnessed in observed.items():
        conditions = engine.rules[rid]["conditions"]
        possible = {
            (a, x, b, y)
            for a, b in combinations(conditions, 2)
            for x, y in product(
                condition_levels(conditions[a]), condition_levels(conditions[b])
            )
        }
        expect_combinations(
            witnessed,
            possible - IMPOSSIBLE_CONDITION_PAIRS.get(rid, set()),
            f"{rid} reachable condition pairs",
        )
    expect_combinations(examples, required, "round-8 early hold controls")
    jobs = list(interceptions.items()) + list(examples.items())
    for sig, (facts, want, intercept, target) in jobs:
        rid = sig[0]
        r = engine.rules[rid]
        earlier = r | {"rows": [[intercept, target], *r["rows"]]}
        mutant = engine.evaluate(facts, row_override=(rid, earlier))
        require(
            engine.output(rid, mutant(rid)[0], facts, mutant) != want,
            f"{sig}: real-row intercept survived",
        )
    return (
        len(pairwise),
        sum(len(row[3]) for row in pairwise),
        sum(map(len, observed.values())),
        len(jobs),
        deletion_kills,
    )


def set_path(root, path, value):
    target = root
    for part in path[:-1]:
        target = target[part]
    target[path[-1]] = value


def altered(engine, rid, rule):
    # Mutate the actual rule read by both the evaluator and action resolver,
    # without changing the contract, the raw facts or any other table.
    shadow = object.__new__(Decisions)
    shadow.__dict__ = engine.__dict__ | {"rules": engine.rules | {rid: rule}}
    return shadow


def group_output(engine, group, facts):
    return engine.emitted(group, facts, engine.evaluate(facts))


def check_dependencies(d, engine, samples):
    """Replay a complete group with adversarial raw copies of each upstream decision."""
    actual = {
        (rid, path, source)
        for rid, rule in engine.rules.items()
        for path, source, _ in rule_links(rule)
    }
    declared = [
        (rid, tuple(path), source) for rid, path, source in d["dependency_contract"]
    ]
    expect_combinations(declared, actual, "upstream condition and action bindings")
    by_table = defaultdict(list)
    for _, facts, keys, finals in samples:
        for rid, want in finals.items():
            by_table[rid].append((facts, keys[rid], want))
    cases = kills = holds = 0
    touched = set()
    dependent_groups = set()
    for group, decisions in engine.roots.items():
        for dec, rid in decisions.items():
            for path, source, spec in rule_links(engine.rules[rid]):
                touched.add((rid, path, source))
                dependent_groups.add(group)
                label = f"{group}/{rid}/{path}/{source}"
                alias = spec.get("standalone", source)
                if spec.get("from_action"):
                    domain = [
                        None,
                        *(
                            a[2]
                            for out in engine.rules[source]["outputs"].values()
                            for a in out[2]
                            if a[1] == spec["from_action"]
                        ),
                    ]
                    if path[0] == "output":
                        alias = path[
                            -1
                        ]  # Looks exactly like the required action argument.
                else:
                    producer = engine.rules[source]
                    domain = (
                        sorted(DATE_OUTCOMES)
                        if "date" in producer
                        else list(dict.fromkeys(k for _, k in producer["rows"]))
                    )
                require(
                    alias not in engine.inputs(rid),
                    f"{label}: standalone field still consumed",
                )
                mutant_rule = deepcopy(engine.rules[rid])
                if path[0] == "output":
                    set_path(mutant_rule["outputs"], path[1:], {"fact": alias})
                    mutant = altered(engine, rid, mutant_rule)
                else:
                    # Fault: read the same-named standalone value instead of the computed rule value.
                    mutant = engine
                witnesses = {}
                for facts, key, want in by_table[rid]:
                    if path[0] == "output" and path[1] != key:
                        continue
                    one = engine.evaluate(facts)
                    value = engine.rule_value(
                        spec if path[0] == "condition" else spec | {"source": source},
                        facts,
                        one,
                    )
                    for conflict in domain:
                        if value == conflict or (value, conflict) in witnesses:
                            continue
                        adversarial = facts | {alias: conflict}
                        actual_group = group_output(engine, group, adversarial)
                        require(
                            actual_group.get(dec) == want,
                            f"{label}/{value!r} vs {conflict!r}: downstream did not use actual decision",
                        )
                        if path[0] == "output":
                            changed = group_output(mutant, group, adversarial)
                        else:
                            flip = engine.project_rule_value(
                                spec, value_at(adversarial, alias), adversarial
                            )
                            changed = engine.emitted(
                                group,
                                adversarial,
                                engine.evaluate(
                                    adversarial, (rid, "force", path[1], flip)
                                ),
                            )
                        if changed != actual_group:
                            witnesses[value, conflict] = want
                require(
                    witnesses,
                    f"{label}: no observable standalone-input mutant in this group",
                )
                cases += len(witnesses)
                holds += sum(
                    want is not None and want[0] == "hold"
                    for want in witnesses.values()
                )
                kills += 1
    expect_combinations(touched, actual, "dependencies reachable by emitted groups")
    return len(dependent_groups), cases, kills, holds


# Source-backed candidate gates, distinct from routing inputs and optional facts.
# The combinations are generated from pinned requirement inventory mappings, not
# inferred from rows that may already collapse false to unknown.
SELECTION_EVIDENCE = {
    "actual-gate.1": "actual-basis-eligibility",
    "sales-evidence.1": "crosscheck-case",
    "adjustment-eligibility.1": "adjustment-case",
    "comp-alt.1": "compensation-alt-method",
}


def check_mandatory_requirements(d, engine):
    contract = d["mandatory_requirements"]
    required = {
        (rid, atom)
        for eid, mapped in SELECTION_EVIDENCE.items()
        for q in d["requirement_inventory"]["by_evidence"][eid]
        for item in q["items"]
        for rid, atom in item.get("conditions", ())
        if rid == mapped
    }
    # The sales age requirement includes the conditional exception; add the separate
    # same-project exclusion and the independent legal different-method requirement.
    required |= {
        ("adjustment-case", "same"),
        ("general-crosscheck", "same"),
        ("recognition-date", "added"),
        ("recognition-date", "cause"),
        ("collateral-agreement", "conflict"),
    }
    # A failed requirement of a special branch can establish the lawful default
    # instead of producing a prohibition. Verification of evidence, routing facts,
    # and historical-version gaps are not treated as confirmed legal failures.
    required |= {
        ("decree38-substantive", a)
        for a in d["decisive_fact_contracts"]["decree38-substantive"]["criteria"]
    }
    required |= {("1989-building-qualification", a) for a in ("exists", "unpermitted")}
    required |= {
        ("construction-land-use", "permit"),
        ("use-change-land-use", "permit"),
        ("illegal-land-use", "included"),
        ("building-price-method", "condo"),
        ("appraisal-unit", "example"),
        ("appraisal-unit", "practice"),
        ("time-adjustment-index", "local_available"),
        ("time-adjustment-index", "replacement"),
        ("whole-land-method", "available"),
        ("whole-land-method", "unsuited"),
    }
    expect_combinations(
        ((row["table"], row["atom"]) for row in contract),
        required,
        "source-inventoried mandatory selection and lawful default gates",
    )
    common = {g["id"]: g["common_facts"] for g in d["pairs"]}
    cases = kills = 0
    for row in contract:
        rid, atom, group = (row[k] for k in ("table", "atom", "group"))
        consumer = row.get("consumer", rid)
        dec = engine.rules[consumer]["emit"][group]
        hold_dec = engine.rules[row.get("hold_consumer", consumer)]["emit"][group]
        failure = row.get("failure_result", "forbid")
        label = f"{group}/{rid}/{atom}"
        base = common[group] | row["base"]
        other_unknowns = [None, *row["independent_unknowns"]]
        # For each other mandatory atom becoming unknown, a confirmed failure of
        # this one still wins, and clearing it to unknown only holds the decision.
        for companion in other_unknowns:
            context = (
                replace_fact(base, companion, None) if companion is not None else base
            )
            outcomes = []
            for failed, atom_value in zip((True, False), row["atom_values"]):
                patch, want = (
                    (row["failed"], failure) if failed else (row["unknown"], "hold")
                )
                facts = context | patch
                one = engine.evaluate(facts)
                emitted = engine.emitted(group, facts, one)
                out = emitted.get(dec if failed else hold_dec)
                require(
                    one(rid)[1][atom] == atom_value
                    and out
                    and out[0] == want
                    and (
                        row["ground"] in out[1]
                        if failed
                        else failure != "forbid"
                        or not emitted.get(dec)
                        or row["ground"] not in emitted[dec][1]
                    ),
                    f"{label}/{companion}: {patch} must produce {want} with the appropriate ground",
                )
                cases += 1
                outcomes.append((facts, (emitted.get(dec), emitted.get(hold_dec))))
            for (facts, want), flip in zip(outcomes, reversed(row["atom_values"])):
                changed = engine.emitted(
                    group, facts, engine.evaluate(facts, (rid, "force", atom, flip))
                )
                require(
                    (changed.get(dec), changed.get(hold_dec)) != want,
                    f"{label}/{companion}: false↔unknown mutant survived",
                )
                kills += 1
    return len(required), cases, kills


def expression_atoms(expr):
    if expr is True:
        return set()
    if expr[0] == "is":
        return {expr[1]}
    return set().union(*(expression_atoms(child) for child in expr[1:]))


def ground_profiles(d, engine, group, grounds, common):
    """Exhaust finite guard truth profiles, sharing facts between every dependent atom.

    Partition independent raw fact axes, retaining one witness per resulting
    atom/scope signature before multiplying the components. This is an exact
    finite projection, not a pairwise approximation of a multi-input guard.
    """
    domains = defaultdict(list)
    scope_fields = set()

    def add(field, levels):
        for v in levels:
            if v not in domains[field]:
                domains[field].append(v)

    refs = {
        (rid, atom) for rid, key, expr in grounds for atom in expression_atoms(expr)
    }
    scopes_by_field = defaultdict(list)
    for rid, key, _ in grounds:
        for field, vals in engine.scope(rid, key).items():
            scope_fields.add(field)
            scopes_by_field[field].append(vals)
            add(field, (*vals, None))
    for rid, _ in refs:
        for field, vals in d["pairwise_contracts"][rid]["axes"].items():
            add(field, vals)
    for rid, atom in refs:
        spec = engine.rules[rid]["conditions"][atom]
        for dep in atom_inputs(engine, spec):
            require(
                dep in domains,
                f"{group}/{rid}/{atom}: ground axis not enumerated: {dep}",
            )
        if spec["op"] == "supplied":
            add(spec["field"], (MISSING,))
    raw_axis_fields = {
        field
        for rid, atom in refs
        for field in atom_inputs(engine, engine.rules[rid]["conditions"][atom])
    }
    for field, families in scopes_by_field.items():
        if field not in raw_axis_fields:
            witnesses = {}
            # Values indistinguishable in all scope guards need only one raw witness.
            for v in domains[field]:
                signature = tuple(v in vals for vals in families)
                if any(signature) or len(families) != len(grounds):
                    witnesses.setdefault(signature, v)
            domains[field] = list(witnesses.values())
    components = []
    for ref in sorted(refs):
        rid, atom = ref
        spec = engine.rules[rid]["conditions"][atom]
        fields = atom_inputs(engine, spec)
        if spec["op"] == "rule":
            action_sources = {spec["source"]} if "from_action" in spec else set()
            action_sources |= {
                source
                for node in engine.dependencies(spec["source"])
                for _, source, link in rule_links(engine.rules[node])
                if "from_action" in link
            }
            for source in action_sources:
                fields |= {
                    f
                    for k in engine.rules[source]["outputs"]
                    for f in engine.scope(source, k)
                }
        # Scope projection for action references may attach existing shared axes.
        for field in fields - domains.keys():
            add(field, (value_at(common, field),))
        here = [(fs, rs) for fs, rs in components if fields & fs]
        for fs, rs in here:
            components.remove((fs, rs))
            fields |= fs
        components.append((fields, [ref, *(rr for _, rs in here for rr in rs)]))
    covered = set().union(*(fs for fs, _ in components))
    components.extend(({f}, []) for f in sorted(scope_fields - covered))
    blocks = []
    for fields, atoms in components:
        fields = sorted(fields)
        scopes = [field for field in fields if field in scope_fields]
        variants = {}
        for vals in product(*(domains[field] for field in fields)):
            patch = tuple(zip(fields, vals))
            facts = common
            for field, value in patch:
                facts = replace_fact(facts, field, value)
            one = engine.evaluate(facts)
            v = tuple(
                engine.atom(engine.rules[rid]["conditions"][atom], facts, one)
                for rid, atom in atoms
            )
            seen = tuple(value_at(facts, f) for f in scopes)
            variants.setdefault(
                (v, seen), (patch, list(zip(atoms, v)), list(zip(scopes, seen)))
            )
        blocks.append(tuple(variants.values()))
    for parts in product(*blocks):
        yield (
            chain.from_iterable(patch for patch, _, _ in parts),
            dict(chain.from_iterable(a for _, a, _ in parts)),
            dict(chain.from_iterable(s for _, _, s in parts)),
        )


def ground_witnesses(d, engine, check_profile=None, check_hold_profile=None):
    """Replay applicable profiles; retain a witness per row pair and exclusion bundle."""
    spec = d["precedence_contract"]["grounds"]
    outputs = {
        (rid, k)
        for rid, r in engine.rules.items()
        for k, (_, cs, _) in r.get("outputs", {}).items()
        if any(d["claims"][cid]["kind"] in ("law", "pilot_policy") for cid in cs)
    }
    expect_combinations(
        ((rid, key) for rid, rs in spec.items() for key in rs),
        outputs,
        "policy/legal ground row inventory",
    )
    common_by_group = {g["id"]: g["common_facts"] for g in d["pairs"]}
    for group, decisions in engine.roots.items():
        common = common_by_group[group]
        grounds = [
            (rid, key, e)
            for rid in decisions.values()
            for key, e in spec.get(rid, {}).items()
        ]
        policies, laws = [], []
        for rid, key, expr in grounds:
            kind = {
                d["claims"][cid]["kind"] for cid in engine.rules[rid]["outputs"][key][1]
            }
            if "pilot_policy" in kind:
                policies.append((rid, key, expr))
            if "law" in kind:
                laws.append((rid, key, expr))
        hold_rows = [
            (r, k, e)
            for r, k, e in grounds
            if engine.rules[r]["outputs"][k][0] == "hold"
        ]
        if not (policies and laws) and not (check_hold_profile and hold_rows and laws):
            continue
        witnesses = {}
        bundles = {}
        rule_for = {rid: dec for dec, rid in decisions.items()}
        ground_scopes = {(rid, key): engine.scope(rid, key) for rid, key, _ in grounds}
        for patch, atoms, scope in ground_profiles(d, engine, group, grounds, common):
            by_rule = defaultdict(dict)
            for (rid, atom), value in atoms.items():
                by_rule[rid][atom] = value

            def applicable(rows):
                return [
                    (r, k)
                    for r, k, expr in rows
                    if all(scope[f] in vs for f, vs in ground_scopes[r, k].items())
                    and predicate(expr, by_rule[r]) is True
                ]

            facts = None
            if check_hold_profile is not None and applicable(hold_rows):
                facts = common
                for field, val in patch:
                    facts = replace_fact(facts, field, val)
                check_hold_profile(group, rule_for, facts)
            ps = applicable(policies)
            if not ps:
                continue
            ls = applicable(laws)
            if not ls:
                continue
            unseen = {
                (p, legal_pair)
                for p, legal_pair in product(ps, ls)
                if (p, legal_pair) not in witnesses
            }
            # Assert all applicable grounds even when several exclusions share a
            # single user-facing decision, not just the first one that matched.
            excl = defaultdict(list)
            for r, k in ls:
                if engine.rules[r]["outputs"][k][0] == "forbid":
                    excl[r].append(k)
            bundle_keys = {
                (p, r, tuple(ks))
                for p, (r, ks) in product(ps, excl.items())
                if len(ks) > 1 and (p, r, tuple(ks)) not in bundles
            }
            if check_profile is None and not (unseen or bundle_keys):
                continue
            if facts is None:
                facts = common
                for field, val in patch:
                    facts = replace_fact(facts, field, val)
            if check_profile is not None:
                check_profile(group, rule_for, facts, ls)
            for p, legal_pair in unseen:
                witnesses[p, legal_pair] = (facts, tuple(ls))
            for bundle in bundle_keys:
                bundles[bundle] = (facts, tuple(ls))
        yield group, rule_for, witnesses, bundles


def check_precedence(d, engine, held=None):
    """Policy must not turn an applicable legal result into a policy-only result."""
    pinned = d["precedence_contract"]
    observed, observed_bundles = set(), set()
    cases = kills = profiles = 0

    def retained(output, decisions, law):
        r, k = law
        result, claims, _ = engine.rules[r]["outputs"][k]
        legal = {cid for cid in claims if d["claims"][cid]["kind"] == "law"}
        out = output.get(decisions[r])
        return (
            out is not None
            and legal <= set(out[1])
            and (result != "forbid" or out[0] == "forbid")
        )

    def check_profile(group, decisions, facts, laws):
        nonlocal profiles
        actual = group_output(engine, group, facts)
        missing = [law for law in laws if not retained(actual, decisions, law)]
        require(
            not missing, f"{group}: policy masks applicable laws {missing} on {facts}"
        )
        profiles += 1

    def check_hold_profile(group, decisions, facts):
        one = engine.evaluate(facts)
        actual = engine.emitted(group, facts, one)
        held.visit(
            group,
            facts,
            one,
            {r: out for r, dec in decisions.items() if (out := actual.get(dec))},
        )

    for group, decisions, overlaps, bundles in ground_witnesses(
        d, engine, check_profile, check_hold_profile if held else None
    ):
        for (p, legal_pair), (facts, _) in overlaps.items():
            observed.add((group, *p, *legal_pair))
            cases += 1
            pr, pk = p
            lr, lk = legal_pair
            if pr == lr:
                rule = engine.rules[pr]
                policy = rule["outputs"][pk]
                if pk == lk:
                    # Mixed output: keep the policy while erasing the legal ground.
                    def keep(cid):
                        return d["claims"][cid]["kind"] != "law"

                    policy = [
                        policy[0],
                        [cid for cid in policy[1] if keep(cid)],
                        [a for a in policy[2] if keep(a[0])],
                    ]
                first = [pinned["grounds"][pr][pk], pk]
                mutant = altered(
                    engine,
                    pr,
                    rule
                    | {
                        "rows": [first, *rule["rows"]],
                        "outputs": rule["outputs"] | {pk: policy},
                        "co_emit": {
                            k: v for k, v in rule.get("co_emit", {}).items() if k != pk
                        },
                    },
                )
            else:
                # Simulate a policy return short-circuiting an independent legal table.
                mutant = altered(
                    engine, lr, engine.rules[lr] | {"rows": [[True, None]]}
                )
            require(
                not retained(group_output(mutant, group, facts), decisions, legal_pair),
                f"{group}/{p} × {legal_pair}: policy masking mutant survived",
            )
            kills += 1
        for (p, r, keys), (facts, _) in bundles.items():
            observed_bundles.add((group, *p, r, *keys))
            cases += 1
            rule = engine.rules[r]
            require(
                rule.get("accumulate_exclusions"),
                f"{r}: may drop simultaneous exclusions",
            )
            mutant = altered(engine, r, rule | {"accumulate_exclusions": False})
            changed = group_output(mutant, group, facts)
            require(
                any(not retained(changed, decisions, (r, k)) for k in keys),
                f"{group}/{p}/{r}/{keys}: lost-ground mutant survived",
            )
            kills += 1
    expect_combinations(
        observed, map(tuple, pinned["overlaps"]), "reachable policy × law ground pairs"
    )
    expect_combinations(
        observed_bundles,
        map(tuple, pinned["bundles"]),
        "reachable policy × simultaneous legal grounds",
    )
    return profiles, len(observed), len(observed_bundles), cases, kills


DETACHED_DUTIES = {
    ("general-crosscheck", "omission", "land.general.crosscheck.omission-record")
}


def within_scope(axes, facts):
    # Oracle uses the published scope manifest, not the engine's output gate.
    return all(
        (type(value_at(facts, f)), value_at(facts, f)) in {(type(v), v) for v in vs}
        for f, vs in axes.items()
    )


class HoldObligations:
    """Cross all reachable hold outcomes with independently applicable must-claims."""

    def __init__(self, d, engine):
        self.engine = engine
        self.scopes = scope_contracts(d)
        self.rows = defaultdict(dict)
        self.witnesses = {}
        self.unknown_witnesses = {}
        self.holds = set()
        self.profiles = 0
        self.law_duties = {
            cid
            for cid, c in d["claims"].items()
            if (c["kind"], c["effect"]) == ("law", "must")
        }
        # Canonical snapshots establish triggers. A duty native to a hold
        # may have confirmed conditions (the existing different-method duty);
        # all other holds assert co-emissions, not new legal triggers.
        for oid, (rid, key, result, claims, actions) in d["output_oracle"].items():
            if oid != f"{rid}/{key}":
                continue
            for cid in self.law_duties.intersection(claims):
                if result == "hold" and (rid, key, cid) != (
                    "general-crosscheck",
                    "required",
                    "land.general.crosscheck",
                ):
                    continue
                tags = frozenset(
                    (verb, code) for claim, verb, code, _ in actions if claim == cid
                )
                guard = d["precedence_contract"]["grounds"][rid][key]
                self.rows[rid][key, cid] = guard, tags
        expect_combinations(
            {cid for rows in self.rows.values() for _, cid in rows},
            self.law_duties,
            "statutory duty inventory",
        )

    def applicable(self, rid, facts, atoms):
        # For duty applicability, not-confirmed is not confirmed-negative.
        # A confirmed independent disjunct may satisfy a legal alternative.
        return {
            (key, cid)
            for (key, cid), (guard, _) in self.rows.get(rid, {}).items()
            if within_scope(self.scopes[rid, key], facts)
            and predicate(guard, atoms, strict_unknown=True) is True
        }

    def check_applicability(self, label, rid, out, applicable):
        if out is not None:
            stated = set(out[1]) | {cid for cid, *_ in out[2]}
            unsupported = (stated & self.law_duties) - {cid for _, cid in applicable}
            require(
                not unsupported,
                f"{label}/{rid}: statutory duty without confirmed conditions {sorted(unsupported)}",
            )

    @staticmethod
    def retains(out, cid, tags, arguments):
        return (
            out is not None
            and cid in out[1]
            and tags
            <= {
                (verb, code)
                for claim, verb, code, args in out[2]
                if claim == cid and (arguments is None or arguments == args)
            }
        )

    def visit(self, label, facts, one, finals, complete=True):
        holds = [(r, one(r)[0]) for r, o in finals.items() if o and o[0] == "hold"]
        if complete and holds:
            self.profiles += 1
        self.holds.update(holds)
        roots = self.engine.roots[label].values() if complete else finals
        for rid in roots:
            rows = self.rows.get(rid, {})
            atoms = one(rid)[1] if rows else {}
            applicable = self.applicable(rid, facts, atoms)
            out = finals.get(rid)
            self.check_applicability(label, rid, out, applicable)
            if complete and rows and None in atoms.values():
                confirmed = {cid for _, cid in applicable}
                for (key, cid), (guard, _) in rows.items():
                    if cid not in confirmed and within_scope(
                        self.scopes[rid, key], facts
                    ):
                        for atom in expression_atoms(guard):
                            if atoms[atom] is None:
                                self.unknown_witnesses.setdefault(
                                    (label, rid, key, cid, atom), facts
                                )
            for key, cid in sorted(applicable) if holds else ():
                _, tags = rows[key, cid]
                arguments = (
                    {"reason": facts["other_approach_review_exception_reason"]}
                    if (rid, key, cid) in DETACHED_DUTIES
                    else None
                )
                require(
                    self.retains(out, cid, tags, arguments),
                    f"{label}: {holds} suppresses confirmed {rid}/{key}/{cid}: {facts}",
                )
                if complete:
                    for hold in holds:
                        sig = (
                            label,
                            *hold,
                            rid,
                            key,
                            cid,
                            tuple((arguments or {}).items()),
                        )
                        self.witnesses.setdefault(sig, (facts, tags, arguments))

    def kills(self):
        cases, claims, actions, detach = len(self.witnesses), 0, 0, 0
        engine = self.engine
        touched = set()
        for (group, hr, hk, rid, key, cid, _), (
            facts,
            tags,
            args,
        ) in self.witnesses.items():
            # Scope the suppression to the chosen witness: querying the hold
            # again during source action resolution could introduce a cycle.
            baseline = engine.evaluate(facts)
            require(
                baseline(hr)[0] == hk
                and engine.output(hr, hk, facts, baseline)[0] == "hold",
                f"{group}/{hr}/{hk}: no actual hold for suppression control",
            )

            def check(mutant):
                out = group_output(mutant, group, facts)
                dec = next(dec for dec, r in mutant.roots[group].items() if r == rid)
                require(
                    self.retains(out.get(dec), cid, tags, args),
                    f"{group}/{hr}/{hk}: dropped {cid}",
                )

            for action_only in (False, True) if tags else (False,):
                shadow = altered(engine, rid, engine.rules[rid])

                def suppress(r, k, f, one, *overrides, **kw):
                    out = engine.output(r, k, f, one, *overrides, **kw)
                    if r == rid and out:
                        result, selected, payload = out
                        return (
                            result,
                            selected
                            if action_only
                            else [c for c in selected if c != cid],
                            [a for a in payload if a[0] != cid],
                        )
                    return out

                shadow.output = suppress
                killed = require_rejection(
                    lambda: check(shadow), f"{group}/{hr}/{hk}/{cid}"
                )
                claims += killed if not action_only else 0
                actions += killed if action_only else 0
            if hr == rid and (rid, key, cid) in DETACHED_DUTIES:
                touched.add((rid, key, cid))
                r = engine.rules[rid]
                shadow = altered(
                    engine,
                    rid,
                    r | {"co_emit": {k: v for k, v in r["co_emit"].items() if k != hk}},
                )
                detach += require_rejection(
                    lambda: check(shadow),
                    f"{rid}/{hk}: dropped independent output binding",
                )
        expect_combinations(
            touched, DETACHED_DUTIES, "reachable detached duties during own hold"
        )
        return self.profiles, cases, claims, actions, detach

    def unknown_kills(self):
        kills = 0
        for (group, rid, key, cid, atom), facts in self.unknown_witnesses.items():
            one = self.engine.evaluate(facts)
            atoms = one(rid)[1]
            applicable = self.applicable(rid, facts, atoms)
            require(
                atoms[atom] is None and all(c != cid for _, c in applicable),
                f"{group}/{rid}/{key}/{atom}: not an unknown-duty witness",
            )
            out = self.engine.output(rid, one(rid)[0], facts, one)
            result, claims, actions = out if out is not None else ("select", [], [])
            self.check_applicability(group, rid, out, applicable)
            for mutant in (
                (result, [*claims, cid], actions),
                (
                    result,
                    claims,
                    [*actions, (cid, "mutant_action", "premature_duty", {})],
                ),
            ):
                kills += require_rejection(
                    lambda: self.check_applicability(group, rid, mutant, applicable),
                    f"{group}/{rid}/{key}/{atom}: premature {cid}",
                )
        return len(self.unknown_witnesses), kills


# Embedded target predicates, rather than outer per-output routing gates. The
# declarations specify independent raw evidence, the non-hold branch and the
# competing hold, never an outcome inferred from the table under test.
TARGET_BRANCHES = (
    (
        "recognition-date",
        "supplemental-notice",
        {"target_parcel_in_added_notice": False},
        ("later_notice_cause",),
        "original",
        "unknown",
    ),
    (
        "appraisal-unit",
        "land-and-improvements-unit",
        {"scope": "land-only-confirmed"},
        ("right_scope_confirmed", "joint_transaction_example", "joint_market_practice"),
        "land",
        "scope",
    ),
    (
        "building-area-cap",
        "same-1989-building-2013-cap",
        {"exists_on_1989_01_24": False},
        (
            "compensation_plan_publication_date",
            "compensation_plan_notification_date",
            "event_observed_on",
        ),
        "skip",
        "hold",
    ),
    (
        "building-area-cap",
        "same-1989-building-2013-cap",
        {"unpermitted_building_etc_on_1989_01_24": False},
        (
            "compensation_plan_publication_date",
            "compensation_plan_notification_date",
            "event_observed_on",
        ),
        "skip",
        "hold",
    ),
    (
        "crosscheck-case",
        "actual-price-date-adoption",
        {
            "crosscheck_method": "sales_comparison",
            "basis_chosen_by_appraiser": True,
            "transaction_date": "2023-10-01",
        },
        (
            "special_reason_for_over_age_case_verified",
            "comparable_site_criteria_met",
            "normal_or_adjustable",
            "package_allocation_if_needed",
        ),
        None,
        "report-unknown",
    ),
)


def confirmed_same_sales(facts):
    # Independent source facts for the candidate's prerequisite: adoption of
    # a qualifying actual basis makes sales comparison the primary method.
    years = {"urban": 3, "nonurban": 5}.get(facts.get("area"))
    tx, ref = facts.get("transaction_date"), facts.get("price_date")
    return (
        facts.get("crosscheck_method") == "sales_comparison"
        and facts.get("other_main_method_exception") is False
        and all(
            facts.get(f) is True
            for f in (
                "basis_chosen_by_appraiser",
                "reported_actual_transaction",
                "appraiser_assesses_adequacy_using_neighborhood_land_prices",
            )
        )
        and years is not None
        and tx is not None
        and ref is not None
        and anniversary(date.fromisoformat(ref), years)
        <= date.fromisoformat(tx)
        <= date.fromisoformat(ref)
    )


def audit_scope_expectation(name, facts, keys, finals, scopes):
    if "crosscheck-case" in finals and (
        keys.get("general-crosscheck") == "same" or confirmed_same_sales(facts)
    ):
        require(
            keys["crosscheck-case"] is None and finals["crosscheck-case"] is None,
            f"{name}: same-method comparison cannot activate the sales candidate",
        )
    for rid, out in finals.items():
        if out is not None:
            require(
                within_scope(scopes[rid, keys[rid]], facts),
                f"{name}/{rid}: pinned out-of-scope output",
            )
    for rid, _, target, _, key, _ in TARGET_BRANCHES:
        if (
            key is None
            or rid not in finals
            or not within_scope({f: [v] for f, v in target.items()}, facts)
        ):
            continue  # Non-emission from the same-method gate is checked above.
        if (
            rid == "recognition-date"
            and facts.get("later_notice_cause") == "subdivision-no-area-change"
        ):
            key = "subdivision"
        if within_scope(scopes[rid, key], facts):
            require(
                keys[rid] == key
                and finals[rid] is not None
                and finals[rid][0] != "hold",
                f"{name}/{rid}: pinned hold or omission despite confirmed outside target",
            )


def audit_pinned_expectations(d, engine, samples, held):
    scopes = scope_contracts(d)
    recognition = "pairwise/recognition-date/0:2;1:1"
    premature_record = {
        "compensation-compare-and-alternative/inappropriate-unknown",
        "pairwise/compensation-alt-method/0:0;1:2",
    }
    rid, cid = "compensation-alt-method", "land.acquire.alternative.record"
    rule = engine.rules[rid]
    # Reintroduce the former adoption-only statutory co-emission without
    # changing the permission hold. The independent audit must kill it.
    old_record = altered(
        engine,
        rid,
        rule
        | {"co_emit": {"hold-adopted": [[["is", "adopted", True], "record", [cid]]]}},
    )
    controls = 0
    for name, facts, keys, finals in samples:
        one = engine.evaluate(facts)
        audit_scope_expectation(name, facts, keys, finals, scopes)
        held.visit(name, facts, one, finals, complete=False)
        if name == recognition:
            r, key, result, claims, actions = d["output_oracle"][
                "recognition-date/unknown"
            ]
            old = finals | {r: (result, claims, [tuple(a) for a in actions])}
            controls += require_rejection(
                lambda: audit_scope_expectation(
                    name, facts, keys | {r: key}, old, scopes
                ),
                name,
            )
        elif name in premature_record:
            mutant = old_record.evaluate(facts)
            out = old_record.output(rid, mutant(rid)[0], facts, mutant)
            # Reconstruct the former pin: permission question plus statutory
            # record, with no conditional guidance.
            _, _, _, claims, _ = d["output_oracle"][f"{rid}/hold"]
            keep = {*claims, cid}
            old = finals | {
                rid: (
                    out[0],
                    [c for c in out[1] if c in keep],
                    [a for a in out[2] if a[0] in keep],
                )
            }
            require(
                old[rid][0] == "hold" and cid in old[rid][1],
                f"{name}: premature-duty control did not fire",
            )
            controls += require_rejection(
                lambda: held.visit(name, facts, one, old, complete=False), name
            )
    require(
        controls == len(premature_record) + 1,
        "historical expectation controls incomplete",
    )
    return controls


def check_target_scope(d, engine, samples):
    scopes = scope_contracts(d)
    witnesses = {}
    for _, facts, keys, finals in samples:
        for r, out in finals.items():
            if out is not None:
                witnesses.setdefault((r, keys[r]), facts)
    expect_combinations(witnesses, scopes, "target-scope output witnesses")
    outer_cases = outer_kills = 0
    # Each output predicate × every transitive unknown input other than the
    # predicate itself. Include a distinct known outside value even for a
    # one-member vocabulary (e.g. requester/goal).
    for (rid, key), axes in scopes.items():
        rule = engine.rules[rid]
        base = witnesses[rid, key]
        for field, allowed in axes.items():
            outside = [
                v
                for v in d["scope_domains"][field]
                if v is not None
                and not within_scope({field: allowed}, replace_fact(base, field, v))
            ]
            outside = outside or ["__confirmed_other__"]
            for wrong, sub in product(outside, sorted(engine.inputs(rid) - {field})):
                facts = replace_fact(replace_fact(base, field, wrong), sub, None)
                one = engine.evaluate(facts)
                chosen = one(rid)[0]
                out = engine.output(rid, chosen, facts, one)
                require(
                    out is None or within_scope(scopes[rid, chosen], facts),
                    f"{rid}/{key}/{field} × {sub}: out-of-scope output with unknown input",
                )
                require(
                    engine.output(rid, key, facts, one) is None,
                    f"{rid}/{key}/{field} × {sub}: out-of-scope row leaked",
                )
                # Misroute to this outcome and bypass the violated scope predicate(s).
                # The unknown sub-condition may itself be a second scope input.
                actual = engine.scope(rid, key)
                shadow = altered(engine, rid, rule | {"rows": [[True, key]]})
                sid = rule["output_scope"][key]
                relaxed = {
                    f: [*vs, value_at(facts, f)] if f in (field, sub) else vs
                    for f, vs in actual.items()
                }
                shadow.scopes = engine.scopes | {sid: relaxed}
                mutated = shadow.evaluate(facts)
                require(
                    mutated(rid)[0] == key
                    and shadow.output(rid, key, facts, mutated) is not None,
                    f"{rid}/{key}/{field} × {sub}: scope bypass mutant survived",
                )
                outer_cases += 1
                outer_kills += 1
    common = {g["id"]: g["common_facts"] for g in d["pairs"]}
    inner_cases = inner_kills = 0
    for rid, group, target, subs, key, hold in TARGET_BRANCHES:
        base = common[group] | target
        require(
            set(subs) <= engine.inputs(rid) - target.keys(),
            f"{rid}: invalid embedded scope axes",
        )
        want = None
        if key is not None:
            _, _, result, claims, actions = d["output_oracle"][f"{rid}/{key}"]
            want = (result, claims, [tuple(a) for a in actions])
        for sub, unknown in product(subs, (None, MISSING)):
            facts = replace_fact(base, sub, unknown)
            one = engine.evaluate(facts)
            require(
                one(rid)[0] == key and engine.output(rid, key, facts, one) == want,
                f"{rid}/{target}/{sub}: unknown subcondition displaced confirmed target decision",
            )
            # Force the real competing hold to win the ordered table, keeping
            # its original gate; even no emission is wrong if fallback is due.
            rule = engine.rules[rid]
            mutant = altered(
                engine, rid, rule | {"rows": [[True, hold], *rule["rows"]]}
            )
            mutated = mutant.evaluate(facts)
            require(
                mutant.output(rid, mutated(rid)[0], facts, mutated) != want,
                f"{rid}/{target}/{sub}: premature hold mutant survived",
            )
            inner_cases += 1
            inner_kills += 1
    return outer_cases, outer_kills, inner_cases, inner_kills


def collect_coverage(d, engine):
    snapshots = d["output_oracle"]
    used = set()
    for name, facts, expected, refs in chain(
        coverage_samples(d), final_pair_samples(d, engine)
    ):
        require(
            refs.keys() == {r for r in expected if "outputs" in engine.rules[r]},
            f"{name}: missing/extra case output oracle",
        )
        finals = {}
        for rid, oid in refs.items():
            if oid is None:
                require(
                    expected[rid] is None
                    or expected[rid] in engine.rules[rid]["outputs"],
                    f"{name}/{rid}: invalid scoped non-emission",
                )
                finals[rid] = None
                continue
            require(
                expected[rid] is not None and oid in snapshots,
                f"{name}/{rid}: unknown output oracle",
            )
            table, key, result, claims, actions = snapshots[oid]
            require(
                (table, key) == (rid, expected[rid]),
                f"{name}/{rid}: wrong output oracle identity",
            )
            check_result_strength(result, claims, d["claims"], oid)
            require(
                all(
                    a[0] in claims
                    and isinstance(a[3], dict)
                    and (a[1] != "ask" or d["claims"][a[0]]["effect"] is None)
                    for a in actions
                ),
                f"{oid}: invalid fixed output action",
            )
            used.add(oid)
            finals[rid] = (result, claims, [tuple(a) for a in actions])
        yield name, facts, expected, finals
    require(used == snapshots.keys(), "unused output oracle snapshots")


def check_output_mutants(engine, samples):
    """Mutate each output field separately; a killed mutant must mismatch a fixed case."""
    witnesses = defaultdict(list)
    for name, facts, _, finals in samples:
        one = engine.evaluate(facts)
        for rid, want in finals.items():
            key = one(rid)[0]
            if want is not None:
                require(key is not None, f"{name}/{rid}: missing observed tuple")
                witnesses[rid, key].append((name, facts, one, want))
    expected = {
        (rid, key) for rid, r in engine.rules.items() for key in r.get("outputs", {})
    }
    require(
        witnesses.keys() == expected,
        f"output cases not exhaustive: {sorted(expected - witnesses.keys())}",
    )
    killed = 0
    for rid, key in sorted(expected):
        definition = engine.rules[rid]["outputs"][key]
        result, claims, actions = definition
        mutants = (
            [("hold" if result != "hold" else "select"), claims, actions],
            [result, claims[:-1], actions],
            [
                result,
                claims,
                actions[:-1]
                if actions
                else [[claims[0], "mutant_action", "mutant_code", {}]],
            ],
        )
        for field, mutant in zip(("result", "claims", "actions"), mutants):
            require(
                any(
                    engine.output(rid, key, facts, one, mutant) != want
                    for _, facts, one, want in witnesses[rid, key]
                ),
                f"{rid}/{key}/{field}: output mutant survived",
            )
            killed += 1
    return len(expected), killed


@lru_cache(maxsize=None)
def heading_span(path, heading, instrument=None):
    lines = blob(path).splitlines()
    start, end = 0, len(lines)
    if instrument:
        start, end = heading_span(path, instrument)
    hits = [i for i in range(start, end) if lines[i] == heading]
    require(len(hits) == 1, f"missing/ambiguous inventory section: {heading}")
    head = hits[0]
    level = len(heading) - len(heading.lstrip("#"))
    end = next(
        (i for i in range(head + 1, end) if re.match(rf"^#{{1,{level}}} ", lines[i])),
        end,
    )
    return head + 1, end


def inventory_spans(path, evidence):
    label = evidence["locator_label"]
    for entry in evidence["inventory_scope"]:
        require(
            entry.keys() in ({"heading"}, {"heading", "instrument"}),
            "invalid inventory section",
        )
        heading, instrument = entry["heading"], entry.get("instrument")
        if article := re.match(r"^### (제\d+조(?:의\d+)?)\(", heading):
            kind = {
                "법": "법",
                "시행령": "영",
                "시행규칙": "규칙",
                "평가규칙": "평가규칙",
            }.get(label.split()[0])
            require(
                kind
                and instrument
                and instrument.startswith(f"## {kind} — ")
                and article[1] in re.findall(r"제\d+조(?:의\d+)?", label),
                "inventory heading outside cited law/article",
            )
        elif standard := re.match(r"^#+ \[([0-9.-]+)\]", heading):
            require(
                not instrument
                and (
                    re.search(
                        r"(?<![.0-9])" + re.escape(standard[1]) + r"(?![.0-9])", label
                    )
                    or (evidence.get("locator", {}).get("section") == standard[1])
                ),
                "inventory heading outside cited standard",
            )
        else:
            require(
                evidence["kind"] == "navigation"
                and not instrument
                and (
                    heading[3:] == evidence.get("locator", {}).get("heading")
                    or heading.split(" — ")[0][3:] in label
                ),
                "inventory heading outside cited workflow",
            )
        yield heading_span(path, heading, instrument)


def check_inventory_quote(path, e, entry, spans):
    lines = blob(path).splitlines()
    line, quote = entry["line"], entry["quote"]
    require(
        type(line) is int
        and 1 <= line <= len(lines)
        and isinstance(quote, str)
        and quote.strip(),
        "invalid source quote location",
    )
    unit = norm(lines[line - 1])
    require(
        not re.match(r"^#{1,6} ", unit), "inventory quote must be body, not heading"
    )
    if "addendum" in entry:
        marker = entry["addendum"]
        match = re.match(r"^부 칙 <(.+? 제\d+호), ", marker)
        require(
            match and match[1] in e["locator_label"] and unit.count(marker) == 1,
            "invalid addendum scope",
        )
        unit = unit.split(marker, 1)[1].split("부 칙 <", 1)[0]
        article_numbers = set(
            re.findall(
                r"제(\d+)(?:·(?=\d+조)|조)", e["locator_label"].split("부칙", 1)[-1]
            )
        )
        article_numbers |= set(
            re.findall(r"·(\d+)조", e["locator_label"].split("부칙", 1)[-1])
        )
        if article_numbers:
            # A packed archive line contains many article bodies and legal citations with parentheses.
            # Rule addendum headings follow the sequential article order (inline cross-references do not).
            heads = []
            for hit in re.finditer(r"(?:^|\s)제(\d+)조\s*\([^)]*\)\s*", unit):
                if int(hit[1]) == len(heads) + 1:
                    heads.append(hit)
            require(
                any(
                    hit[1] in article_numbers
                    and norm(quote)
                    in unit[
                        hit.end() : heads[i + 1].start()
                        if i + 1 < len(heads)
                        else len(unit)
                    ]
                    for i, hit in enumerate(heads)
                ),
                "quote outside cited addendum article body",
            )
    else:
        require(
            any(start <= line - 1 < end for start, end in spans),
            f"line {line} outside cited body span",
        )
    require(norm(quote) in unit, f"quote not at pinned blob line {line}")


def check_semantic_tags(quote, tags):
    def compact(s):
        return "".join(s.split())

    require(
        isinstance(tags, list)
        and tags
        and all(
            isinstance(tag, str)
            and len(compact(tag)) >= 2
            and compact(tag) in compact(quote)
            for tag in tags
        ),
        "quote does not contain its required source phrase(s)",
    )
    unique(tags, "duplicate semantic tag")


def inventory_controls(check, cases):
    count = 0
    for args in cases:
        try:
            check(*args)
        except Invalid:
            count += 1
        else:
            raise Invalid(f"inventory mutant survived: {str(args)[:180]}")
    return count


def check_inventory(d):
    inv = d["requirement_inventory"]
    require(set(inv) == {"by_claim", "by_evidence"}, "malformed requirement inventory")
    by_claim, by_evidence = inv["by_claim"], inv["by_evidence"]
    require(
        by_claim.keys() == d["claims"].keys(),
        "requirement inventory does not cover every claim",
    )
    require(
        by_evidence.keys() == d["evidence"].keys(),
        "requirement inventory does not cover every evidence record",
    )
    for cid, refs in by_claim.items():
        require(
            refs == d["claims"][cid]["evidence_refs"],
            f"{cid}: inventory differs from claim evidence",
        )
    quotes = requirements = mapped = 0
    obligations = set()
    structural_cases, semantic_cases = [], []
    roles = {"requirement", "exception", "effect", "navigation"}
    for eid, entries in by_evidence.items():
        require(entries, f"{eid}: no inventoried source sentence")
        e = d["evidence"][eid]
        if "quote" in e and e["kind"] != "navigation":
            require(
                any(norm(row["quote"]) == norm(e["quote"]) for row in entries),
                f"{eid}: precise evidence missing from requirement inventory",
            )
        path = d["sources"][e["source"]]
        lines = blob(path).splitlines()
        archive = e["source"] in {"AA", "DA", "BA"}
        spans = () if archive else tuple(inventory_spans(path, e))
        require(archive or spans, f"{eid}: no source span")
        for entry in entries:
            require(
                set(entry)
                == (
                    {"line", "quote", "items", "addendum"}
                    if archive
                    else {"line", "quote", "items"}
                ),
                f"{eid}: malformed source sentence",
            )
            line, quote, items = entry["line"], entry["quote"], entry["items"]
            check_inventory_quote(path, e, entry, spans)
            if not archive:
                # Both controls are byte-valid. The first uses a heading, the other a nearby body outside the citation.
                start, end = next((a, b) for a, b in spans if a <= line - 1 < b)
                structural_cases.append(
                    (path, e, entry | {"line": start, "quote": lines[start - 1]}, spans)
                )
                neighbour = next(
                    (
                        ln
                        for ln in range(end, len(lines))
                        if lines[ln].strip()
                        and not lines[ln].startswith("#")
                        and not any(a <= ln < b for a, b in spans)
                    ),
                    None,
                )
                if neighbour is not None:
                    structural_cases.append(
                        (
                            path,
                            e,
                            entry | {"line": neighbour + 1, "quote": lines[neighbour]},
                            spans,
                        )
                    )
            else:
                # Almost all archive clauses share HTML line 1; the marker, not the line alone, bounds the promulgation.
                outside = norm(lines[line - 1]).split(entry["addendum"], 1)[0]
                alt = re.findall(r"부 칙 <[^>]+>", outside)
                if alt:
                    structural_cases.append(
                        (path, e, entry | {"addendum": alt[-1]}, spans)
                    )
            require(items, f"{eid}:{line}: no requirements or scope notes")
            unique([it["text"] for it in items], f"{eid}:{line}: duplicate requirement")
            quotes += 1
            for it in items:
                require(
                    it["role"] in roles and it["text"].strip(),
                    f"{eid}:{line}: malformed requirement",
                )
                tags = it["semantic_tags"]
                check_semantic_tags(quote, tags)
                for i in range(len(tags)):
                    semantic_cases.append(
                        (quote, tags[:i] + ["없는원문요건"] + tags[i + 1 :])
                    )
                # Where possible use a different contiguous excerpt of the very same source sentence.
                q = norm(quote)
                anchor = re.search(
                    r"\s*".join(map(re.escape, "".join(tags[0].split()))), q
                )
                for residual in (
                    q[: anchor.start()].strip(),
                    q[anchor.end() :].strip(),
                ):
                    if residual and "".join(tags[0].split()) not in "".join(
                        residual.split()
                    ):
                        semantic_cases.append((residual, tags))
                        break
                target = it.keys() - {"role", "text", "semantic_tags"}
                require(
                    target in ({"conditions"}, {"out_of_scope"}, {"always_emit"}),
                    f"{eid}:{line}: unmapped requirement {it['text']}",
                )
                if target == {"conditions"}:
                    require(it["conditions"], f"{eid}:{line}: empty condition mapping")
                    for table, condition in it["conditions"]:
                        require(
                            table in d["rules"]
                            and condition in d["rules"][table]["conditions"],
                            f"{eid}:{line}: unknown condition {table}/{condition}",
                        )
                    mapped += 1
                elif target == {"always_emit"}:
                    row = it["always_emit"]
                    require(
                        {"family", "decision"}
                        <= row.keys()
                        <= {"family", "decision", "action", "phase"}
                        and row["family"] in d["scope_vocabulary"]
                        and row["decision"] in d["rules"],
                        f"{eid}:{line}: invalid unconditional obligation",
                    )
                    obligations.add(
                        (
                            row["family"],
                            row.get("phase"),
                            row["decision"],
                            row.get("action"),
                        )
                    )
                else:
                    reason = it["out_of_scope"]
                    require(
                        isinstance(reason, str)
                        and reason.strip()
                        and not re.search(r"항상|무조건|always", reason),
                        f"{eid}:{line}: missing exclusion reason or unchecked unconditional output",
                    )
                requirements += 1
    structure = inventory_controls(check_inventory_quote, structural_cases)
    semantics = inventory_controls(check_semantic_tags, semantic_cases)
    return quotes, requirements, mapped, obligations, structure, semantics


def check_inventory_mutants(d):
    """Reject dropped mappings, dangling condition references and absent claims."""
    sample = next(iter(d["requirement_inventory"]["by_claim"]))
    for defect in ("unmapped", "dangling", "missing-claim", "wrong-quote"):
        dd = d | {"requirement_inventory": deepcopy(d["requirement_inventory"])}
        inv = dd["requirement_inventory"]
        row = inv["by_evidence"]["sales-evidence.1"][1]  # separately required reporting
        item = row["items"][0]
        if defect == "unmapped":
            del item["conditions"]
        elif defect == "dangling":
            item["conditions"][0][1] = "not_a_condition"
        elif defect == "missing-claim":
            del inv["by_claim"][sample]
        else:
            row["quote"] += " invalid"
        try:
            check_inventory(dd)
        except Invalid:
            continue
        raise Invalid(f"{defect}: inventory mutation survived")
    return 4


def mutate(d, design, m):
    op, value = m["operation"], m["value"]
    if op == "replace_evidence_field":
        target = d["evidence"][m["evidence_id"]]
        *path, key = m["field"].split(".")
        for p in path:
            target = target[p]
        require(target[key] != value, "no-op evidence mutation")
        target[key] = value
        return design
    if op == "replace_design_fragment":
        changed, n = re.subn(r"(\]\(#)claims(?=\))", lambda x: x[1] + value, design)
        require(n == 1 and changed != design, "no-op design mutation")
        return changed
    g = next(g for g in d["pairs"] if g["id"] == m["group"])
    c = next(c for c in g["cases"] if c["id"] == m["case"])
    x = next(x for x in c["expect"] if x["decision_id"] == m["decision_id"])
    if op == "replace_fact":
        require(
            (g["common_facts"] | c["facts_patch"])[m["field"]] != value,
            f"{m['id']}: no-op fact mutation",
        )
        c["facts_patch"][m["field"]] = value
    elif op == "delete_decision":
        c["expect"].remove(x)
    elif op == "replace_claim_keep_evidence":
        x["selected_claim_ids"][0] = value
    elif op == "replace_evidence_keep_claim":
        x["evidence"][0] = value
    else:
        aa = [a for a in x["required_action"] if a["action"] == m["action"]]
        require(len(aa) == 1, f"{m['id']}: mutation action not unique")
        if op == "delete_required_action_keep_claim_and_evidence":
            x["required_action"].remove(aa[0])
        else:
            require(
                op in ("replace_action_field", "replace_action_effect"),
                f"{m['id']}: unknown mutation",
            )
            key = "effect" if op == "replace_action_effect" else m["field"]
            require(aa[0][key] != value, f"{m['id']}: no-op action mutation")
            aa[0][key] = value
    return design


def load_fixture():
    raw = FIXTURE.read_bytes()
    require(
        hashlib.sha256(raw).hexdigest() == FIXTURE_SHA256,
        "approved fixture bytes changed",
    )
    return json.loads(raw, object_pairs_hook=unique_keys)


def main(*, check_page=True):
    d = load_fixture()
    require(d["schema_version"] == 9, "unexpected pilot schema")
    require(d["skills_commit"] == PIN, "unexpected source pin")
    p = PILOT.read_text(encoding="utf-8") if check_page else ""
    s = p
    engine = Decisions(d)
    class_stats, strength_kills = check_claim_strengths(d)
    fixed_cases, deletion_kills = check_fixed_combinations(d)
    counts, selected, samples = check_cases(d, engine)
    collected = list(collect_coverage(d, engine))
    coverage = [row for row in collected if not row[0].startswith("pairwise/")]
    pairwise = [row for row in collected if row[0].startswith("pairwise/")]
    all_samples = samples + coverage
    pair_cases, pair_assertions, condition_pairs, pair_kills, pair_deletions = (
        check_final_pairs(d, engine, pairwise)
    )
    dep_groups, dep_cases, dep_kills, dep_holds = check_dependencies(
        d, engine, all_samples + pairwise
    )
    mandatory_gates, mandatory_cases, mandatory_kills = check_mandatory_requirements(
        d, engine
    )
    held = HoldObligations(d, engine)
    pinned = all_samples + pairwise
    audit_controls = audit_pinned_expectations(d, engine, pinned, held)
    profiles, overlaps, bundles, precedence_cases, precedence_kills = check_precedence(
        d, engine, held
    )
    # Some scopes carry no law/policy overlap; still replay every pinned input
    # through its complete owning group, not only the assertions it observed.
    coverage_owner = {
        suite: row["base_group"] for suite, row in d["coverage_cases"].items()
    }
    for name, facts, _, _ in pinned:
        suite, *parts = name.split("/")
        if suite in ("pairwise", "generated-age"):
            group = d["pairwise_contracts"][parts[0]]["base_group"]
        else:
            group = coverage_owner.get(suite, suite)
        one = engine.evaluate(facts)
        actual = engine.emitted(group, facts, one)
        held.visit(
            group,
            facts,
            one,
            {
                rid: actual[dec]
                for dec, rid in engine.roots[group].items()
                if dec in actual
            },
        )
    expected_holds = {
        (rid, key)
        for rid, rule in engine.rules.items()
        for key, out in rule.get("outputs", {}).items()
        if out[0] == "hold"
    }
    expect_combinations(held.holds, expected_holds, "held outcome inventory")
    hold_profiles, hold_cases, hold_claim_kills, hold_action_kills, detach_kills = (
        held.kills()
    )
    unknown_cases, unknown_kills = held.unknown_kills()
    outer_scope_cases, outer_scope_kills, inner_scope_cases, inner_scope_kills = (
        check_target_scope(d, engine, pinned)
    )
    proofs, order_count, stage_count = check_matrix(engine, pinned)
    focus_pairs = check_review6_pairs(engine, all_samples)
    output_entries, output_kills = check_output_mutants(engine, all_samples + pairwise)
    inv_quotes, inv_items, inv_mapped, obligations, structural_kills, semantic_kills = (
        check_inventory(d)
    )
    inv_kills = check_inventory_mutants(d)
    (
        group_cases,
        group_kills,
        group_replays,
        group_rule_changes,
        fact_cases,
        fact_kills,
    ) = check_decisive_groups(d, engine, all_samples)
    scoped_outputs, scope_cases, widen_kills, narrow_kills = check_scope_cases(
        d, engine, all_samples + pairwise
    )
    duties, duty_cases, member_kills, action_kills, route_kills = check_always_emit(
        d, engine, all_samples, obligations
    )
    (
        date_cases,
        date_kills,
        observation_cases,
        future_kills,
        age_cases,
        age_kills,
        age_deletions,
    ) = check_generated_dates(d, engine, all_samples)
    selected |= {c for _, _, _, fs in coverage for y in fs.values() if y for c in y[1]}
    require(selected == d["claims"].keys(), "unused claim")
    if check_page:
        check_documents(d, p, s)
    precise = check_evidence(d)
    try:
        json.loads('{"key": 1, "key": 2}', object_pairs_hook=unique_keys)
    except Invalid:
        pass
    else:
        raise Invalid("duplicate JSON mutation passed")
    mutations = [
        m
        for m in d["negative_mutations"]
        if check_page or m["operation"] != "replace_design_fragment"
    ]
    unique([m["id"] for m in mutations], "duplicate mutation ID")
    for m in mutations:
        require(m["must_fail"] is True, f"{m['id']}: expected rejection required")
        dd = deepcopy(d)
        ss = mutate(
            dd, s, m
        )  # Invalid mutation specification is an error, not a rejection.
        try:
            if m["operation"] == "replace_evidence_field":
                check_evidence(dd)
            elif m["operation"] == "replace_design_fragment":
                check_documents(dd, p, ss)
            else:
                check_cases(dd, engine)
        except Invalid:
            continue
        raise Invalid(f"{m['id']}: mutation survived")
    killed, final_kills = check_mutants(d, engine, all_samples)
    print(
        "PASS:",
        ", ".join(
            f"{k}={counts[k]}"
            for k in ("groups", "cases", "decisions", "claims", "evidence")
        ),
    )
    print(
        f"PASS: duplicate JSON keys, table↔claims, evidence union, action consistency; {precise} precise pinned locators"
    )
    print(
        f"PASS: {len(mutations)}/{len(mutations)} declared mutations rejected + duplicate-key control"
    )
    print(
        f"PASS: {len(engine.rules)} rules; {len(proofs)}/{sum(len(r['conditions']) for r in engine.rules.values())} unique-cause pairs; "
        f"{focus_pairs} exact round-6 missing-condition pairs"
    )
    print(
        f"PASS: {order_count} required date ordering classes, of which {stage_count} replayed at all 3 stages"
    )
    emitted = sum(y is not None for *_, finals in coverage for y in finals.values())
    pair_emitted = sum(
        y is not None for *_, finals in pairwise for y in finals.values()
    )
    print(
        f"PASS: {len(coverage) - age_cases} fixed + {age_cases} generated regional coverage cases; {sum(len(x[2]) for x in coverage)} expected checks; {emitted} emitted decisions"
    )
    print(
        f"PASS: {counts['cases'] + len(coverage) + pair_cases} total cases; "
        f"{counts['decisions'] + emitted + pair_emitted} total emitted decisions"
    )
    print(
        f"PASS: {len(killed)}/{len(killed)} behavioral mutants killed; {len(final_kills)} own/designated consumer kills"
    )
    print(
        f"PASS: {output_entries} output entries; {output_kills}/{3 * output_entries} output mutants killed against fixed case oracles"
    )
    print(
        f"PASS: {len(d['claims'])} claims, {inv_quotes} pinned quote rows, {inv_items}/{inv_items} inventoried items resolved "
        f"({inv_mapped} condition-mapped, {inv_items - inv_mapped} obligation-bound or documented out of scope); "
        f"{inv_kills}/{inv_kills} inventory controls rejected"
    )
    print(
        f"PASS: decisive logic {group_cases} partial group cases, {group_kills}/{group_cases} early-hold kills; {group_replays} decision-row replays, {group_rule_changes} observable rule-key controls; {fact_cases} downstream partial-fact cases ({fact_kills}/{fact_cases} kills)"
    )
    print(
        f"PASS: scope {scoped_outputs} outputs, {scope_cases} cases; {widen_kills}/{widen_kills} widening and {narrow_kills}/{narrow_kills} narrowing kills"
    )
    print(
        f"PASS: quote span {structural_kills}/{structural_kills}; semantic phrases {semantic_kills}/{semantic_kills} controls rejected"
    )
    print(
        f"PASS: dates {date_cases} generated event boundaries ({date_kills}/{date_cases} kills), {observation_cases} observation-date cases ({future_kills}/{future_kills} future-event kills), {age_cases} generated regional date cases ({age_kills}/{age_kills} applicable boundary mutants killed)"
    )
    print(
        f"PASS: always emitted {duties} obligations, {duty_cases} cases; {member_kills}/{member_kills} member, {action_kills}/{action_kills} action and {route_kills}/{route_kills} route omissions killed"
    )
    print(
        f"PASS: claim strengths {dict(class_stats)}; {strength_kills}/{strength_kills} typing mutants rejected"
    )
    print(
        f"PASS: exact coverage sets {fixed_cases} fixed IDs, {deletion_kills}/{deletion_kills} fixed and {age_deletions}/{age_cases} regional and {pair_deletions}/{len(d['pairwise_contracts'])} pair-suite deletion controls; scope/date combinations checked separately"
    )
    print(
        f"PASS: final pairwise {pair_cases} concrete fact cases, {pair_assertions} pinned final assertions; {condition_pairs} condition pairs; {pair_kills}/{pair_kills} real-row intercept mutants killed"
    )
    print(
        f"PASS: dependencies {dep_groups} groups, {dep_cases} full-group cases ({dep_holds} downstream holds); {dep_kills}/{dep_kills} standalone-binding mutants killed"
    )
    print(
        f"PASS: mandatory requirements {mandatory_gates} gates, {mandatory_cases} full-group cases; {mandatory_kills}/{mandatory_cases} false↔unknown mutants killed"
    )
    print(
        f"PASS: law precedence {profiles} applicable profiles, {precedence_cases} full-group witnesses ({overlaps} policy × law pairs, {bundles} multi-ground bundles); {precedence_kills}/{precedence_cases} masking mutants killed"
    )
    print(
        f"PASS: independent obligations across {len(expected_holds)} hold outcomes; {hold_profiles} full-group hold replays, "
        f"{hold_cases} generated duty cases; {hold_claim_kills} claim, {hold_action_kills} action-only and {detach_kills} binding kills"
    )
    print(
        f"PASS: unconfirmed statutory duties: {unknown_cases} null-condition witnesses; "
        f"{unknown_kills}/{2 * unknown_cases} premature claim/action controls rejected"
    )
    print(
        f"PASS: target-scope × unknown: {outer_scope_cases} output-gate cases/{outer_scope_kills} scope-bypass kills, "
        f"{inner_scope_cases} embedded-target cases/{inner_scope_kills} early-hold kills"
    )
    print(
        f"PASS: audited {len(pinned)} pinned cases and {sum(len(row[3]) for row in pinned)} final assertions for both classes; "
        f"{audit_controls}/{audit_controls} superseded expectation restorations rejected"
    )
    print(
        "PASS: round-5 findings 1-4 rejected by their exact final-decision counterexamples"
    )
    if "--verbose" in sys.argv:
        for (rid, atom), pair in proofs.items():
            print(f"  {rid}/{atom}: {pair[0]} <-> {pair[1]}")
        for (rid, mode, target, value), witness in killed.items():
            print(f"  {rid}/{mode}/{target}/{value}: {witness}")
    for f in (FIXTURE,):
        print(hashlib.sha256(f.read_bytes()).hexdigest(), f.name)


if __name__ == "__main__":
    # Redirected Windows streams use the ANSI code page even with -I -B.
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    try:
        main(check_page="--rules-only" not in sys.argv)
    except Invalid as error:
        sys.exit(f"FAIL: {error}")
