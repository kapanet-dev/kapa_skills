#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Optional consistency checks on an explicitly authored subset, not on prose."""

import argparse
from collections import defaultdict
from datetime import date
from graphlib import CycleError, TopologicalSorter
from itertools import combinations, product
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from relations import Registry, identity

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = Path(__file__).with_name("smt_subset.json")
RELATIONS = {"overrides", "applies_by_analogy", "same_rule", "delegates_to"}
EFFECTS = ("requires", "forbids", "permits")
EXPECTATIONS = {
    "expect": ("requires", True),
    "expect_forbidden": ("forbids", True),
    "expect_permitted": ("permits", True),
    "expect_not_required": ("requires", False),
    "expect_not_forbidden": ("forbids", False),
    "expect_not_permitted": ("permits", False),
}


def unique(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError(f"duplicate key: {k}")
        result[k] = v
    return result


def fields(obj, required, optional=()):
    if not isinstance(obj, dict) or not set(required) <= obj.keys() <= set(
        required
    ) | set(optional):
        raise ValueError(f"expected {required}, optional {optional}; got {obj!r}")


def names(values):
    if (
        not isinstance(values, list)
        or not all(isinstance(v, str) and v for v in values)
        or len(set(values)) != len(values)
    ):
        raise ValueError(f"expected distinct names: {values!r}")
    return values


def confirmed_edges(registry):
    # Consume authoritative sidecars, not a possibly stale generated JSON snapshot.
    edges = {}
    for edge in registry.sidecars():
        key = identity(edge)
        if edge["status"] != "confirmed" or key[0] not in RELATIONS:
            continue
        if key in edges:
            registry.errors.append(f"duplicate confirmed edge: {key}")
        if key[0] == "overrides" and "decision" not in edge:
            registry.errors.append(
                f"confirmed overrides requires a decision for projection: {key}"
            )
        registry.lint(edge)
        edges[key] = edge
    if registry.errors:
        raise ValueError("relationship registry: " + "; ".join(registry.errors))
    return tuple(edges.values())


def check_evidence(registry, ev, skill_path, label):
    fields(ev, ("path", "clause_id", "quote"))
    if not all(isinstance(v, str) and v.strip() for v in ev.values()):
        raise ValueError(f"{label}: expected nonempty evidence strings")
    try:
        return registry.skill_evidence(ev, skill_path)
    except (ValueError, OSError) as exc:
        raise ValueError(f"{label}: {exc}") from exc


def options(value):
    return value if isinstance(value, list) else [value]


def check_link(ref, evidence, clauses, skill, edges, label):
    fields(ref, ("type", "clause_id"))
    kind, anchor = ref["type"], ref["clause_id"]
    if kind not in ("same_rule", "applies_by_analogy", "delegates_to"):
        raise ValueError(f"{label}: unsupported relation reference {kind}")
    matches = []
    for e in edges:
        if e["type"] != kind or e["evidence"]["clause_id"] != anchor:
            continue
        if kind == "same_rule":
            endpoint = (
                e["evidence"]
                if skill == e["from"]
                else e.get("target_evidence")
                if skill == e["to"]
                else None
            )
            if (
                endpoint
                and all(evidence[k] == endpoint[k] for k in ("path", "clause_id"))
                and evidence["quote"] in endpoint["quote"]
            ):
                matches.append(e)
        elif kind == "applies_by_analogy" and e["from"] in clauses:
            matches.append(e)
        elif kind == "delegates_to" and any(
            c == e["to"] or c.startswith(e["to"] + "-") for c in clauses
        ):
            matches.append(e)
    if len(matches) != 1:
        raise ValueError(
            f"{label}: expected unique confirmed {kind} for {anchor} and {skill}"
        )


def compile_priorities(rules, owners, edges):
    """Project a registered edge only where both endpoints model its decision."""

    def effects(rule, action):
        return {side for side in EFFECTS if action in rule.get(side, [])}

    pairs = set()
    for e in edges:
        if e["type"] != "overrides":
            continue
        src, dst, decision = (e[k] for k in ("from", "to", "decision"))
        highs, lows = (owners.get((clause, decision), ()) for clause in (src, dst))
        if not highs or not lows:
            continue
        for low in lows:
            lower_rule = rules[low]
            lg = lower_rule["applies_when"]
            overlap = [
                high
                for high in highs
                if high != low
                and all(
                    not set(options(v)).isdisjoint(options(lg[k]))
                    for k, v in rules[high]["applies_when"].items()
                    if k in lg
                )
            ]
            for action in sorted(
                {a for side in EFFECTS for a in lower_rule.get(side, [])}
            ):
                covering = [
                    high
                    for high in overlap
                    if (effect := effects(rules[high], action))
                    and effect != effects(lower_rule, action)
                ]
                if not covering:
                    raise ValueError(
                        f"unreflected confirmed overrides {src} -> {dst} ({decision}): "
                        f"{low}/{action} has no overlapping replacement effect"
                    )
                pairs.update((high, low) for high in covering)
    for high, low in sorted(pairs):
        rules[high].setdefault("overrides", []).append(low)


def day(value):
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d\d-\d\d", value):
        raise ValueError(f"expected ISO calendar date: {value!r}")
    return date.fromisoformat(value).toordinal()


def check_guard(guard, domains, label, concrete=False):
    if not isinstance(guard, dict):
        raise ValueError(f"{label}: expected facts object")
    for key, value in guard.items():
        options = names(value if isinstance(value, list) and not concrete else [value])
        if not options or key not in domains or set(options) - set(domains[key]):
            raise ValueError(f"{label}: invalid {key}={value}")


def validate(data):
    fields(
        data,
        ("schema", "domains", "actions", "skills", "timelines"),
        ("cases", "exclusive", "baseline"),
    )
    if (
        data["schema"] != 2
        or not isinstance(data["timelines"], dict)
        or not all(isinstance(data[k], dict) and data[k] for k in ("domains", "skills"))
    ):
        raise ValueError("expected v2 model with domains, skills and timelines")
    domains = data["domains"]
    if not all(names(v) for v in domains.values()):
        raise ValueError("empty domain")
    registry = Registry(ROOT)
    edges = confirmed_edges(registry)
    actions = set(names(data["actions"])) | {
        "read:" + s.removeprefix("skill/") for s in registry.skills
    }
    rules = {}
    owners = defaultdict(list)
    priority_clauses = {
        e[k] for e in edges if e["type"] == "overrides" for k in ("from", "to")
    }
    for skill, group in data["skills"].items():
        node = "skill/" + skill
        if node not in registry.skills or not isinstance(group, list) or not group:
            raise ValueError(f"unknown or empty skill: {skill}")
        for r in group:
            fields(
                r,
                ("id", "evidence", "applies_when"),
                (
                    *EFFECTS,
                    "support",
                    "relation",
                    "decision",
                    "overrides",
                    "when_required",
                ),
            )
            rid = r["id"]
            if not isinstance(rid, str) or not rid or rid in rules:
                raise ValueError(f"invalid or duplicate rule id: {rid}")
            if "overrides" in r:
                raise ValueError(
                    f"{rid}: overrides must come from confirmed registry edges, not SMT input"
                )
            path = registry.skills[node]
            primary = check_evidence(registry, r["evidence"], path, rid)
            extra = r.get("support", [])
            if not isinstance(extra, list):
                raise ValueError(f"{rid}: expected support evidence list")
            clauses = {
                primary,
                *(check_evidence(registry, ev, path, rid) for ev in extra),
            }
            if "relation" in r:
                check_link(r["relation"], r["evidence"], clauses, node, edges, rid)
            check_guard(r["applies_when"], domains, rid)
            used = {a for side in EFFECTS for a in names(r.get(side, []))}
            if not used or used - actions:
                raise ValueError(f"{rid}: missing or unknown action {used - actions}")
            decision = r.get("decision")
            if ("decision" in r or clauses & priority_clauses) and (
                not isinstance(decision, str) or not decision.strip()
            ):
                raise ValueError(f"{rid}: expected a named decision for override scope")
            for clause in clauses:
                owners[clause, decision].append(rid)
            rules[rid] = dict(r, skill=skill)
    # Prerequisites must be independent outputs, not chained or self-dependent.
    required = {a for r in rules.values() for a in r.get("requires", [])}
    gated = {
        a
        for r in rules.values()
        if "when_required" in r
        for side in EFFECTS
        for a in r.get(side, [])
    }
    for rid, r in rules.items():
        if "when_required" in r:
            action = r["when_required"]
            if not isinstance(action, str) or action not in required or action in gated:
                raise ValueError(
                    f"{rid}: when_required must name an independent required action"
                )
    compile_priorities(rules, owners, edges)
    groups = data.get("exclusive", {})
    if not isinstance(groups, dict):
        raise ValueError("exclusive must be a mapping")
    for label, group in groups.items():
        fields(group, ("when", "actions"))
        check_guard(group["when"], domains, label)
        choices = names(group["actions"])
        if len(choices) < 2 or set(choices) - actions:
            raise ValueError(f"{label}: expected at least two known alternatives")
    if "cases" in data or "baseline" in data:
        if not isinstance(data.get("cases"), dict) or not data["cases"]:
            raise ValueError("expected named cases")
        base = data.get("baseline")
        check_guard(base, domains, "baseline", concrete=True)
        if base.keys() != domains.keys():
            raise ValueError("baseline must specify every fact")
        for label, case in data["cases"].items():
            fields(case, ("facts",), (*EXPECTATIONS, "review_gap"))
            check_guard(case["facts"], domains, label, concrete=True)
            expected = {key: set(names(case.get(key, []))) for key in EXPECTATIONS}
            used = set().union(*expected.values())
            if not used or used - actions:
                raise ValueError(f"{label}: expected known actions")
            for positive, negative in zip(
                list(EXPECTATIONS)[:3], list(EXPECTATIONS)[3:]
            ):
                if expected[positive] & expected[negative]:
                    raise ValueError(
                        f"{label}: inconsistent expectations for {positive}"
                    )
            if "review_gap" in case and not isinstance(case["review_gap"], str):
                raise ValueError(f"{label}: expected a review note")
    for stream, t in data["timelines"].items():
        fields(t, ("window", "intervals"))
        if not re.fullmatch(r"[a-z0-9-]+/[a-z0-9-]+", stream):
            raise ValueError(f"invalid series: {stream}")
        start, end = map(day, t["window"])
        if end <= start or not isinstance(t["intervals"], list):
            raise ValueError(f"{stream}: invalid coverage window or rows")
        seen = set()
        for row in t["intervals"]:
            fields(row, ("lsiSeq", "efYd", "valid_from", "valid_to"))
            key = row["lsiSeq"], row["efYd"]
            day(row["efYd"])
            if (
                not re.fullmatch(r"[0-9]+", row["lsiSeq"])
                or key in seen
                or day(row["valid_from"]) >= day(row["valid_to"])
            ):
                raise ValueError(
                    f"{stream}: invalid interval or duplicate identity: {key}"
                )
            seen.add(key)
    return rules


def witness(z, constraints, variables):
    solver = z.Solver()
    solver.add(*constraints)
    answer = solver.check()
    if answer == z.unsat:
        return None
    if answer != z.sat:
        raise ValueError(f"solver inconclusive: {solver.reason_unknown()}")
    model = solver.model()
    return {
        name: model.eval(var, model_completion=True).as_long()
        for name, var in variables.items()
    }


def action_conflicts(z, rules, domains, groups=None, facts=None, observed=None):
    # A static, strict ranking of rule IDs, not a graph of citations/calls.
    # A higher rule defeats a lower one only when active on the same action.
    sorter = TopologicalSorter({i: r.get("overrides", []) for i, r in rules.items()})
    try:
        order = list(sorter.static_order())
    except CycleError as e:
        return [
            "precedence-cycle: "
            + " -> ".join(reversed(e.args[1]))
            + " (static ranking)"
        ]
    vars_ = {k: z.Int(k) for k in domains}
    bounds = [z.And(vars_[k] >= 0, vars_[k] < len(v)) for k, v in domains.items()]

    def guard(when):
        return z.And(
            *[
                z.Or(
                    *[
                        vars_[k] == domains[k].index(v)
                        for v in (values if isinstance(values, list) else [values])
                    ]
                )
                for k, values in when.items()
            ]
        )

    if facts is not None:
        bounds.append(guard(facts))
    guards = {i: guard(r["applies_when"]) for i, r in rules.items()}
    guard_keys = {i: set(r["applies_when"]) for i, r in rules.items()}
    by_action = defaultdict(lambda: {side: [] for side in EFFECTS})
    for i in order:
        for side in EFFECTS:
            for action in rules[i].get(side, []):
                by_action[action][side].append(i)

    def surviving(by_effect):
        participants = set().union(*by_effect.values())
        # Only compose priority along edges involving this same actor/object/action.
        below = {}
        for i in order:
            if i in participants:
                direct = participants.intersection(rules[i].get("overrides", []))
                below[i] = direct.union(*(below[j] for j in direct))
        active = {
            i: z.And(guards[i], *(z.Not(guards[j]) for j in below if i in below[j]))
            for i in below
        }
        return below, active

    for action in {r["when_required"] for r in rules.values() if "when_required" in r}:
        by_effect = by_action[action]
        _, active = surviving(by_effect)
        chosen = z.Or(*(active[i] for i in by_effect["requires"]))
        keys = set().union(*(guard_keys[i] for i in active))
        for i, r in rules.items():
            if r.get("when_required") == action:
                guards[i] = z.And(guards[i], chosen)
                guard_keys[i].update(keys)

    errors = []
    selected = {}
    for action, by_effect in sorted(by_action.items()):
        below, active = surviving(by_effect)
        for side in ("requires", "permits"):
            for a, b in product(by_effect[side], by_effect["forbids"]):
                relevant = sorted(
                    {
                        k
                        for i in [
                            a,
                            b,
                            *(j for j in below if a in below[j] or b in below[j]),
                        ]
                        for k in guard_keys[i]
                    }
                )
                model = witness(
                    z, [*bounds, active[a], active[b]], {k: vars_[k] for k in relevant}
                )
                if model is not None:
                    situation = (
                        ", ".join(f"{k}={domains[k][v]}" for k, v in model.items())
                        or "any situation"
                    )
                    kind = (
                        "obligation-conflict"
                        if side == "requires"
                        else "permission-conflict"
                    )
                    errors.append(
                        f"{kind}: {action}: {rules[a]['skill']}/{a} {side}; "
                        f"{rules[b]['skill']}/{b} forbids; {situation}"
                    )
        selected[action] = z.Or(*(active[i] for i in by_effect["requires"]))
        if observed is not None:
            for side, ids in by_effect.items():
                if (
                    ids
                    and witness(z, [*bounds, z.Or(*(active[i] for i in ids))], {})
                    is not None
                ):
                    observed[side].add(action)
    for label, group in (groups or {}).items():
        scope = [*bounds, guard(group["when"])]
        choices = group["actions"]
        flags = [selected.get(action, z.BoolVal(False)) for action in choices]
        keys = sorted(
            set(group["when"]).union(
                *(
                    guard_keys[i]
                    for action in choices
                    for ids in by_action.get(action, {}).values()
                    for i in ids
                )
            )
        )
        variables = {k: vars_[k] for k in keys}

        def describe(model):
            return (
                ", ".join(f"{k}={domains[k][v]}" for k, v in model.items())
                or "any situation"
            )

        for kind, query in [
            ("route-gap", z.Not(z.Or(*flags))),
            ("route-ambiguous", z.AtLeast(*flags, 2)),
        ]:
            model = witness(z, [*scope, query], variables)
            if model is not None:
                active = [
                    a
                    for a, flag in zip(choices, flags)
                    if witness(
                        z,
                        [
                            *scope,
                            guard({k: domains[k][v] for k, v in model.items()}),
                            flag,
                        ],
                        {},
                    )
                    is not None
                ]
                errors.append(f"{kind}: {label} selected={active}; {describe(model)}")
        if (
            facts is None
        ):  # No single fixture is expected to take every permitted route.
            for action, flag in zip(choices, flags):
                if witness(z, [*scope, flag], {}) is None:
                    example = witness(z, scope, variables)
                    errors.append(
                        f"dead-route: {label}/{action}; no enabling assignment; "
                        f"scope example: {describe(example) if example is not None else 'empty scope'}"
                    )
    return errors


def timeline_conflicts(z, series):
    errors = []
    for stream, t in series.items():
        d = z.Int("as_of_day")
        lo, hi = map(day, t["window"])
        inside = z.And(lo <= d, d < hi)
        rows = t["intervals"]
        active = [
            z.And(day(r["valid_from"]) <= d, d < day(r["valid_to"])) for r in rows
        ]

        def report(kind, query, details):
            result = witness(z, [inside, query], {"date": d})
            if result is not None:
                errors.append(
                    f"{kind}: {stream} on {date.fromordinal(result['date'])}: {details}"
                )

        for i, j in combinations(range(len(rows)), 2):
            keys = [f"{r['lsiSeq']}@{r['efYd']}" for r in (rows[i], rows[j])]
            report("version-overlap", z.And(active[i], active[j]), " and ".join(keys))
        report("version-gap", z.Not(z.Or(*active)), "no declared version")
    return errors


def check(z, data, rules):
    groups = data.get("exclusive", {})
    issues = action_conflicts(z, rules, data["domains"], groups) + timeline_conflicts(
        z, data["timelines"]
    )
    for label, case in data.get("cases", {}).items():
        facts = {**data["baseline"], **case["facts"]}
        observed = {side: set() for side in EFFECTS}
        findings = action_conflicts(z, rules, data["domains"], groups, facts, observed)
        fired = [
            i
            for i, r in rules.items()
            if ("when_required" not in r or r["when_required"] in observed["requires"])
            and all(facts[k] in options(v) for k, v in r["applies_when"].items())
        ]
        scenario = ", ".join(f"{k}={v}" for k, v in case["facts"].items()) or "baseline"
        for key, (side, present) in EXPECTATIONS.items():
            expected = set(case.get(key, []))
            delta = sorted(
                expected - observed[side] if present else expected & observed[side]
            )
            if delta:
                kind = (
                    "missing-requirement" if key == "expect" else key.replace("_", "-")
                )
                findings.append(
                    f"{kind}: {delta}; {scenario} (other facts at baseline)"
                )
        effects = "; ".join(
            f"{side}={','.join(sorted(found))}"
            for side, found in observed.items()
            if found
        )
        print(
            f"case {label}: {'CONFLICT' if findings else 'PASS'}; guards={','.join(fired) or 'none'}; "
            f"{effects or 'no effects'}"
        )
        if "review_gap" in case:
            print(
                f"  source-review (not a solver conflict): {case['review_gap']}; "
                f"{scenario} (other facts at baseline)"
            )
        issues.extend(f"{label}: {issue}" for issue in findings)
    return issues


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path, nargs="?", default=DEFAULT)
    parser.add_argument(
        "--lint",
        action="store_true",
        help="check input and registry links only (no solver)",
    )
    args = parser.parse_args(argv)
    try:
        data = json.loads(
            args.model.read_text(encoding="utf-8"), object_pairs_hook=unique
        )
        rules = validate(data)
        if args.lint:
            priorities = sum(len(r.get("overrides", [])) for r in rules.values())
            references = sum("relation" in r for r in rules.values())
            print(
                f"SMT input lint: {priorities} projected priority pairs, {references} relation references; solver not run"
            )
            return 0
        try:
            import z3
        except ImportError:
            print(
                "Optional dependency missing: install z3-solver in a separate virtual environment.",
                file=sys.stderr,
            )
            return 2
        issues = check(z3, data, rules)
    except (ValueError, TypeError, KeyError, OSError) as e:
        print(f"invalid model: {e}", file=sys.stderr)
        return 2
    for issue in issues:
        print(issue)
    print(
        f"modeled skills: {len(data['skills'])}  rules: {len(rules)}  cases: {len(data.get('cases', {}))}"
        f"  timelines: {len(data['timelines'])}  findings: {len(issues)}"
    )
    return int(bool(issues))


if __name__ == "__main__":
    sys.exit(main())
