# SPDX-License-Identifier: GPL-3.0-only
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools import relations as R
from tools.laws import build_laws, lawindex, lawstruct


class RegistryTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.entry = '00-kapa-start/SKILL.md'
        self.proc = 'workflows/workflow-do/SKILL.md'
        self.leaf = 'content/goal/SKILL.md'
        self.write(R.SCHEMA, (R.ROOT / R.SCHEMA).read_text(encoding='utf-8'))
        self.data(R.GRAPH, [])
        self.data(R.CATALOG, {'collections': []})
        self.data(R.INDEX, {'articles': {}, 'laws': {}, 'standards': {
            'apps@123#300-5.3': {'skill': self.leaf},
        }})
        self.data(R.STALE, {})
        self.write(self.entry, '# 입구\n\n- [절차](../workflows/workflow-do/SKILL.md)\n')
        self.write(self.proc, '# 절차\n\n- [내용](../../content/goal/SKILL.md)\n')
        self.write(self.leaf, '# 내용\n\n- 함께 읽을 스킬:\n  - `workflow-do`\n')
        self.write('content/goal/source.md', '## [300-5.3] 근거\n\n조항 원문이다.\n\n## [300-6] 다음 절\n\n다음 절의 문장.\n')

    def write(self, path, text):
        p = self.root / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding='utf-8')

    def data(self, path, data):
        self.write(path, json.dumps(data, ensure_ascii=False))

    def same_rule(self, *, dst='skill/workflow-do', quote='조항 원문이다.'):
        return R.record('same_rule', 'skill/goal', dst, 'content/goal/source.md',
                        'apps@123#300-5.3', quote, 'confirmed')

    def test_merge_and_deterministic_bytes(self):
        self.data('content/goal/relations.json', [self.same_rule()])
        route = R.record('routes_to', R.ENTRY, 'skill/workflow-do', self.entry, '입구',
                         '- [절차](../workflows/workflow-do/SKILL.md)', 'confirmed')
        route['when'] = '사례가 해당할 때'
        self.data('00-kapa-start/relations.json', [route])
        registry = R.Registry(self.root)
        edges, orphans, dead = registry.build()
        self.assertEqual((registry.errors, orphans, dead), ([], [], []))
        self.assertIn(route, edges)
        self.assertIn(self.same_rule(), edges)
        self.assertEqual(sum(e['status'] == 'candidate' for e in edges), 1)
        self.assertEqual(sum(e['type'] == 'read_with' for e in edges), 1)
        self.assertEqual(R.serialize(edges), R.serialize(reversed(edges)))
        self.assertEqual(R.serialize(edges), R.serialize(R.Registry(self.root).build()[0]))

    def test_missing_endpoint_and_quote_in_other_clause_rejected(self):
        edge = self.same_rule(dst='skill/absent', quote='다음 절의 문장.')
        self.data('content/goal/relations.json', [edge])
        registry = R.Registry(self.root)
        registry.build()
        self.assertTrue(any('missing endpoint' in e for e in registry.errors), registry.errors)
        self.assertTrue(any('missing evidence quote' in e for e in registry.errors), registry.errors)
        self.assertEqual(registry.warnings, [])

    def test_candidate_invalid_evidence_warns(self):
        edge = R.record('routes_to', R.ENTRY, 'skill/absent', self.entry, '입구', '없는 발췌', 'candidate')
        registry = R.Registry(self.root)
        registry.lint(edge)
        self.assertEqual(registry.errors, [])
        self.assertEqual(len(registry.warnings), 2)

    def test_duplicate_and_schema_rejected(self):
        self.data('content/goal/relations.json', [self.same_rule(), self.same_rule()])
        registry = R.Registry(self.root)
        registry.build()
        self.assertTrue(any('duplicate confirmed edge' in e for e in registry.errors), registry.errors)
        self.data('content/goal/relations.json', [dict(self.same_rule(), status='candidate', extra=42)])
        registry = R.Registry(self.root)
        registry.build()
        self.assertTrue(any('expected one of' in e for e in registry.errors), registry.errors)
        self.assertTrue(any('unexpected extra' in e for e in registry.errors), registry.errors)

    def test_reachability_does_not_follow_content_or_incoming(self):
        self.write('content/orphan/SKILL.md', '# 고아\n')
        self.write(self.leaf, '[고아](../orphan/SKILL.md)\n')
        self.write('00-loop-start/SKILL.md', '# 막다른 입구\n[뒤로](../00-kapa-start/SKILL.md)\n')
        # This entrance and the root can see each other, but cannot reach content.
        self.write(self.entry, '# 입구\n[다른 입구](../00-loop-start/SKILL.md)\n'
                   '<!-- BEGIN GENERATED:incoming -->\n[절차](../workflows/workflow-do/SKILL.md)\n'
                   '<!-- END GENERATED:incoming -->\n`[예시](../content/goal/SKILL.md)`\n')
        registry = R.Registry(self.root)
        _, orphans, dead = registry.build()
        self.assertEqual(orphans, ['skill/goal', 'skill/orphan', 'skill/workflow-do'])
        self.assertEqual(dead, ['skill/00-kapa-start', 'skill/00-loop-start'])
        # Restore the genuine route to goal. The link in goal is still not a route.
        self.write(self.entry, '[절차](../workflows/workflow-do/SKILL.md)\n[입구](../00-loop-start/SKILL.md)\n')
        _, orphans, dead = R.Registry(self.root).build()
        self.assertEqual(orphans, ['skill/orphan'])
        self.assertEqual(dead, [])

    def test_cycles_are_typed_and_scoped(self):
        def e(type_, a, b, decision=None):
            edge = R.record(type_, a, b, self.entry, '입구', '# 입구', 'confirmed')
            if decision:
                edge['decision'] = decision
            return edge
        registry = R.Registry(self.root)
        edges, _, _ = registry.build()
        a, b = 'skill/goal', 'skill/workflow-do'
        edges += [e('cites', a, b), e('cites', b, a), e('cited_by', a, b), e('cited_by', b, a),
                  e('read_with', a, b), e('read_with', b, a), e('overrides', a, b, 'A'), e('overrides', b, a, 'B')]
        def check():
            return R.graph_checks(edges, set(registry.skills), set(registry.navigation))[0]
        self.assertEqual(check(), [])
        edges += [e('overrides', b, a, 'A'), e('precedes', a, b), e('precedes', b, a)]
        self.assertEqual([s.split()[0] for s in check()], ['overrides', 'precedes'])
        edges.remove(e('cited_by', a, b))
        self.assertTrue(any('inverse view' in problem for problem in check()))

    def test_b_context_needs_exact_stale_citation_and_right_destination(self):
        block = ('| 「외감법」 → 현행 「주식회사 등의 외부감사에 관한 법률」 | '
                 '제13조 (개정 전 번호 → 현행 제5조) | 실무기준 [300-5.3] | '
                 '[절차](../workflows/workflow-do/SKILL.md) |')
        def check(citation):
            self.write(self.leaf, f'<!-- BEGIN GENERATED:refs -->\n- `{citation}` '
                       '→ [절차](../../workflows/workflow-do/SKILL.md)\n<!-- END GENERATED:refs -->\n')
            registry = R.Registry(self.root)
            registry.cross_context(self.entry, block)
            return registry.errors
        self.assertTrue(check('외감법 제13조 (개정 전 번호 → 현행 제50조)'))
        self.assertFalse(check('외감법 제13조 (개정 전 번호 → 현행 제5조)'))

    def test_stale_number_requires_matching_display_in_same_paragraph(self):
        stale = {('수산업법 시행령', 'annex4'): 'annex10'}
        mention = '「수산업법 시행령」 제69조 별표4에 따른다.'
        for tail in ('\n\n현행 별표 10 참고.', '\n(현행 별표 100 참고.)'):
            self.assertEqual(sum(len(list(R.stale_mentions(p, stale))) for p in R.paragraphs(mention + tail)), 1)
        self.assertEqual(list(R.stale_mentions(mention + '\n(현행 별표 10 참고.)', stale)), [])


class GeneratorRegressionTests(unittest.TestCase):
    def test_f1_steep_slope_act_and_positive_control(self):
        collection = next(c for c in build_laws.CAT['collections'] if c['tier'] == 'C')
        statute = next(d for d in build_laws.load(collection).values() if d['name'] == '급경사지 재해예방에 관한 법률')
        article = {a['key']: a['lines'] for a in statute['articles']}
        self.assertIsNone(build_laws.lca_analogy(article['19']))
        self.assertTrue(build_laws.lca_analogy(article['16']))
        self.assertTrue(build_laws.lca_analogy(['① 토지보상법 제81조에 따른다. 이 경우 같은 조 제2항을 준용한다.']))
        self.assertIsNone(build_laws.lca_analogy(['① 토지보상법 제81조에 따른다.', '② 제1항을 준용한다.']))
        self.assertIsNone(build_laws.lca_analogy(['토지보상법에 따라 재결을 받은 경우에는 「부동산등기법」 제99조를 준용한다.']))

    def test_f2_alias_definition_is_a_citation_not_a_skipped_parenthesis(self):
        name = '주식회사의 외부감사에 관한 법률'
        for definition in ('(이하 "외감법"이라 한다)', '(이하 “외감법”이라 한다)'):
            text = f'「{name}」 {definition} 제13조제3항'
            self.assertEqual(lawstruct.other_law_cites(text)[0], [(name, '13')])
            self.assertEqual(lawindex.find_law_refs(text), [
                (f'「{name}」 제13조 (개정 전 번호 → 현행 제5조)', 'laws/related-provisions/rel-movables-securities-accounting')])
        self.assertEqual(lawstruct.other_law_cites(f'「{name}」 (다른 문맥) 제13조')[0], [])
