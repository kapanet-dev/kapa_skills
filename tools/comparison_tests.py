# SPDX-License-Identifier: AGPL-3.0-only
"""Land pilot integration and generated model integrity tests."""

import hashlib
import re
import subprocess
import sys
import unittest
from pathlib import Path
from copy import deepcopy
from unittest.mock import patch

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools import comparisons as c
from tools import check_land_baseline as baseline
from tools.land_router import FIXTURE, FIXTURE_SHA256, Invalid, load_land_router


class EditionTests(unittest.TestCase):
    def test_current_and_pinned_tampering(self):
        data = baseline.load_fixture()
        current = c.read("docs/law-index.json")["laws"]["009295"]["current"]
        for key in sorted(c.ACT_EXCERPTS | {"AA"}):
            path = data["sources"][key]
            old = baseline.blob(path)
            live = (c.ROOT / path).read_text(encoding="utf-8")
            entries = [
                entry
                for eid, ev in data["evidence"].items()
                if ev["source"] == key
                for entry in data["requirement_inventory"]["by_evidence"][eid]
            ]
            self.assertTrue(entries)
            c.verify_counterpart(key, old, live, current, entries)
            for frozen, active, edition in [
                (old + "!", live, current),
                (old, live + "!", current),
                (old, old, current),
                (old, live, dict(current, efYd="20270617")),
                (old, live, dict(current, lsiSeq="289333")),
            ]:
                with self.subTest(key=key, edition=edition), self.assertRaises(Invalid):
                    c.verify_counterpart(key, frozen, active, edition, entries)
            if key == "AA":
                self.assertEqual(len(entries), 3)
                for field in ("quote", "addendum"):
                    bad = deepcopy(entries)
                    bad[0][field] += "!"
                    with self.assertRaises(Invalid):
                        c.verify_counterpart(key, old, live, current, bad)

    def test_unrelated_source_still_requires_exact_text(self):
        with self.assertRaises(Invalid):
            c.verify_counterpart("DA", "same", "changed", {}, [])


class RouterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = load_land_router()

    def test_fixture_exact_bytes(self):
        self.assertEqual(
            hashlib.sha256(FIXTURE.read_bytes()).hexdigest(), FIXTURE_SHA256
        )
        # A Windows working tree may still match after Git normalizes the staged blob.
        committed = subprocess.check_output(
            ["git", "show", "HEAD:comparisons/fixtures/pilot-land-fixtures.json"],
            cwd=c.ROOT,
        )
        self.assertEqual(hashlib.sha256(committed).hexdigest(), FIXTURE_SHA256)

    def test_intake_gates_cannot_be_bypassed_by_downstream_facts(self):
        facts = {
            "purpose": "public-acquisition",
            "scope": "land",
            "purpose_count": 1,
            "project_law_verified": None,
            "special_rule_reviewed": True,
            "applicable_versions_reviewed": True,
            "entry_gates": {
                "project_law_verified": True,
                "special_rule_reviewed": True,
                "applicable_versions_reviewed_except_named_transition_under_test": True,
            },
        }
        (result,) = self.engine.route(facts, ["public-project-price-effects"])
        self.assertEqual(
            (result["result"], result["required_action"][0]["code"]),
            ("hold", "project_law"),
        )
        (result,) = self.engine.route(
            facts | {"project_law_verified": True, "purpose_count": 2},
            ["public-project-price-effects"],
        )
        self.assertEqual(
            (result["result"], result["required_action"][0]["code"]),
            ("hold", "single_or_separate_assignments"),
        )

    def test_unconfirmed_goal_holds_before_general_method(self):
        facts = {
            "purpose": "general",
            "scope": "land",
            "purpose_count": 1,
            "deliverable": "appraisal-report",
            "other_main_method_exception": False,
        }
        for inputs in (facts, facts | {"goal": None}, facts | {"goal": "unrecognized"}):
            with self.subTest(inputs=inputs):
                self.assertEqual(self.engine.decide("report-advice-mixed", inputs), [])
                (result,) = self.engine.route(inputs, ["actual-price-date-adoption"])
                self.assertEqual(
                    (result["result"], result["required_action"][0]["code"]),
                    ("hold", "goal"),
                )
        inputs = facts | {"goal": "sale-price-reference"}
        self.assertEqual(
            self.engine.route(inputs), self.engine.decide("report-advice-mixed", inputs)
        )
        codes = {
            a["code"]
            for r in self.engine.route(inputs, ["actual-price-date-adoption"])
            for a in r["required_action"]
        }
        self.assertTrue({"general_land", "public_land_price_standard"} <= codes)
        (advice,) = self.engine.route(
            inputs | {"deliverable": "advice"}, ["actual-price-date-adoption"]
        )
        self.assertEqual(advice["required_action"][0]["code"], "consulting_750")

    def test_route_evaluates_only_caller_facts(self):
        common = {
            "scope": "land",
            "purpose_count": 1,
            "other_main_method_exception": False,
        }
        general = {"purpose": "general", "deliverable": "appraisal-report"}
        compensation = {
            "project_law_verified": True,
            "special_rule_reviewed": True,
            "applicable_versions_reviewed": True,
        }
        engine = load_land_router()
        for inputs in (
            general,
            general | {"goal": "sale-price-reference"},
            {"purpose_count": 2},
            {},
            compensation | {"purpose": "public-acquisition"},
            compensation
            | {
                "purpose": "public-use",
                "scope": "aboveground-space",
                "duration": "temporary",
            },
            compensation
            | {
                "purpose": "public-use",
                "scope": "subsurface-space",
                "entry_gates": {"project_law_verified": False},
            },
            {"purpose": "execution-auction"},
            {"purpose": "tax"},
            {
                "purpose": "collateral",
                "rights_review": "known",
                "institution_acceptance": "accepted",
                "agreement_consistent": True,
            },
        ):
            facts = common | inputs
            original = deepcopy(facts)
            evaluate = engine.evaluate

            def verify(actual, **kwargs):
                self.assertEqual(actual, original)
                return evaluate(actual, **kwargs)

            with (
                self.subTest(inputs=inputs),
                patch.object(engine, "evaluate", side_effect=verify),
            ):
                engine.route(facts, ["actual-price-date-adoption", "space-duration"])
                self.assertEqual(facts, original)

    def test_use_confirmation_does_not_route_to_acquisition(self):
        facts = {
            "purpose": "public-use",
            "scope": "subsurface-space",
            "purpose_count": 1,
            "project_law_verified": True,
            "special_rule_reviewed": True,
            "applicable_versions_reviewed": True,
        }
        records = self.engine.route(
            facts, ["space-duration", "public-project-price-effects"]
        )
        self.assertNotIn("choose-route", {r["decision_id"] for r in records})
        self.assertIn("use-crosscheck", {r["decision_id"] for r in records})
        self.assertNotIn("acquire-crosscheck", {r["decision_id"] for r in records})

    def test_tax_gateway_cannot_expose_method_or_governing_rule(self):
        facts = {
            "purpose": "tax",
            "scope": "land",
            "purpose_count": 1,
            "tax_type": "property-tax",
            "assessment_date": "2026-10-01",
            "requested": "published-price-reference-only",
        }
        records = self.engine.route(
            facts, ["public-project-price-effects", "actual-price-date-adoption"]
        )
        self.assertEqual(
            [(r["result"], r["required_action"][0]["action"]) for r in records],
            [("select", "return_reference_only"), ("hold", "external_source_required")],
        )

    def test_collateral_conflict_stops_methods(self):
        facts = {
            "scope": "land",
            "purpose_count": 1,
            "purpose": "collateral",
            "rights_review": "known",
            "institution_acceptance": "accepted",
            "agreement_consistent": False,
        }
        records = self.engine.route(facts, ["actual-price-date-adoption"])
        self.assertEqual(
            {
                r["decision_id"]: (r["result"], r["required_action"][0]["code"])
                for r in records
            },
            {
                "collateral-entry": ("hold", "revised_agreement"),
                "collateral-agreement": ("forbid", "inconsistent_agreement_term"),
            },
        )
        self.assertIn(
            "general-main-method",
            {
                r["decision_id"]
                for r in self.engine.route(
                    facts
                    | {
                        "agreement_consistent": True,
                        "other_main_method_exception": False,
                    },
                    ["actual-price-date-adoption"],
                )
            },
        )


class CompilerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scope = c.read("comparisons/scope.json")["assets"][0]
        cls.pilot = c.read("comparisons/land.json")
        cls.fixture = baseline.load_fixture()
        cls.registry, cls.edges = c.registries()
        cls.evidence = c.evidence_records(cls.fixture, cls.pilot["context_evidence"])

    def validate_model(self, pilot):
        return c.validate_model(
            self.scope, pilot, self.fixture, self.registry, self.edges, self.evidence
        )

    def test_warning_ids_reject_equal_count_substitution(self):
        approved = c.read("comparisons/warnings.json")
        c.equal_warnings(reversed(approved), approved)
        with self.assertRaises(Invalid):
            c.equal_warnings([*approved[:-1], "stale:different-warning"], approved)

    def test_machine_view_mirrors_only_comparison_edges(self):
        arcs = self.validate_model(self.pilot)
        actual = {c.edge_identity(e): e for e in arcs}
        for edge in self.pilot["edges"]:
            kind, src, dst = c.edge_identity(edge)
            if kind == "same_asset_other_purpose":
                self.assertEqual(
                    actual[kind, dst, src], edge | {"from": dst, "to": src}
                )
            else:
                self.assertNotIn((kind, dst, src), actual)
        for kind, src, _ in actual:
            if src == "use/land/tax":
                self.assertNotIn(kind, {"governed_by", "alternative_method"})

    def test_reverse_duplicate_and_prerequisite_cycle_fail(self):
        pilot = deepcopy(self.pilot)
        edge = next(
            e for e in pilot["edges"] if e["type"] == "same_asset_other_purpose"
        )
        pilot["edges"].append(edge | {"from": edge["to"], "to": edge["from"]})
        with self.assertRaises(Invalid):
            self.validate_model(pilot)
        pilot = deepcopy(self.pilot)
        edge = next(
            e for e in pilot["edges"] if e["from"] == "check/land/project-version"
        )
        pilot["edges"].append(edge | {"from": edge["to"], "to": edge["from"]})
        with self.assertRaises(Invalid):
            self.validate_model(pilot)

    def test_governing_edge_wrong_article_rejected_even_in_same_source_file(self):
        pilot = deepcopy(self.pilot)
        edge = next(
            e
            for e in pilot["edges"]
            if e["from"] == "method_use/land/public-use/rental"
        )
        edge["to"] = "law/009471@261727#a31"
        with self.assertRaises(Invalid):
            self.validate_model(pilot)

    def test_adjacent_numbered_provisions_are_not_interchangeable(self):
        pairs = [
            ("space-temporary.2", "space-permanent.2"),
            ("building-legal.1", "building-cap.1"),
        ]
        for eid, other in pairs:
            e, alt = self.evidence[eid], self.evidence[other]
            with self.subTest(evidence=eid), self.assertRaises(Invalid):
                c.exact_locator(
                    eid, alt["sentences"][0], e["path"], baseline.blob(e["path"])
                )
        e = self.evidence["actual-gate.1"]
        (original,) = e["sentences"]
        text = baseline.blob(e["path"])
        wrong = next(
            i for i, line in enumerate(text.splitlines(), 1) if line.startswith("12. ")
        )
        with self.assertRaises(Invalid):
            c.exact_locator(
                e["id"],
                original | {"line": wrong, "quote": text.splitlines()[wrong - 1]},
                e["path"],
                text,
            )
        e = self.evidence["building-cap.1"]
        with self.assertRaises(Invalid):
            c.exact_locator(
                e["id"],
                e["sentences"][0]
                | {"promulgation": "부 칙 <국토교통부령 제5호, 2013. 4. 25.>"},
                e["path"],
                baseline.blob(e["path"]),
            )

    def test_reject_unregistered_paths_and_skill(self):
        for path in (
            "../README.md",
            "docs/../README.md",
            "https://not-a-path.invalid",
            "nonexistent.md",
        ):
            with self.subTest(path=path), self.assertRaises(Invalid):
                c.check_path(path)
        pilot = deepcopy(self.pilot)
        pilot["uses"][0]["skill_ids"].append("skill/nonexistent")
        with self.assertRaises(Invalid):
            self.validate_model(pilot)

    def test_public_use_methods_and_page_match_fixture_scope_outcomes(self):
        cooked, paths = c.compile_data(
            self.scope, self.pilot, self.fixture, self.registry, self.edges
        )
        page = c.render(cooked, paths, self.fixture["skills_commit"]).decode("utf-8")
        self.assertEqual(
            (c.ROOT / self.scope["page"]).read_bytes(), page.encode("utf-8")
        )
        (index_use,) = [
            u
            for u in c.read(c.INDEX)["assets"][0]["uses"]
            if u["purpose"] == "public-use"
        ]
        (source_use,) = [u for u in self.pilot["uses"] if u["purpose"] == "public-use"]
        self.assertEqual(index_use["method_uses"], source_use["method_uses"])
        engine = load_land_router()
        verified = {
            "project_law_verified": True,
            "special_rule_reviewed": True,
            "applicable_versions_reviewed_except_named_transition_under_test": True,
        }
        base = {"purpose": "public-use", "entry_gates": verified}
        roles = {
            "apply_method": "primary",
            "alternative_method_permitted": "conditional",
            "use_formula": "primary",
            "compare_with_other_method": "cross_check",
        }
        rows = [
            line for line in page.splitlines() if "](#purpose-public-use) |" in line
        ]
        scopes = {
            "whole-land": {None: "토지 자체 사용"},
            "subsurface-space": {
                "temporary": "지하·지상공간의 한시적 사용",
                "permanent": "지하·지상공간의 사실상 영구 사용",
            },
            "aboveground-space": {
                "temporary": "지하·지상공간의 한시적 사용",
                "permanent": "지하·지상공간의 사실상 영구 사용",
            },
        }
        self.assertEqual(len(rows), 3)
        for scope, durations in scopes.items():
            for duration, label in durations.items():
                with self.subTest(scope=scope, duration=duration):
                    expected = {}
                    for rental_cases in (True, False):
                        facts = base | {
                            "scope": scope,
                            "duration": duration,
                            "appropriate_rental_cases": rental_cases,
                            "rental_comparison_unsuitable_for_land": False,
                        }
                        for r in engine.decide("space-duration", facts):
                            for a in r["required_action"]:
                                if a["action"] in roles:
                                    expected[a["claim_id"]] = roles[a["action"]]
                    scoped = [
                        m
                        for m in index_use["method_uses"]
                        if scope in m["applies_when"]["scope"]
                        and m["applies_when"].get("duration", duration) == duration
                    ]
                    self.assertTrue(all(len(m["claim_refs"]) == 1 for m in scoped))
                    self.assertEqual(
                        {m["claim_refs"][0]: m["role"] for m in scoped}, expected
                    )
                    (row,) = [line for line in rows if f"| {label} ·" in line]
                    anchors = set(re.findall(r"\]\(#(claim-[a-z-]+)\)", row))
                    self.assertEqual(
                        anchors, {"claim-" + cid.replace(".", "-") for cid in expected}
                    )
                    for method in scoped:
                        (cid,) = method["claim_refs"]
                        if cid.startswith("land.use.space."):
                            self.assertEqual(
                                method["label"], self.fixture["claims"][cid]["text"]
                            )
                        self.assertIn("[" + method["label"] + "]", row)
        for scope in ("subsurface-space", "aboveground-space"):
            (hold,) = [
                r
                for r in engine.decide("space-duration", base | {"scope": scope})
                if r["decision_id"] == "space-formula"
            ]
            self.assertEqual(
                (hold["result"], hold["required_action"][0]["code"]),
                ("hold", "duration"),
            )
        self.assertIn("공간 사용의 기간이 불명확하면 식 선택을 보류한다.", page)

    def test_context_claim_cannot_override_inventory_modality(self):
        apply = "land.context.collateral-auction-apply"
        consider = "land.context.collateral-auction-input"
        claims = self.pilot["context_claims"]
        self.assertEqual(
            claims[apply]["evidence_refs"], claims[consider]["evidence_refs"]
        )
        for cid, different in ((apply, "may"), (consider, "must")):
            pilot = deepcopy(self.pilot)
            pilot["context_claims"][cid]["effect"] = different
            with (
                self.subTest(claim=cid),
                self.assertRaisesRegex(
                    Invalid, "effect does not match requirement modality"
                ),
            ):
                self.validate_model(pilot)
        pilot = deepcopy(self.pilot)
        pilot["context_claims"][consider]["requirement_refs"][
            "collateral-gate.3"
        ].extend(claims[apply]["requirement_refs"]["collateral-gate.3"])
        with self.assertRaisesRegex(
            Invalid, "effect does not match requirement modality"
        ):
            self.validate_model(pilot)

    def test_output_determinism_with_reordered_maps_and_edges(self):
        def reverse_maps(value):
            if isinstance(value, dict):
                return {k: reverse_maps(v) for k, v in reversed(list(value.items()))}
            if isinstance(value, list):
                return [reverse_maps(v) for v in value]
            return value

        a, paths = c.compile_data(
            self.scope, self.pilot, self.fixture, self.registry, self.edges
        )
        solo = reverse_maps(self.pilot)
        solo["edges"].reverse()
        b, _ = c.compile_data(
            reverse_maps(self.scope),
            solo,
            reverse_maps(self.fixture),
            self.registry,
            self.edges,
        )
        self.assertEqual(c.encode(a), c.encode(b))
        pin = self.fixture["skills_commit"]
        self.assertEqual(c.render(a, paths, pin), c.render(b, paths, pin))


if __name__ == "__main__":
    unittest.main(verbosity=2)
