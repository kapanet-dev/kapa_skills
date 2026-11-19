# SPDX-License-Identifier: GPL-3.0-only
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
    return json.loads(smt.DEFAULT.read_text(encoding='utf-8'), object_pairs_hook=smt.unique)


def pilot():
    path = smt.DEFAULT.with_name('smt_cases.json')
    return json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=smt.unique)


class SourceTests(unittest.TestCase):
    def test_pilot_facts_and_sources(self):
        data = pilot()
        smt.validate(data)
        del data['baseline']['restriction']
        with self.assertRaisesRegex(ValueError, 'every fact'):
            smt.validate(data)

    def test_quotes_action_vocabulary_and_override_targets(self):
        smt.validate(sample())
        for change in ({'quote': 'MISSING NORM'}, {'requires': ['typo']}, {'overrides': ['typo']},
                       {'applies_when': {'mode': 'typo'}}, {'require': ['verify-original']}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                data = sample()
                data['skills']['00-kapa-start'][0].update(change)
                smt.validate(data)

    def test_timeline_matches_checked_in_as_of_selector(self):
        # Check every day of the small declared horizon, not just copied starts.
        from tools.laws.fetch_version import choose
        for series, t in sample()['timelines'].items():
            collection, level = series.split('/')
            p = smt.ROOT / 'sources/laws' / collection / 'versions' / (level + '.json')
            history = json.loads(p.read_text(encoding='utf-8'))['versions']
            for d in range(*map(smt.day, t['window'])):
                iso = date.fromordinal(d).isoformat()
                expected = choose(history, iso.replace('-', ''))
                actual = [(r['lsiSeq'], r['efYd'].replace('-', '')) for r in t['intervals']
                          if r['valid_from'] <= iso < r['valid_to']]
                self.assertEqual(actual, [(expected['lsiSeq'], expected['efYd'])], iso)


@unittest.skipUnless(find_spec('z3'), 'optional z3-solver not installed')
class WitnessTests(unittest.TestCase):
    def setUp(self):
        self.data = sample()
        self.rules = self.data['skills']
        self.rows = self.data['timelines']['land-compensation-act/act']['intervals']

    def run_model(self, rc, *expected):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder) / 'model.json'
            p.write_text(json.dumps(self.data), encoding='utf-8')
            buf = io.StringIO()
            with redirect_stdout(buf):
                self.assertEqual(smt.main([str(p)]), rc)
            for fragment in expected:
                self.assertIn(fragment, buf.getvalue())

    def test_real_subset_and_adjacent_boundaries(self):
        self.run_model(0, 'findings: 0')

    def test_cross_skill_conflict(self):
        self.rules['00-laws-start'][0]['forbids'] = ['verify-original']
        self.run_model(1, 'skill-reading-rules/source-check requires', '00-laws-start/route-lca forbids',
                       'entry=act-article', 'mode=read', 'topic=acquired-land')

    def test_missing_exception_precedence(self):
        del self.rules['lca-land-compensation'][1]['overrides']
        self.run_model(1, 'obligation-conflict: factor-in-restriction', 'restriction=direct-project-purpose')

    def test_higher_rule_resolves_only_where_active(self):
        ordinary, exception = self.rules['lca-land-compensation'][:2]
        # A third rule outranks both opposed defaults only for the special case.
        rival = dict(ordinary, id='rival', requires=[], forbids=['factor-in-restriction'])
        self.rules['lca-land-compensation'].append(rival)
        exception['overrides'].append('rival')
        self.run_model(1, 'restriction=ordinary', 'findings: 1')

    def test_static_precedence_cycle(self):
        self.rules['lca-land-compensation'][0]['overrides'] = ['restriction-exception']
        self.run_model(1, 'precedence-cycle:', 'restriction-default', 'restriction-exception', '(static ranking)')

    def test_split_identity_overlap(self):
        self.rows[1]['valid_to'] = '2027-06-18'
        self.run_model(1, 'version-overlap: land-compensation-act/act on 2027-06-17',
                       '286797@2026-12-17 and 286797@2027-06-17')

    def test_one_day_gap(self):
        self.rows[0]['valid_to'] = '2026-12-16'
        self.run_model(1, 'version-gap: land-compensation-act/act on 2026-12-16: no declared version')

    def test_pilot_cases(self):
        self.data = pilot()
        self.run_model(0, *(f'case {name}: PASS' for name in self.data['cases']), 'source-review', 'findings: 0')

    def test_missing_proviso_is_not_a_legal_contradiction(self):
        self.data = pilot()
        r = next(r for r in self.data['skills']['lca-land-compensation'] if r['id'] == 'announcement')
        del r['applies_when']['area_class']
        self.run_model(1, 'road-acquisition: missing-requirement', 'road_decision_notice=yes')

    def test_routes_can_disagree_without_opposite_literals(self):
        self.data = pilot()
        r = next(r for r in self.data['skills']['lca-land-compensation'] if r['id'] == 'announcement')
        del r['forbids']
        self.run_model(1, 'route-ambiguous: land-price-basis', 'partial-with-works: CONFLICT')

    def test_dead_branch_and_uncovered_case(self):
        self.data = pilot()
        rules = self.data['skills']['overlay-compensation-land-acquisition']
        r = next(r for r in rules if r['id'] == 'change-transition')
        r['requires'] = []  # Old basis is forbidden but no new basis is specified.
        self.run_model(1, 'route-gap: irregular-use-basis', 'dead-route: irregular-use-basis/use-actual-use',
                       'historic-district: CONFLICT', 'in_district_19950107=yes')

    def test_window_boundary_gap(self):
        self.rows[0]['valid_from'] = '2026-09-09'
        self.run_model(1, 'version-gap: land-compensation-act/act on 2026-09-08')
