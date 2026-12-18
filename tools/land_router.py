# SPDX-License-Identifier: AGPL-3.0-only
"""Table-driven land pilot decisions for already collected, structured facts."""

from datetime import date
from functools import lru_cache
import hashlib
import json
from pathlib import Path


class Invalid(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise Invalid(message)


FIXTURE = (
    Path(__file__).resolve().parents[1]
    / "comparisons/fixtures/pilot-land-fixtures.json"
)
FIXTURE_SHA256 = "903f8cd189f934ac526ec7ffb359b819ef1284925a3cd6157e2b0a70a5456ef0"

ABSENT = "not_occurred"
MISSING = object()
DATE_STATES = ("before", "pass", "absent", "unknown")
ORDER_STATES = ("before", "on", "after", "absent", "unknown")
OPS = {"and", "or"}
NOT = {True: False, False: True, None: None}
COMPENSATION_GATE_FIELDS = {
    "entry_gates.project_law_verified",
    "entry_gates.special_rule_reviewed",
    "entry_gates.applicable_versions_reviewed_except_named_transition_under_test",
}


def combine(op, values):
    values = tuple(values)
    decisive = op == "or"
    if decisive in values:
        return decisive
    return None if None in values else not decisive


def anniversary(day, years):
    try:
        return day.replace(year=day.year - years)
    except ValueError:
        return day.replace(year=day.year - years, day=28)


def scope_matches(scope, facts, *, entry_verified=None):
    def scoped_value(field):
        # Route uses its own verified gate state. Direct fixture replay reads the
        # pinned entry_gates slots from its supplied facts instead.
        if entry_verified is not None and field in COMPENSATION_GATE_FIELDS:
            return entry_verified
        return value_at(facts, field)

    return all(
        any(type(v) is type(allowed) and v == allowed for allowed in values)
        for field, values in scope.items()
        for v in (scoped_value(field),)
    )


DATE_PROFILES = {"and", "either", "first"}
DATE_OUTCOMES = {"before_effective_date", "trigger_met", "trigger_not_met", "unknown"}


def date_state(value, cutoff, ordering=False):
    if value is None or value is MISSING:
        return "unknown"
    if value == ABSENT:
        return "absent"
    day, cutoff = date.fromisoformat(value), date.fromisoformat(cutoff)
    return (
        "before"
        if day < cutoff
        else (("on" if day == cutoff else "after") if ordering else "pass")
    )


def value_at(facts, field):
    for key in field.split("."):
        if not isinstance(facts, dict) or key not in facts:
            return MISSING
        facts = facts[key]
    return facts


def predicate(expr, atoms):
    if expr is True:
        return True
    op, *args = expr
    if op == "is":
        actual, expected = atoms[args[0]], args[1]
        return None if actual is None and expected is not None else actual == expected
    if op in ("not", "not-confirmed"):
        child = predicate(args[0], atoms)
        return NOT[child] if op == "not" else child is not True
    if op not in OPS:
        raise Invalid(f"unknown condition operator: {op}")
    return combine(op, (predicate(arg, atoms) for arg in args))


def action_rule_refs(value, path=()):
    if isinstance(value, dict):
        if value.keys() in ({"rule"}, {"rule", "from_action"}):
            yield path, value
        else:
            for k, item in value.items():
                yield from action_rule_refs(item, path + (k,))
    if isinstance(value, list):
        for i, item in enumerate(value):
            yield from action_rule_refs(item, path + (i,))


def rule_links(rule):
    for name, spec in rule["conditions"].items():
        if spec["op"] == "rule":
            yield ("condition", name), spec["source"], spec
    for key, definition in rule.get("outputs", {}).items():
        for path, spec in action_rule_refs(definition):
            yield ("output", key, *path), spec["rule"], spec


class Decisions:
    """Offline evaluator; tables and facts are data, not executable expressions."""

    def __init__(self, d):
        self.claims = d["claims"]
        self.rules = d["rules"]
        self.profiles = d["date_profiles"]
        self.scopes = d["output_scopes"]
        self.age_contract = d["transaction_age_contract"]
        self.roots = {group: {} for group in d["groups"]}
        require(
            self.profiles.keys() == DATE_PROFILES
            and all(
                len(table) == 4
                and all(len(row) == 4 and set(row) <= DATE_OUTCOMES for row in table)
                for table in self.profiles.values()
            ),
            "invalid date profiles",
        )
        used_scopes = set()
        for rid, rule in self.rules.items():
            if "outputs" in rule:
                require(
                    rule["output_scope"].keys() == rule["outputs"].keys()
                    and set(rule["output_scope"].values()) <= self.scopes.keys(),
                    f"{rid}: each output needs a scope",
                )
                require(rule.get("emit"), f"{rid}: outputs have no owning groups")
                used_scopes.update(rule["output_scope"].values())
            for group, decision in rule.get("emit", {}).items():
                require(
                    decision not in self.roots[group],
                    f"{group}: duplicate rule for {decision}",
                )
                require("outputs" in rule, f"{rid}: missing output definitions")
                self.roots[group][decision] = rid
            require(
                ("rows" in rule) != ("date" in rule),
                f"{rid}: expected one decision table",
            )
            if "date" in rule:
                require(
                    len(rule["conditions"]) == 2
                    and all(
                        a["op"] == "date"
                        and isinstance(a.get("observed_on"), str)
                        and a["field"] in d["event_fields"]
                        and a["event"] == a["field"]
                        and (a["unknown"], a["absent"]) == ("unknown", "absent")
                        for a in rule["conditions"].values()
                    ),
                    f"{rid}: invalid event slots",
                )
                contract = rule["date"]
                axes = contract["axes"]
                require(
                    len(axes) == 2 and set(axes) == rule["conditions"].keys(),
                    f"{rid}: invalid matrix axes",
                )
                fields = [rule["conditions"][a]["field"] for a in axes]
                require(
                    len(set(fields)) == 2
                    and set(fields)
                    <= set(contract["event_substitutions"])
                    <= set(d["event_fields"]),
                    f"{rid}: invalid event substitutions",
                )
                require(
                    contract["profile"] in self.profiles, f"{rid}: unknown date profile"
                )
                if "stages" in contract:
                    field, stages, active = contract["stages"]
                    require(
                        field == "recognition_stage"
                        and set(stages) == {"pre-agreement", "post", None}
                        and active in stages
                        and active is not None,
                        f"{rid}: invalid stage replay",
                    )
            else:
                require(
                    rule["rows"][-1][0] is True
                    and all(e is not True for e, _ in rule["rows"][:-1]),
                    f"{rid}: exactly one final default row required",
                )
                if "outputs" in rule:
                    require(
                        all(k is None or k in rule["outputs"] for _, k in rule["rows"]),
                        f"{rid}: undefined outcome",
                    )
        require(all(self.roots.values()), "unruled fixture group")
        require(
            used_scopes == self.scopes.keys()
            and all(
                scope
                and all(
                    vals and all(type(v) in (str, int, bool, type(None)) for v in vals)
                    for vals in scope.values()
                )
                for scope in self.scopes.values()
            ),
            "empty, unused or malformed output scope",
        )
        for rid in self.rules:
            self.dependencies(rid)

    def dependencies(self, rid, trail=()):
        require(rid not in trail, f"decision cycle: {trail + (rid,)}")
        deps = {rid}
        for _, source, _ in rule_links(self.rules[rid]):
            require(source in self.rules, f"{rid}: missing upstream table {source}")
            deps |= self.dependencies(source, trail + (rid,))
        return deps

    def rule_value(self, spec, facts, evaluate, *, entry_verified=None):
        rid = spec["source"]
        key = evaluate(rid)[0]
        if "from_action" not in spec:
            return key
        chosen = self.output(rid, key, facts, evaluate, entry_verified=entry_verified)
        codes = (
            [code for _, action, code, _ in chosen[2] if action == spec["from_action"]]
            if chosen
            else []
        )
        require(len(codes) <= 1, f"{rid}: ambiguous upstream action")
        return codes[0] if codes else None

    @staticmethod
    def project_rule_value(spec, value, facts):
        if "equals_field" in spec:
            return (
                None
                if value is None
                else value == value_at(facts, spec["equals_field"])
            )
        return value in spec["in"] if "in" in spec else value

    def atom(self, spec, facts, evaluate, *, entry_verified=None):
        op = spec["op"]
        if op == "rule":
            value = self.rule_value(
                spec, facts, evaluate, entry_verified=entry_verified
            )
            return self.project_rule_value(spec, value, facts)
        value = value_at(facts, spec["field"])
        if op == "date":
            observed = value_at(facts, spec["observed_on"])
            if value not in (MISSING, None, ABSENT) and (
                observed in (MISSING, None)
                or date_state(value, observed, True) == "after"
            ):
                return "unknown"
            return date_state(value, spec["cutoff"])
        if op == "present":
            return value is not MISSING and value is not None
        if op == "supplied":
            return value is not MISSING
        if value is MISSING or value is None:
            return spec.get("unknown")
        if op == "enum":
            return value if value in spec["values"] else spec.get("unknown")
        if op == "eq":
            return type(value) is type(spec["value"]) and value == spec["value"]
        if op in ("in", "not_in"):
            if "known_values" in spec and value not in spec["known_values"]:
                return spec.get("unknown")
            return (value in spec["values"]) == (op == "in")
        if op == "ge":
            return value >= spec["value"]
        if op == "equal_fact":
            return value == value_at(facts, spec["other"])
        if op == "transaction-age":
            as_of = value_at(facts, spec["as_of"])
            if as_of is MISSING or as_of is None:
                return None
            transaction, price = date.fromisoformat(value), date.fromisoformat(as_of)
            if transaction > price:
                return "future"
            years = self.age_contract["years"].get(value_at(facts, spec["area"]))
            if years is None:
                return None
            return "over-age" if transaction < anniversary(price, years) else "within"
        raise Invalid(f"unknown atom type {op}")

    def evaluate(self, facts, *, entry_verified=None):
        @lru_cache(maxsize=None)
        def one(rid):
            rule = self.rules[rid]
            atoms = {
                name: self.atom(spec, facts, one, entry_verified=entry_verified)
                for name, spec in rule["conditions"].items()
            }
            if "date" in rule:
                contract = rule["date"]
                x, y = (atoms[k] for k in contract["axes"])
                return self.profiles[contract["profile"]][DATE_STATES.index(x)][
                    DATE_STATES.index(y)
                ], atoms
            return Decisions.row_outcome(rule, atoms), atoms

        return one

    @staticmethod
    def row_outcome(rule, atoms):
        for expr, outcome in rule["rows"]:
            if predicate(expr, atoms) is True:
                return outcome
        raise Invalid("no matching decision row")

    def scope(self, rid, key):
        return self.scopes[self.rules[rid]["output_scope"][key]]

    def output(
        self,
        rid,
        key,
        facts,
        one,
        output_override=None,
        scope_override=None,
        *,
        entry_verified=None,
    ):
        if key is None or not scope_matches(
            self.scope(rid, key) if scope_override is None else scope_override,
            facts,
            entry_verified=entry_verified,
        ):
            return None

        def resolve(value):
            if isinstance(value, dict):
                if value.keys() == {"fact"}:
                    v = value_at(facts, value["fact"])
                    require(
                        v is not MISSING,
                        f"{rid}/{key}: output field {value['fact']} missing",
                    )
                    return v
                if value.keys() in ({"rule"}, {"rule", "from_action"}):
                    return self.rule_value(
                        {"source": value["rule"]}
                        | {k: v for k, v in value.items() if k != "rule"},
                        facts,
                        one,
                        entry_verified=entry_verified,
                    )
                return {k: resolve(v) for k, v in value.items()}
            if isinstance(value, list):
                return [resolve(v) for v in value]
            return value

        definition = (
            self.rules[rid]["outputs"][key]
            if output_override is None
            else output_override
        )
        result, claims, actions = resolve(definition)
        rule = self.rules[rid]
        # A hold selects the unresolved branch, not the complete obligation list.
        for guard, source, keep in rule.get("co_emit", {}).get(key, ()):
            if predicate(guard, one(rid)[1]) is True:
                _, extra_claims, extra_actions = resolve(rule["outputs"][source])
                claims.extend(c for c in extra_claims if c in keep and c not in claims)
                actions.extend(
                    a for a in extra_actions if a[0] in keep and a not in actions
                )
        if result == "forbid" and rule.get("accumulate_exclusions"):
            # Once the candidate is excluded, preserve every independently confirmed
            # legal exclusion. A policy non-adoption/hold is not a legal ground.
            for expr, other in rule["rows"]:
                if (
                    other is None
                    or other == key
                    or rule["outputs"][other][0] != "forbid"
                    or not scope_matches(
                        self.scope(rid, other), facts, entry_verified=entry_verified
                    )
                    or predicate(expr, one(rid)[1]) is not True
                ):
                    continue
                _, extra_claims, extra_actions = resolve(rule["outputs"][other])
                claims.extend(c for c in extra_claims if c not in claims)
                actions.extend(a for a in extra_actions if a not in actions)
        return result, claims, [tuple(a) for a in actions]

    def emitted(self, group, facts, one, *, entry_verified=None):
        return {
            dec: value
            for dec, rid in self.roots[group].items()
            if (
                value := self.output(
                    rid, one(rid)[0], facts, one, entry_verified=entry_verified
                )
            )
            is not None
        }

    def inputs(self, rid):
        out = set()
        for rule in self.dependencies(rid):
            for spec in self.rules[rule]["conditions"].values():
                out.update(
                    spec[k]
                    for k in (
                        "field",
                        "other",
                        "as_of",
                        "area",
                        "observed_on",
                        "equals_field",
                    )
                    if k in spec
                )
        return out

    def decide(self, group, facts):
        """Return typed decision records for a named pilot issue, not an appraisal."""
        require(group in self.roots, f"unknown land decision group: {group}")
        require(isinstance(facts, dict), "facts must be an object")
        return self._decide(group, facts)

    def _decide(self, group, facts, *, entry_verified=None):
        try:
            # Keep the ordinary decide path usable by the baseline's evaluator.
            one = (
                self.evaluate(facts)
                if entry_verified is None
                else self.evaluate(facts, entry_verified=entry_verified)
            )
            return [
                self.decision_record(did, value)
                for did, value in self.emitted(
                    group, facts, one, entry_verified=entry_verified
                ).items()
            ]
        except (TypeError, OverflowError, ValueError) as exc:
            if isinstance(exc, Invalid):
                raise
            raise Invalid("invalid structured decision fact") from exc

    def _intake_hold(self, code):
        claim = "land.route.purpose-gate"
        return [
            self.decision_record(
                "choose-route", ("hold", [claim], [(claim, "ask", code, {})])
            )
        ]

    def route(self, facts, issues=()):
        """Route one confirmed assignment; allow issue evaluation only after intake.

        `decide` is the lower-level single-issue API used by the pinned fixtures.
        Only the caller's verified facts are accepted, never free-text inference.
        """
        require(isinstance(facts, dict), "facts must be an object")
        require(
            isinstance(issues, (tuple, list))
            and all(isinstance(g, str) for g in issues)
            and len(issues) == len(set(issues))
            and set(issues) <= self.roots.keys(),
            "invalid issue groups",
        )
        purpose = facts.get("purpose")
        if type(facts.get("purpose_count")) is not int or facts["purpose_count"] != 1:
            return self._intake_hold("single_or_separate_assignments")
        entry_verified = False
        if purpose in ("public-acquisition", "public-use"):
            gate = self.decide("compensation-entry-integration", facts)
            if not gate or gate[0]["result"] != "select":
                return gate
            # The approved success record specifically describes acquisition.
            # For use, check the shared chain without emitting that record.
            if purpose == "public-use":
                gate = []
            entry_verified = True
        elif purpose == "collateral":
            gate = self.decide("collateral-one-unknown", facts)
            if not any(
                r["decision_id"] == "collateral-entry" and r["result"] == "select"
                for r in gate
            ):
                return gate
        elif purpose == "tax":
            return self.decide("tax-one-unknown", facts)
        elif purpose in (
            "execution-auction",
            "compensation-litigation",
            "non-compensation-litigation",
        ):
            gate = self.decide("court-route", facts)
            if (
                purpose != "execution-auction"
                or not gate
                or gate[0]["result"] != "select"
            ):
                return gate
        elif purpose == "general":
            gate = self.decide("report-advice-mixed", facts)
            if not gate:
                return self._intake_hold("goal")
            if not any(a["code"] == "general_land" for a in gate[0]["required_action"]):
                return gate
        else:
            return self._intake_hold("purpose")
        gate_groups = {
            "report-advice-mixed",
            "court-route",
            "compensation-entry-integration",
            "collateral-one-unknown",
            "tax-one-unknown",
        }
        results = {r["decision_id"]: r for r in gate}
        for group in issues:
            require(group not in gate_groups, f"entry group is not an issue: {group}")
            for result in self._decide(group, facts, entry_verified=entry_verified):
                key = result["decision_id"]
                require(
                    key not in results or results[key] == result,
                    f"conflicting issue decisions: {key}",
                )
                results[key] = result
        return list(results.values())

    def decision_record(self, did, value):
        result, claims, actions = value
        if result == "forbid":
            require(
                any(
                    self.claims[c]["effect"] == "must-not"
                    and self.claims[c]["kind"] == "law"
                    for c in claims
                ),
                "forbid requires legal evidence",
            )
        evidence = sorted({e for c in claims for e in self.claims[c]["evidence_refs"]})
        return {
            "decision_id": did,
            "result": result,
            "selected_claim_ids": claims,
            "required_action": [
                dict(
                    fields,
                    claim_id=cid,
                    action=action,
                    code=code,
                    effect=self.claims[cid]["effect"],
                )
                for cid, action, code, fields in actions
            ],
            "evidence": evidence,
        }


def table_data(fixture):
    """Extract only executable inputs; pinned expectations are never evaluator inputs."""
    # Group names come from the actual emitted roots, not from pinned cases.
    return {
        k: fixture[k]
        for k in (
            "claims",
            "rules",
            "output_scopes",
            "date_profiles",
            "transaction_age_contract",
            "event_fields",
        )
    } | {
        "groups": sorted(
            {g for rule in fixture["rules"].values() for g in rule.get("emit", {})}
        )
    }


def load_fixture():
    """Read the exact approved contract, without trusting working-tree filters."""
    raw = FIXTURE.read_bytes()
    require(
        hashlib.sha256(raw).hexdigest() == FIXTURE_SHA256,
        "approved fixture bytes changed",
    )
    return json.loads(raw)


def load_land_router():
    """Construct a land evaluator from the approved rules, not the case oracle."""
    return Decisions(table_data(load_fixture()))
