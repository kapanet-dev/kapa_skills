# SPDX-License-Identifier: AGPL-3.0-only
"""Offline model/source checks; witness tests run only when Z3 is installed."""

from contextlib import redirect_stdout
from datetime import date
from importlib.util import find_spec
import io
import json
from pathlib import Path
import tempfile
import unittest

from tools import smt_check as smt


def sample():
    return json.loads(
        smt.DEFAULT.read_text(encoding="utf-8"), object_pairs_hook=smt.unique
    )


def pilot():
    path = smt.DEFAULT.with_name("smt_cases.json")
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=smt.unique)


class SourceTests(unittest.TestCase):
    def test_pilot_facts_and_sources(self):
        data = pilot()
        smt.validate(data)
        del data["baseline"]["restriction"]
        with self.assertRaisesRegex(ValueError, "every fact"):
            smt.validate(data)

    def test_quotes_action_vocabulary_and_override_targets(self):
        smt.validate(sample())
        for change in (
            {"requires": ["typo"]},
            {"applies_when": {"mode": "typo"}},
            {"require": ["verify-original"]},
        ):
            with self.subTest(change=change), self.assertRaises(ValueError):
                data = sample()
                data["skills"]["00-kapa-start"][0].update(change)
                smt.validate(data)
        for change in (
            {"quote": "MISSING NORM"},
            {"clause_id": "heading:다른 제목"},
            {"path": "../SKILL.md"},
        ):
            with self.subTest(change=change), self.assertRaises(ValueError):
                data = sample()
                data["skills"]["00-kapa-start"][0]["evidence"].update(change)
                smt.validate(data)

    def test_priority_cannot_be_authored_in_smt(self):
        data = sample()
        data["skills"]["lca-land-compensation"][1]["overrides"] = [
            "restriction-default"
        ]
        with self.assertRaisesRegex(ValueError, "must come from confirmed registry"):
            smt.validate(data)

    def test_confirmed_priority_is_projected_and_unmapped_effect_fails(self):
        data = pilot()
        self.assertEqual(
            smt.validate(data)["announcement"]["overrides"],
            ["post-recognition", "pre-agreement"],
        )
        announcement = next(
            r
            for r in data["skills"]["lca-land-compensation"]
            if r["id"] == "announcement"
        )
        announcement["forbids"].remove(
            "price-at-recognition"
        )  # Keep the pre-agreement effect intact.
        with self.assertRaisesRegex(
            ValueError,
            r"unreflected confirmed overrides .*post-recognition/price-at-recognition",
        ):
            smt.validate(data)

    def test_unrelated_decision_in_same_clause_does_not_mark_override_in_scope(self):
        data = pilot()
        data["skills"]["pwa-transport"] = [
            r for r in data["skills"]["pwa-transport"] if r["id"] == "road-deemed"
        ]
        rules = smt.validate(data)
        self.assertNotIn("overrides", rules["road-deemed"])
        self.assertNotIn("road-filing-in-works", rules)

    def test_same_rule_reference_requires_matching_endpoint_evidence(self):
        for source, wrong in [
            ("post-recognition", "restricted"),
            ("review-statute-disclosure-sufficient", "review-other-condition-details"),
        ]:
            with self.subTest(wrong=wrong):
                data = pilot()
                rules = {r["id"]: r for group in data["skills"].values() for r in group}
                rules[wrong]["relation"] = rules[source].pop("relation")
                with self.assertRaisesRegex(
                    ValueError, "expected unique confirmed same_rule"
                ):
                    smt.validate(data)

    def test_semantic_reference_must_match_confirmed_relation(self):
        data = pilot()
        rule = data["skills"]["nlp-planning-facilities"][0]
        rule["relation"]["clause_id"] = "law/009410@284065#a65-p1"
        with self.assertRaisesRegex(
            ValueError, "expected unique confirmed applies_by_analogy"
        ):
            smt.validate(data)

    def test_when_required_rejects_unknown_and_gated_actions(self):
        for action in ("typo", "classify-candidate-as-p4-eligible"):
            with self.subTest(action=action):
                data = pilot()
                rule = next(
                    r
                    for r in data["skills"]["lca-land-compensation"]
                    if r["id"] == "p4-candidate-by-cutoff"
                )
                rule["when_required"] = action
                with self.assertRaisesRegex(
                    ValueError, "when_required must name an independent required action"
                ):
                    smt.validate(data)

    def test_original_quote_must_be_in_cited_clause(self):
        data = pilot()
        rule = data["skills"]["ura-management-disposal-plan"][0]
        rule["evidence"].update(
            path=rule["evidence"]["path"].replace("SKILL.md", "source.md"),
            quote="사업시행자는 관리처분계획이 인가ㆍ고시된 다음 날부터 90일 이내에",
        )
        with self.assertRaisesRegex(ValueError, "evidence quote missing"):
            smt.validate(data)

    def test_timeline_matches_checked_in_as_of_selector(self):
        # Check every day of the small declared horizon, not just copied starts.
        from tools.laws.fetch_version import choose

        for series, t in sample()["timelines"].items():
            collection, level = series.split("/")
            p = smt.ROOT / "sources/laws" / collection / "versions" / (level + ".json")
            history = json.loads(p.read_text(encoding="utf-8"))["versions"]
            for d in range(*map(smt.day, t["window"])):
                iso = date.fromordinal(d).isoformat()
                expected = choose(history, iso.replace("-", ""))
                actual = [
                    (r["lsiSeq"], r["efYd"].replace("-", ""))
                    for r in t["intervals"]
                    if r["valid_from"] <= iso < r["valid_to"]
                ]
                self.assertEqual(actual, [(expected["lsiSeq"], expected["efYd"])], iso)


@unittest.skipUnless(find_spec("z3"), "optional z3-solver not installed")
class WitnessTests(unittest.TestCase):
    def setUp(self):
        self.data = sample()
        self.rules = self.data["skills"]
        self.rows = self.data["timelines"]["land-compensation-act/act"]["intervals"]

    def run_model(self, rc, *expected):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder) / "model.json"
            p.write_text(json.dumps(self.data), encoding="utf-8")
            buf = io.StringIO()
            with redirect_stdout(buf):
                self.assertEqual(smt.main([str(p)]), rc)
            for fragment in expected:
                self.assertIn(fragment, buf.getvalue())

    def run_rules(self, mutate, *expected):
        # Mutations of the compiled model intentionally bypass input lint.
        import z3

        rules = smt.validate(self.data)
        mutate(rules)
        with redirect_stdout(io.StringIO()):
            findings = smt.check(z3, self.data, rules)
        self.assertGreaterEqual(len(findings), 1)
        for fragment in expected:
            self.assertTrue(any(fragment in line for line in findings), findings)
        return findings

    def test_real_subset_and_adjacent_boundaries(self):
        self.run_model(0, "findings: 0")

    def test_cross_skill_conflict(self):
        self.rules["00-laws-start"][0]["forbids"] = ["verify-original"]
        self.run_model(
            1,
            "skill-reading-rules/source-check requires",
            "00-laws-start/route-lca forbids",
            "entry=act-article",
            "mode=read",
            "topic=acquired-land",
        )

    def test_missing_exception_guard(self):
        del self.rules["lca-land-compensation"][0]["applies_when"]["restriction"]
        self.run_model(
            1,
            "obligation-conflict: factor-in-restriction",
            "restriction=direct-project-purpose",
        )

    def test_higher_rule_resolves_only_where_active(self):
        import z3

        rules = smt.validate(self.data)
        ordinary = rules["restriction-default"]
        ordinary["applies_when"] = {
            **ordinary["applies_when"],
            "restriction": ["ordinary", "direct-project-purpose"],
        }
        rival = dict(
            ordinary, id="rival", requires=[], forbids=["factor-in-restriction"]
        )
        rules["rival"] = rival
        rules["restriction-exception"]["overrides"] = ["restriction-default", "rival"]
        findings = smt.action_conflicts(z3, rules, self.data["domains"])
        self.assertEqual(len(findings), 1)
        self.assertIn("restriction=ordinary", findings[0])

    def test_static_precedence_cycle(self):
        def mutate(rules):
            rules["restriction-default"]["overrides"] = ["restriction-exception"]
            rules["restriction-exception"]["overrides"] = ["restriction-default"]

        self.run_rules(
            mutate,
            "precedence-cycle:",
            "restriction-default",
            "restriction-exception",
            "(static ranking)",
        )

    def test_split_identity_overlap(self):
        self.rows[1]["valid_to"] = "2027-06-18"
        self.run_model(
            1,
            "version-overlap: land-compensation-act/act on 2027-06-17",
            "286797@2026-12-17 and 286797@2027-06-17",
        )

    def test_one_day_gap(self):
        self.rows[0]["valid_to"] = "2026-12-16"
        self.run_model(
            1,
            "version-gap: land-compensation-act/act on 2026-12-16: no declared version",
        )

    def test_pilot_cases(self):
        self.data = pilot()
        self.run_model(
            0, *(f"case {name}: PASS" for name in self.data["cases"]), "findings: 0"
        )

    def test_missing_proviso_is_not_a_legal_contradiction(self):
        self.data = pilot()
        r = next(
            r
            for r in self.data["skills"]["lca-land-compensation"]
            if r["id"] == "announcement"
        )
        del r["applies_when"]["area_class"]
        self.run_model(
            1, "road-acquisition: missing-requirement", "road_decision_notice=yes"
        )

    def test_routes_can_disagree_without_opposite_literals(self):
        self.data = pilot()

        def mutate(rules):
            del rules["announcement"]["forbids"]

        self.run_rules(
            mutate,
            "route-ambiguous: land-price-basis",
            "partial-with-works: route-ambiguous",
        )

    def test_dead_branch_and_uncovered_case(self):
        self.data = pilot()
        rules = self.data["skills"]["overlay-compensation-land-acquisition"]
        r = next(r for r in rules if r["id"] == "change-transition")
        r["requires"] = []  # Old basis is forbidden but no new basis is specified.
        self.run_model(
            1,
            "route-gap: irregular-use-basis",
            "dead-route: irregular-use-basis/use-actual-use",
            "historic-district: CONFLICT",
            "in_district_19950107=yes",
        )

    def test_road_deadline_priority_removed_yields_permission_conflict(self):
        self.data = pilot()
        self.assertEqual(
            smt.validate(self.data)["road-filing-in-works"]["overrides"],
            ["general-filing-after-year"],
        )
        findings = self.run_rules(
            lambda r: r["road-filing-in-works"].pop("overrides"),
            "road-filing-day-after: permission-conflict: file-initial-taking-adjudication",
            "filing_day=day-after-expiry",
        )
        self.assertEqual(len(findings), 3)
        self.assertEqual(sum("permission-conflict:" in f for f in findings), 2)
        self.assertEqual(sum("expect-not-forbidden:" in f for f in findings), 1)

    def test_road_deadline_off_by_one_day(self):
        self.data = pilot()

        def mutate(rules):
            rules["general-filing-after-year"]["applies_when"]["filing_day"] = [
                "last-day",
                "day-after-expiry",
            ]

        self.run_rules(
            mutate,
            "ordinary-filing-final-day: expect-not-forbidden",
            "filing_day=last-day",
        )

    def test_ignoring_early_demolition_proviso_makes_two_dates_conflict(self):
        self.data = pilot()
        self.run_rules(
            lambda r: r["original-date"]["applies_when"].pop("early_demolition_81_3"),
            "redevelopment-dossier: route-ambiguous: original-asset-basis",
            "early_demolition_81_3=yes",
        )

    def test_ura_analogy_does_not_cover_ordered_matters(self):
        self.data = pilot()
        self.run_rules(
            lambda r: r["ura-taking-analogy"]["applies_when"].pop(
                "ura_issue_separately_regulated"
            ),
            "ura-specific-and-separate-talks: expect-not-required",
        )

    def test_missing_notice_threshold_changes_price_basis(self):
        self.data = pilot()
        findings = self.run_rules(
            lambda r: r["announcement"]["applies_when"].pop(
                "notice_relative_change_met"
            ),
            "notice-one-threshold-missing: missing-requirement",
            "notice-one-threshold-missing: expect-not-required",
            "notice-one-threshold-missing: expect-forbidden",
            "notice_relative_change_met=no",
        )
        self.assertEqual(len(findings), 3)

    def test_replacing_settlement_with_start_of_talks_rejects_timely_price(self):
        self.data = pilot()

        def mutate(rules):
            guard = rules["p4-candidate-after-cutoff"]["applies_when"]
            guard["p4_candidate_publication"] = [
                guard["p4_candidate_publication"],
                "after-talks-by-settlement-or-award",
            ]

        self.run_rules(
            mutate,
            "p4-settlement-not-start: obligation-conflict: classify-candidate-as-p4-eligible",
        )

    def test_removing_p4_reference_date_guard_accepts_ineligible_candidate(self):
        self.data = pilot()
        self.run_rules(
            lambda r: r["p4-candidate-by-cutoff"]["applies_when"].pop(
                "p4_reference_date"
            ),
            "p4-reference-on-or-after-notice: obligation-conflict: classify-candidate-as-p4-eligible",
        )

    def test_p5_does_not_require_p4_candidate_classification(self):
        self.data = pilot()
        self.run_rules(
            lambda r: r["p4-candidate-by-cutoff"].pop("when_required"),
            "p5-does-not-disqualify-candidate: expect-not-required",
        )

    def test_p5_supersedes_p4_selection_not_candidate_eligibility(self):
        self.data = pilot()
        self.run_rules(
            lambda r: r["announcement"]["forbids"].append(
                "classify-candidate-as-p4-eligible"
            ),
            "p5-does-not-disqualify-candidate: expect-not-forbidden",
        )

    def test_unknown_change_time_is_not_forced_into_either_known_basis(self):
        self.data = pilot()
        self.run_rules(
            lambda r: r["change-transition"]["applies_when"].pop("change_time_known"),
            "historic-district-change-date-unknown: expect-not-required",
            "change_time_known=no",
        )

    def test_losing_condition_citation_proviso_flags_a_compliant_report(self):
        self.data = pilot()

        def mutate(rules):
            rule = rules["review-statute-disclosure-sufficient"]
            rule["requires"] = rule.pop("forbids")

        self.run_rules(
            mutate,
            "review-statute-only: expect-not-required",
            "flag-missing-condition-disclosure",
        )

    def test_survey_commission_does_not_leak_into_parcel_appraisal(self):
        self.data = pilot()
        self.run_rules(
            lambda r: r["minister-ordinary-commission"]["applies_when"].pop(
                "annual_standard_price_survey"
            ),
            "individual-parcel-only: expect-not-required",
            "minister-commission-to-two-plus-firms",
        )

    def test_appropriate_sale_does_not_make_its_use_mandatory(self):
        self.data = pilot()

        def mutate(rules):
            rule = rules["parcel-appraiser-sale-option"]
            rule["requires"] = list(rule["permits"])

        self.run_rules(
            mutate,
            "individual-parcel-only: expect-not-required",
            "parcel-appraiser-use-appropriate-sale",
        )

    def test_losing_single_commission_exception_requires_two_firms(self):
        self.data = pilot()
        self.run_rules(
            lambda r: r["minister-ordinary-commission"]["applies_when"].pop(
                "minister_commission_choice"
            ),
            "eligible-single-survey: expect-not-required",
            "minister-commission-to-two-plus-firms",
        )

    def test_window_boundary_gap(self):
        self.rows[0]["valid_from"] = "2026-09-09"
        self.run_model(1, "version-gap: land-compensation-act/act on 2026-09-08")
