# SPDX-License-Identifier: AGPL-3.0-only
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
        self.entry = "00-kapa-start/SKILL.md"
        self.proc = "workflows/workflow-do/SKILL.md"
        self.leaf = "content/goal/SKILL.md"
        self.write(R.SCHEMA, (R.ROOT / R.SCHEMA).read_text(encoding="utf-8"))
        self.data(R.GRAPH, [])
        self.data(R.CATALOG, {"collections": []})
        self.data(
            R.INDEX,
            {
                "articles": {},
                "laws": {},
                "standards": {
                    "apps@123#300-5.3": {"skill": self.leaf},
                },
            },
        )
        self.data(R.STALE, {})
        self.write(
            self.entry, "# 입구\n\n- [절차](../workflows/workflow-do/SKILL.md)\n"
        )
        self.write(self.proc, "# 절차\n\n- [내용](../../content/goal/SKILL.md)\n")
        self.write(self.leaf, "# 내용\n\n- 함께 읽을 스킬:\n  - `workflow-do`\n")
        self.write(
            "content/goal/source.md",
            "## [300-5.3] 근거\n\n조항 원문이다.\n\n## [300-6] 다음 절\n\n다음 절의 문장.\n",
        )

    def write(self, path, text):
        p = self.root / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def data(self, path, data):
        self.write(path, json.dumps(data, ensure_ascii=False))

    def same_rule(self, *, dst="skill/workflow-do", quote="조항 원문이다."):
        return R.record(
            "same_rule",
            "skill/goal",
            dst,
            "content/goal/source.md",
            "apps@123#300-5.3",
            quote,
            "confirmed",
        )

    def test_merge_and_deterministic_bytes(self):
        self.data("content/goal/relations.json", [self.same_rule()])
        route = R.record(
            "routes_to",
            R.ENTRY,
            "skill/workflow-do",
            self.entry,
            "입구",
            "- [절차](../workflows/workflow-do/SKILL.md)",
            "confirmed",
        )
        route["when"] = "사례가 해당할 때"
        route["route_basis"] = dict(
            path=self.proc, clause_id="절차", quote="이 사례의 처리 순서를 확인한다."
        )
        self.write(
            self.proc,
            "# 절차\n\n이 사례의 처리 순서를 확인한다.\n- [내용](../../content/goal/SKILL.md)\n",
        )
        self.data("00-kapa-start/relations.json", [route])
        registry = R.Registry(self.root)
        edges, orphans, dead = registry.build()
        self.assertEqual((registry.errors, orphans, dead), ([], [], []))
        self.assertIn(route, edges)
        self.assertIn(self.same_rule(), edges)
        self.assertEqual(sum(e["status"] == "candidate" for e in edges), 1)
        self.assertEqual(sum(e["type"] == "read_with" for e in edges), 1)
        self.assertEqual(R.serialize(edges), R.serialize(reversed(edges)))
        self.assertEqual(
            R.serialize(edges), R.serialize(R.Registry(self.root).build()[0])
        )

    def test_confirm_routes_from_facets_and_terms_in_owner_sidecar(self):
        for owner, doc in [
            ("workflow-appraisal", "facets.md"),
            ("lookup-clause", "terms.md"),
        ]:
            with self.subTest(doc=doc):
                folder = f"workflows/{owner}"
                source = f"{folder}/{doc}"
                self.write(
                    self.entry,
                    f"# 입구\n[절차](../{folder}/SKILL.md)\n[다른 절차](../{self.proc})\n",
                )
                self.write(f"{folder}/SKILL.md", f"# 새 절차\n[조회]({doc})\n")
                line = "| 조건 | [목적지](../../content/goal/SKILL.md) |"
                self.write(source, f"# 조회표\n## 실제 표제\n{line}\n")
                route = R.record(
                    "routes_to",
                    f"document/{source}",
                    "skill/goal",
                    source,
                    "실제 표제",
                    line,
                    "confirmed",
                )
                route["when"] = "조건이 맞을 때"
                self.data(f"{folder}/relations.json", [route])
                registry = R.Registry(self.root)
                edges, _, _ = registry.build()
                self.assertEqual(registry.errors, [])
                self.assertIn(route, edges)
                (self.root / f"{folder}/relations.json").unlink()
                self.data("00-kapa-start/relations.json", [route])
                registry = R.Registry(self.root)
                registry.build()
                self.assertTrue(
                    any("navigation source must be owned" in e for e in registry.errors)
                )
                (self.root / "00-kapa-start/relations.json").unlink()
                (self.root / f"{folder}/SKILL.md").unlink()

    def test_facets_owner_backreference_is_not_a_route(self):
        folder = "appraisal-practice-standards/workflows/workflow-appraisal"
        workflow = "skill/workflow-appraisal"
        doc = f"document/{folder}/facets.md"
        self.write(
            self.entry,
            f"# 입구\n[절차](../{folder}/SKILL.md)\n[다른 절차](../{self.proc})\n",
        )
        self.write(f"{folder}/SKILL.md", "# 절차\n[조회](facets.md)\n")
        self.write(
            f"{folder}/facets.md",
            "# 조회표\n> [절차](SKILL.md)의 조회표다.\n\n"
            "## 물건\n[내용](../../../content/goal/SKILL.md)\n",
        )
        registry = R.Registry(self.root)
        edges, orphans, dead = registry.build()
        self.assertEqual((registry.errors, orphans, dead), ([], [], []))
        routes = {(e["from"], e["to"]) for e in edges if e["type"] == "routes_to"}
        self.assertNotIn((doc, workflow), routes)
        self.assertIn((workflow, doc), routes)
        self.assertIn((doc, "skill/goal"), routes)

    def test_confirm_route_rejects_missing_guard_bad_heading_and_unrelated_quote(self):
        self.write(
            self.entry,
            "---\nname: 00-kapa-start\n---\n# 입구\n\n무관한 문장\n\n"
            "- [절차](../workflows/workflow-do/SKILL.md)\n## 다른 표제\n\n끝\n",
        )
        sidecar = "00-kapa-start/relations.json"
        route = R.record(
            "routes_to",
            R.ENTRY,
            "skill/workflow-do",
            self.entry,
            "없는 표제",
            "name: 00-kapa-start",
            "confirmed",
        )
        self.data(sidecar, [route])
        registry = R.Registry(self.root)
        registry.build()
        self.assertTrue(any("requires when" in e for e in registry.errors))
        self.assertTrue(any("under a real heading" in e for e in registry.errors))
        route["when"] = "해당할 때"
        for anchor, quote in [
            ("입구", "무관한 문장"),
            ("다른 표제", "[절차](../workflows/workflow-do/SKILL.md)"),
        ]:
            route["evidence"].update(clause_id=anchor, quote=quote)
            self.data(sidecar, [route])
            registry = R.Registry(self.root)
            registry.build()
            self.assertTrue(any("under a real heading" in e for e in registry.errors))

    def test_route_basis_required_only_for_confirmed_routes_without_original(self):
        edge = R.record(
            "routes_to",
            R.ENTRY,
            "skill/workflow-do",
            self.entry,
            "입구",
            "[절차](../workflows/workflow-do/SKILL.md)",
            "confirmed",
        )
        edge["when"] = "사례가 해당할 때"
        registry = R.Registry(self.root)
        registry.lint(edge)
        self.assertIn("requires route_basis", registry.errors[0])
        edge["route_basis"] = dict(path=self.proc, clause_id="절차", quote="사용 범위")
        self.write("workflows/workflow-do/source.md", "# 원문\n")
        for inappropriate in (
            edge,
            dict(edge, status="candidate"),
            dict(self.same_rule(), route_basis=edge["route_basis"]),
        ):
            with self.subTest(inappropriate=inappropriate):
                registry = R.Registry(self.root)
                registry.lint(inappropriate)
                self.assertTrue(
                    any(
                        "route_basis allowed only" in error for error in registry.errors
                    )
                )
        edge.pop("route_basis")
        registry = R.Registry(self.root)
        registry.lint(edge)
        self.assertEqual(registry.errors, [])

    def test_destination_basis_must_be_owned_unique_and_in_prose(self):
        edge = R.record(
            "routes_to",
            R.ENTRY,
            "skill/workflow-do",
            self.entry,
            "입구",
            "[절차](../workflows/workflow-do/SKILL.md)",
            "confirmed",
        )
        quote = "이 사례에서 절차를 확인한다."
        edge["when"] = "사례가 해당할 때"
        edge["route_basis"] = dict(path=self.proc, clause_id="언제 읽나", quote=quote)
        for body in (
            f"---\nname: x\n## 언제 읽나\n{quote}\n---\n",
            f"## 언제 읽나\n## 다른 절\n{quote}",
            f"## 언제 읽나\n### 하위 절\n{quote}",
            f"## 언제 읽나\n{quote}\n## 언제 읽나 ##\n다른 설명",
            f"## 언제 읽나\n<!-- BEGIN GENERATED:topics -->\n{quote}\n<!-- END GENERATED:topics -->",
            f"## 언제 읽나\n<!--\n{quote}\n-->",
            f"## 언제 읽나\n```text\n{quote}\n```",
            f"## 언제 읽나\n- ~~~text\n  {quote}\n  ~~~",
            f"## 언제 읽나\n    {quote}",
            f"## 언제 읽나\n예: `{quote}`",
            f"## 언제 읽나\n<pre>\n{quote}\n</pre>",
            f"## 언제 읽나\n### {quote}",
        ):
            with self.subTest(body=body):
                self.write(self.proc, body)
                registry = R.Registry(self.root)
                registry.lint(edge)
                self.assertIn("unique heading", registry.errors[0])
        self.write(self.proc, f"# 절차\n\n{quote}\n## 다른 절\n다른 설명")
        edge["route_basis"]["clause_id"] = "절차"
        registry = R.Registry(self.root)
        registry.lint(edge)
        self.assertEqual(registry.errors, [])
        for reference, allowed in (
            ("workflow-do", True),
            ("workflows/workflow-appraisal/facets.md", True),
            ("facets.md", False),
            (" workflow-do ", False),
            ("grep -rn x", False),
        ):
            with self.subTest(reference=reference):
                self.write("workflows/workflow-appraisal/SKILL.md", "# 소유 절차\n")
                self.write("workflows/workflow-appraisal/facets.md", "# 분류표\n")
                mixed = f"사용 방법은 `{reference}`를 참조한다."
                self.write(self.proc, f"# 절차\n{mixed}\n")
                registry = R.Registry(self.root)
                amended = dict(edge, route_basis=dict(edge["route_basis"], quote=mixed))
                registry.lint(amended)
                if allowed:
                    self.assertEqual(registry.errors, [])
                else:
                    self.assertIn(
                        "exact registered skill name or document path",
                        registry.errors[0],
                    )
        for path in (
            self.entry,
            "https://example.invalid/SKILL.md",
            "C:/outside/SKILL.md",
            f"../{self.proc}",
            f"./{self.proc}",
            "workflows/workflow-do/source.md",
        ):
            with self.subTest(path=path):
                registry = R.Registry(self.root)
                registry.lint(
                    dict(edge, route_basis=dict(edge["route_basis"], path=path))
                )
                self.assertIn(
                    "expected registered destination basis path", registry.errors[0]
                )

    def test_lookup_basis_must_be_independent_and_link_its_own_table(self):
        path = "workflows/workflow-appraisal/SKILL.md"
        table = "workflows/workflow-appraisal/facets.md"
        dst = f"document/{table}"
        link = f"[조회](../{table})"
        self.write(self.entry, f"# 입구\nF1–F3을 찾을 때 {link}\n")
        self.write(table, "# 분류표\nF1–F3만 검색한다.\n")
        good = "F1–F3 값으로 [표](facets.md)를 찾는다."
        edge = R.record(
            "routes_to", R.ENTRY, dst, self.entry, "입구", link, "confirmed"
        )
        edge["when"] = "F1–F3 값을 찾을 때"
        for line, quote, error in (
            (good, good, None),
            (good, "F1–F3 값으로", "link to the registered lookup table"),
            (
                "F1–F3 값으로 [표](terms.md)를 찾는다.",
                "[표](terms.md)",
                "link to the registered lookup table",
            ),
            (
                "F1–F3 값으로 `[표](facets.md)`라는 예시를 쓴다.",
                "[표](facets.md)",
                "unique heading",
            ),
            (
                "F1–F3에서 \\[표](facets.md)라고 쓴다.",
                "[표](facets.md)라고 쓴다.",
                "link to the registered lookup table",
            ),
            (
                r"\[표](facets.md)라고 쓴다. 실제로는 [표](facets.md) 참조.",
                "[표](facets.md)라고 쓴다.",
                "link to the registered lookup table",
            ),
        ):
            with self.subTest(line=line, quote=quote):
                self.write(path, f"# 절차\n{line}\n")
                registry = R.Registry(self.root)
                edge["route_basis"] = dict(path=path, clause_id="절차", quote=quote)
                registry.lint(edge)
                if error:
                    self.assertIn(error, registry.errors[0])
                else:
                    self.assertEqual(registry.errors, [])
        self.write(path, f"# 절차\n{good}\n")
        edge.update(
            R.record(
                "routes_to",
                "skill/workflow-appraisal",
                dst,
                path,
                "절차",
                good,
                "confirmed",
            )
        )
        edge["route_basis"] = dict(path=path, clause_id="절차", quote=good)
        registry = R.Registry(self.root)
        registry.lint(edge)
        self.assertIn("different documents", registry.errors[0])
        edge["route_basis"] = dict(
            path=table, clause_id="분류표", quote="F1–F3만 검색한다."
        )
        registry = R.Registry(self.root)
        registry.lint(edge)
        self.assertIn("expected registered destination basis path", registry.errors[0])

    def test_confirmed_route_quote_names_its_destination_not_a_neighbor(self):
        folder = "workflows/workflow-appraisal"
        source = f"{folder}/facets.md"
        first = "[asset-vehicle](../../content/asset-vehicle/SKILL.md)"
        second = "[asset-aircraft](../../content/asset-aircraft/SKILL.md)"
        row = f"| 물건 | {first} / {second} |"
        self.write(f"{folder}/SKILL.md", "# 절차\n[조회](facets.md)\n")
        self.write(source, f"# 조회표\n## 물건\n{row}\n")
        for name in ("asset-vehicle", "asset-aircraft"):
            self.write(f"content/{name}/SKILL.md", f"# {name}\n")
        self.write("content/asset-aircraft/source.md", "# 원문\n")
        for quote, valid in [
            (first, False),
            ("물건", False),
            (second, True),
            (row, True),
        ]:
            with self.subTest(quote=quote):
                registry = R.Registry(self.root)
                edge = R.record(
                    "routes_to",
                    f"document/{source}",
                    "skill/asset-aircraft",
                    source,
                    "물건",
                    quote,
                    "confirmed",
                )
                edge["when"] = "항공기인 경우"
                registry.lint(edge)
                self.assertEqual(not registry.errors, valid, registry.errors)

    def test_missing_endpoint_and_quote_in_other_clause_rejected(self):
        edge = self.same_rule(dst="skill/absent", quote="다음 절의 문장.")
        self.data("content/goal/relations.json", [edge])
        registry = R.Registry(self.root)
        registry.build()
        self.assertTrue(
            any("missing endpoint" in e for e in registry.errors), registry.errors
        )
        self.assertTrue(
            any("missing evidence quote" in e for e in registry.errors), registry.errors
        )
        self.assertEqual(registry.warnings, [])

    def test_candidate_invalid_evidence_warns(self):
        edge = R.record(
            "routes_to",
            R.ENTRY,
            "skill/absent",
            self.entry,
            "입구",
            "없는 발췌",
            "candidate",
        )
        registry = R.Registry(self.root)
        registry.lint(edge)
        self.assertEqual(registry.errors, [])
        self.assertEqual(len(registry.warnings), 2)

    def test_duplicate_and_schema_rejected(self):
        self.data("content/goal/relations.json", [self.same_rule(), self.same_rule()])
        registry = R.Registry(self.root)
        registry.build()
        self.assertTrue(
            any("duplicate confirmed edge" in e for e in registry.errors),
            registry.errors,
        )
        self.data(
            "content/goal/relations.json",
            [dict(self.same_rule(), status="candidate", extra=42)],
        )
        registry = R.Registry(self.root)
        registry.build()
        self.assertTrue(
            any("expected one of" in e for e in registry.errors), registry.errors
        )
        self.assertTrue(
            any("unexpected extra" in e for e in registry.errors), registry.errors
        )

    def test_reachability_does_not_follow_content_or_incoming(self):
        self.write("content/orphan/SKILL.md", "# 고아\n")
        self.write(self.leaf, "[고아](../orphan/SKILL.md)\n")
        self.write(
            "00-loop-start/SKILL.md",
            "# 막다른 입구\n[뒤로](../00-kapa-start/SKILL.md)\n",
        )
        # This entrance and the root can see each other, but cannot reach content.
        self.write(
            self.entry,
            "# 입구\n[다른 입구](../00-loop-start/SKILL.md)\n"
            "<!-- BEGIN GENERATED:incoming -->\n[절차](../workflows/workflow-do/SKILL.md)\n"
            "<!-- END GENERATED:incoming -->\n`[예시](../content/goal/SKILL.md)`\n",
        )
        registry = R.Registry(self.root)
        _, orphans, dead = registry.build()
        self.assertEqual(orphans, ["skill/goal", "skill/orphan", "skill/workflow-do"])
        self.assertEqual(dead, ["skill/00-kapa-start", "skill/00-loop-start"])
        # Restore the genuine route to goal. The link in goal is still not a route.
        self.write(
            self.entry,
            "[절차](../workflows/workflow-do/SKILL.md)\n[입구](../00-loop-start/SKILL.md)\n",
        )
        _, orphans, dead = R.Registry(self.root).build()
        self.assertEqual(orphans, ["skill/orphan"])
        self.assertEqual(dead, [])

    def test_cycles_are_typed_and_scoped(self):
        def e(type_, a, b, decision=None):
            edge = R.record(type_, a, b, self.entry, "입구", "# 입구", "confirmed")
            if decision:
                edge["decision"] = decision
            return edge

        registry = R.Registry(self.root)
        edges, _, _ = registry.build()
        a, b = "skill/goal", "skill/workflow-do"
        edges += [
            e("cites", a, b),
            e("cites", b, a),
            e("cited_by", a, b),
            e("cited_by", b, a),
            e("read_with", a, b),
            e("read_with", b, a),
            e("overrides", a, b, "A"),
            e("overrides", b, a, "B"),
        ]

        def check():
            return R.graph_checks(
                edges, set(registry.skills), set(registry.navigation)
            )[0]

        self.assertEqual(check(), [])
        edges += [e("overrides", b, a, "A"), e("precedes", a, b), e("precedes", b, a)]
        self.assertEqual([s.split()[0] for s in check()], ["overrides", "precedes"])
        edges.remove(e("cited_by", a, b))
        self.assertTrue(any("inverse view" in problem for problem in check()))

    def test_b_context_needs_exact_stale_citation_and_right_destination(self):
        block = (
            "| 「외감법」 → 현행 「주식회사 등의 외부감사에 관한 법률」 | "
            "제13조 (개정 전 번호 → 현행 제5조) | 실무기준 [300-5.3] | "
            "[절차](../workflows/workflow-do/SKILL.md) |"
        )

        def check(citation):
            self.write(
                self.leaf,
                f"<!-- BEGIN GENERATED:refs -->\n- `{citation}` "
                "→ [절차](../../workflows/workflow-do/SKILL.md)\n<!-- END GENERATED:refs -->\n",
            )
            registry = R.Registry(self.root)
            registry.cross_context(self.entry, block)
            return registry.errors

        self.assertTrue(check("외감법 제13조 (개정 전 번호 → 현행 제50조)"))
        self.assertFalse(check("외감법 제13조 (개정 전 번호 → 현행 제5조)"))

    def test_stale_number_checks_immediate_child_and_same_law(self):
        stale = {("도시 및 주거환경정비법", "a38"): "a63"}
        parent = "- 도정법 제38조를 인용한다."

        def check(text):
            return [
                m
                for paragraph, child in R.paragraph_contexts(text)
                for m in R.stale_mentions(paragraph, stale, child)
            ]

        self.assertEqual(check(parent + "\n  - 저장소 수록 판본에서는 제63조이다."), [])
        self.assertEqual(
            check(parent + " 저장소 수록 판본에서는 도정법 제63조이다."), []
        )
        self.assertTrue(check(parent + "\n- 현행 제63조이다."))
        self.assertTrue(check(parent + "\n  - 다른 설명.\n  - 현행 제63조이다."))
        self.assertTrue(check(parent + "\n  - 현행 토지보상법 제63조이다."))
        self.assertTrue(check("- [ ] 확인한다(도정법 제38조에 따라 처리해야 한다)."))

    def test_stale_number_in_parenthetical_formula_is_not_exempt(self):
        stale = {("수산업법 시행령", "annex4"): "annex10"}
        text = "- [ ] 어업권 손실평가는 다음 표의 산출식을 적용했는지 확인한다(수산업법 시행령 별표 4)."
        self.assertEqual(
            list(R.stale_mentions(text, stale)),
            [("수산업법 시행령", "annex4", "annex10")],
        )
        self.assertEqual(
            list(
                R.stale_mentions(
                    text + " 현행 수산업법 시행령 별표 10을 참조한다.", stale
                )
            ),
            [],
        )
        self.assertEqual(
            list(
                R.stale_mentions(
                    text, stale, "  - 현행 수산업법 시행령 별표 10에 대응한다."
                )
            ),
            [],
        )

    def test_stale_number_requires_matching_display_in_same_paragraph(self):
        stale = {("수산업법 시행령", "annex4"): "annex10"}
        mention = "「수산업법 시행령」 제69조 별표4에 따른다."
        for tail in ("\n\n현행 별표 10 참고.", "\n(현행 별표 100 참고.)"):
            self.assertEqual(
                sum(
                    len(list(R.stale_mentions(p, stale)))
                    for p in R.paragraphs(mention + tail)
                ),
                1,
            )
        self.assertEqual(
            list(R.stale_mentions(mention + "\n(현행 별표 10 참고.)", stale)), []
        )


class RouteBoundaryRegressionTests(unittest.TestCase):
    def test_real_lookup_example_line_cannot_be_destination_basis(self):
        registry = R.Registry(R.ROOT)
        dst = "skill/lookup-clause"
        path = registry.skills[dst]
        line = next(
            line
            for line in registry.text(path).splitlines()
            if line.lstrip().startswith("- 예: `grep -rn")
        )
        basis = dict(path=path, clause_id="절차", quote=line)
        with self.assertRaisesRegex(ValueError, "body text under a unique heading"):
            registry.check_route_basis(basis, path, registry.skills[R.ENTRY], dst)
        basis["quote"] = line.split("예: ", 1)[1]
        with self.assertRaisesRegex(ValueError, "body text under a unique heading"):
            registry.check_route_basis(basis, path, registry.skills[R.ENTRY], dst)

    def test_eight_reference_cases_preserve_reviewed_guards(self):
        # Guard text is not executable. Pin the reviewed condition/status so that the
        # listed counterexamples require a deliberate review, not a new lint heuristic.
        registry = R.Registry(R.ROOT)
        table = {
            Path(path).name: node
            for node, path in registry.navigation.items()
            if node.startswith("document/")
        }
        edges = {
            (e["from"], e["to"]): e
            for e in registry.build()[0]
            if e["type"] == "routes_to"
        }
        cases = (
            ("00-laws-start", "00-rel-start", "인용하지 않은 타 법령 조항", None),
            (
                "00-kapa-start",
                "00-pwa-start",
                "도로법상 도로 점용허가 일반",
                "도로법 등 C층 개별 공익사업 근거법에서 출발해 수용·보상에 관련된 토지보상법 연결 조항을 법률별로 찾을 때",
            ),
            (
                "workflow-engagement-check",
                "workflow-appraisal",
                "수임 전, 수임 가능성만 질의",
                "수임 판단을 마쳐 수임하기로 결정하고 의뢰를 처리하는 평가 수행으로 넘어갈 때",
            ),
            (
                "00-practice-standards-start",
                "lookup-clause",
                "평가서 전체 심사, 또는 색인에 없음으로 조회를 배제",
                "실무기준 조항·개념·평가 방법·근거를 찾는 질의나 시험 문제를 처리할 때(색인 조회, 미등재 시 원문 검색, 필요한 인용 추적 포함)",
            ),
            (
                "workflow-report-review",
                "facets.md",
                "F4만 조회",
                "작성된 평가서에 적용할 특칙·물건 스킬을 F1 손실보상·F2 목적·F3 대상물건으로 고를 때",
            ),
            ("lookup-clause", "terms.md", "색인에 없음을 조항 부재로 간주", None),
            (
                "00-pwa-start",
                "skill-reading-rules",
                "판본 확인 없이 주제 색인만 읽음",
                "공익사업 근거법의 수집 판본과 사건 당시 판본이 다를 수 있어 판본 확인 방법을 볼 때",
            ),
            (
                "00-kapa-start",
                "skill-update-maintenance",
                "갱신 지시 없음",
                "사용자가 실무기준 또는 관계법령 개정에 따른 스킬 갱신을 명시적으로 지시했을 때",
            ),
        )
        for src, dst, negative, guard in cases:
            with self.subTest(src=src, dst=dst, negative=negative):
                edge = edges[f"skill/{src}", table.get(dst, f"skill/{dst}")]
                if guard is None:
                    self.assertEqual(edge["status"], "candidate")
                    self.assertNotIn("route_basis", edge)
                else:
                    self.assertEqual(edge["status"], "confirmed")
                    self.assertEqual(edge["when"], guard)
                    self.assertIn("route_basis", edge)


class GeneratorRegressionTests(unittest.TestCase):
    def test_f1_steep_slope_act_and_positive_control(self):
        collection = next(c for c in build_laws.CAT["collections"] if c["tier"] == "C")
        statute = next(
            d
            for d in build_laws.load(collection).values()
            if d["name"] == "급경사지 재해예방에 관한 법률"
        )
        article = {a["key"]: a["lines"] for a in statute["articles"]}
        self.assertIsNone(build_laws.lca_analogy(article["19"]))
        self.assertTrue(build_laws.lca_analogy(article["16"]))
        self.assertTrue(
            build_laws.lca_analogy(
                ["① 토지보상법 제81조에 따른다. 이 경우 같은 조 제2항을 준용한다."]
            )
        )
        self.assertIsNone(
            build_laws.lca_analogy(
                ["① 토지보상법 제81조에 따른다.", "② 제1항을 준용한다."]
            )
        )
        self.assertIsNone(
            build_laws.lca_analogy(
                [
                    "토지보상법에 따라 재결을 받은 경우에는 「부동산등기법」 제99조를 준용한다."
                ]
            )
        )

    def test_f1_object_negative_decree_and_defined_alias(self):
        name = "공익사업을 위한 토지 등의 취득 및 보상에 관한 법률"
        for text in (
            "토지보상법에 따른 보상에는 이 법 제5조를 준용한다.",
            f"「{name}」 시행령을 준용한다.",
            f"「{name} 시행령」을 준용한다.",
            "토지보상법을 준용하지 아니한다.",
            "토지보상법을 준용하지 않는다.",
            "토지보상법을 준용하여서는 아니 된다.",
            "토지보상법을 준용하여서는 안 된다.",
            "토지보상법을 준용할 수 없다.",
        ):
            with self.subTest(text=text):
                self.assertIsNone(build_laws.lca_analogy([text]))
        defined = f"① 「{name}」(이하 “공익사업법”이라 한다)에 따른다."
        self.assertIsNone(build_laws.lca_analogy(["공익사업법을 준용한다."]))
        self.assertEqual(
            build_laws.lca_analogy(
                [defined, "② 그 밖의 경우에는 공익사업법을 준용한다."]
            ),
            "공익사업법을 준용한다",
        )

    def test_f2_same_act_uses_subsequent_statute_mention_or_abstains(self):
        cites = lawstruct.other_law_cites
        self.assertEqual(
            cites(
                '「도로법」(이하 "법"이라 한다) 제5조와 「하천법」에 따른 시설에는 같은 법 제7조를 적용한다'
            )[0],
            [("도로법", "5"), ("하천법", "7")],
        )
        for join in (" 및 ", " 또는 ", "이나 ", "나 ", "·", ", ", "을 확인하거나 "):
            with self.subTest(join=join):
                text = f"「도로법」{join}「하천법」 중 해당 법률을 선택하여 같은 법 제7조를 적용한다."
                self.assertEqual(cites(text)[0], [])
                self.assertNotIn("제7조", cites(text)[1])
        self.assertEqual(
            cites(
                "「도로법」에 따른다. 「하천법」에 따른 시설은 같은 법 제7조를 적용한다."
            )[0],
            [("하천법", "7")],
        )
        text = (
            "「도로법」(이하 “도로법”이라 한다) 제5조, 「하천법」 (이하 “하천법”이라 한다) 제6조, "
            "같은 법 제7조 및 「건축법」 제9조"
        )
        self.assertEqual(
            cites(text)[0],
            [("도로법", "5"), ("하천법", "6"), ("하천법", "7"), ("건축법", "9")],
        )

    def test_f2_alias_definition_is_a_citation_not_a_skipped_parenthesis(self):
        name = "주식회사의 외부감사에 관한 법률"
        for definition in ('(이하 "외감법"이라 한다)', "(이하 “외감법”이라 한다)"):
            text = f"「{name}」 {definition} 제13조제3항"
            self.assertEqual(lawstruct.other_law_cites(text)[0], [(name, "13")])
            self.assertEqual(
                lawindex.find_law_refs(text),
                [
                    (
                        f"「{name}」 제13조 (개정 전 번호 → 현행 제5조)",
                        "laws/related-provisions/rel-movables-securities-accounting",
                    )
                ],
            )
        self.assertEqual(
            lawstruct.other_law_cites(f"「{name}」 (다른 문맥) 제13조")[0], []
        )
