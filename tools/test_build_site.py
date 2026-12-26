# SPDX-License-Identifier: AGPL-3.0-only
"""Small offline fixtures for the site staging contract."""

import contextlib
import io
import json
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch

from tools import build_site as site
from tools import graph, site_hooks, validate
from types import SimpleNamespace

import markdown
import yaml
from mkdocs.utils.meta import get_data


class SiteTests(unittest.TestCase):
    def test_skills_navigation(self):
        template = (site.ROOT / "site-overrides/navigation.html").read_text("utf8")
        labels = [">스킬 목록</a>", ">실무자 가이드</a>", ">허브 홈</a>"]
        positions = [template.index(label) for label in labels]
        self.assertEqual(positions, sorted(positions))
        self.assertIn('<a href="https://kapanet-dev.github.io/">허브 홈</a>', template)

    def test_front_matter_yaml(self):
        valid = [
            "---\ntitle:\tGuide\n---\nBody\n",
            "--- \t\ntitle: 안내 # comment\n... \t\nBody\n",
            "---\ndescription: |\n  첫 줄\n  둘째 줄\n---  \nBody\n",
        ]
        for text in valid:
            with self.subTest(text=text):
                expected = get_data(text)
                for variant in (text, "﻿" + text):
                    result = site.normalize_front_matter(variant, "test.md")
                    self.assertEqual(result, text)
                    self.assertEqual(get_data(result), expected)
        for value in ["영: 토지 보상", "[별표 1] 기준"]:
            text = "---\nname: demo\ndescription: " + value + "\n---\n본문\n"
            result = site.normalize_front_matter(text, "test.md")
            self.assertEqual(
                get_data(result), ("본문\n", {"name": "demo", "description": value})
            )
        text = "---\ndescription: first\n  second\n# comment\nannex: [별표 1] 기준\n---\nBody\n"
        result = site.normalize_front_matter(text, "test.md")
        self.assertEqual(
            get_data(result),
            ("Body\n", {"description": "first second", "annex": "[별표 1] 기준"}),
        )
        with self.assertRaisesRegex(ValueError, "bad.md"):
            site.normalize_front_matter(
                "---\nname: bad\ndescription: [invalid\n  more: x\n---\n본문", "bad.md"
            )
        # An invalid value outside the legacy plain-text fields is not ours to repair.
        foreign = "---\nname: x\ntitle: [Annex 1] Criteria\n---\nBody\n"
        self.assertEqual(site.normalize_front_matter(foreign, "x.md"), foreign)

    def test_thematic_break_is_body(self):
        text = "--- \t\n\n# Guide\n"
        result = site.normalize_front_matter(text, "guide.md")
        self.assertEqual(result, text)
        # A leading rule followed by a Setext heading is body text for MkDocs, not broken metadata.
        setext = "---\n\nRevision history\n---\n\nFirst edition.\n"
        self.assertEqual(site.normalize_front_matter(setext, "history.md"), setext)
        for heading in [
            "---\n\nAnnex: [1] Valuation criteria\n---\n\nFirst edition.\n",
            "---\nScope: Land compensation\n\nAnnex: [1] Valuation criteria\n---\n\nFirst edition.\n",
            "---\nScope: Land compensation\nAnnex: [1] Valuation criteria\n---\n\nFirst edition.\n",
            "---\nAnnex: [1] Valuation criteria\n---\n\nFirst edition.\n",
        ]:
            self.assertEqual(site.normalize_front_matter(heading, "annex.md"), heading)

    def test_repair_quotes_only_invalid_values(self):
        text = "---\nannex: [Annex 1] Criteria\nedit_uri: null\npdf_flseq: 144249475\n---\nBody\n"
        _, meta = get_data(site.normalize_front_matter(text, "annex.md"))
        self.assertEqual(
            meta,
            {"annex": "[Annex 1] Criteria", "edit_uri": None, "pdf_flseq": 144249475},
        )

    def test_valid_yaml_preserved(self):
        for text in [
            "---\n{}\n---\nBody\n",
            "---\npdf_flseq: 16319785\n---\nBody\n",
            '---\ntitle: "\\\\u0061"\n---\nBody\n',
        ]:
            self.assertEqual(site.normalize_front_matter(text, "x.md"), text)
        text = "---\npdf_flseq: 16319785\n---\nBody\n"
        self.assertIsInstance(
            get_data(site.normalize_front_matter(text, "x.md"))[1]["pdf_flseq"], int
        )

    def test_block_scalar_and_body_link(self):
        text = "---\ndescription: |\n  ```\n  code\n  ```\n---\n[home](README.md)\n"
        pages = {Path("x.md"): Path("x.md"), Path("README.md"): Path("overview.md")}
        broken = []
        normalized = site.normalize_front_matter(text, "x.md")
        self.assertEqual(normalized, text)
        result = site.rewrite_links(
            normalized, Path("x.md"), Path("."), pages, set(), broken
        )
        self.assertIn("[home](overview.md)", result)
        self.assertFalse(broken)

    def test_tracked_metadata_preserved(self):
        root = site.ROOT
        tracked = site.tracked_files(root)
        markdown = [
            p
            for p in tracked
            if p.suffix.lower() == ".md"
            and not any(part.startswith(".") for part in p.parts)
        ]
        pages = {
            p: p.with_name("overview.md") if p.name == "README.md" else p
            for p in markdown
        }
        for p in markdown:
            for directory in p.parents:
                readme = directory / "README.md"
                pages[directory] = (
                    pages[readme] if readme in pages else directory / "index.md"
                )
        repaired = 0
        for p in markdown:
            original = (root / p).read_text(encoding="utf-8-sig")
            match = site.YAML_RE.match(original)
            normalized = site.normalize_front_matter(original, p.as_posix())
            staged = site.rewrite_links(normalized, p, root, pages, tracked, [])
            if not match:
                continue
            try:
                parsed = yaml.load(match[1], Loader=site.SafeLoader)
            except yaml.YAMLError:
                parsed = None
            if isinstance(parsed, dict):
                self.assertEqual(get_data(staged)[1], get_data(original)[1], str(p))
            else:
                repaired += 1
                meta = get_data(staged)[1]
                pdf = re.search(r"^pdf_flseq:[ \t]+(\d+)[ \t]*$", match[1], re.M)
                if pdf:
                    self.assertEqual(meta["pdf_flseq"], int(pdf[1]), str(p))
                    self.assertIsInstance(meta["pdf_flseq"], int, str(p))
                for key, value in re.findall(
                    r"^(description|annex):[ \t]+(.*)$", match[1], re.M
                ):
                    self.assertEqual(meta[key], value.strip(), str(p))
        self.assertEqual(repaired, 112)

    def test_repeated_page_paths(self):
        errors = []
        pages = {Path("guide.md"): Path("index.md")}
        text = "[a](guide.md?q=1#가) [b](<guide.md#나>) [c](x.md) [d](x.md)"
        with patch.object(site, "relative", wraps=site.relative) as relative:
            result = site.rewrite_links(
                text, Path("a.md"), site.ROOT, pages, set(), errors
            )
        relative.assert_called_once()
        self.assertEqual(result, text.replace("guide.md", "index.md"))
        self.assertEqual(len(errors), 2)

    def test_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "tool.py").write_text("# code", encoding="utf-8")
            pages = {
                Path("a/SKILL.md"): Path("a/SKILL.md"),
                Path("README.md"): Path("overview.md"),
                Path("b"): Path("b/index.md"),
            }
            errors = []
            text = (
                "[home](../README.md#title) [dir](../b/)\n"
                '[ref]: ../README.md "Title"\n'
                '<a href="../README.md">home</a>\n\n'
                "[tool](../tool.py) [web](https://example.org/a)\n"
                "`[example](missing.md)`\n```md\n[x](missing.md)\n```\n"
            )
            result = site.rewrite_links(
                text, Path("a/SKILL.md"), root, pages, {Path("tool.py")}, errors
            )
            self.assertFalse(errors)
            self.assertIn("../overview.md#title", result)
            self.assertIn("../b/index.md", result)
            self.assertIn('[ref]: ../overview.md "Title"', result)
            self.assertIn('href="../overview.md"', result)
            self.assertIn(site.REPO + "/blob/main/tool.py", result)
            self.assertIn("`[example](missing.md)`", result)

    def test_disposable_skill_copies_are_excluded(self):
        self.assertIn(".site-src", graph.SKIP)
        self.assertIn(".site-src", validate.SKIP)
        self.assertIn("site", validate.BUILD_DIRS)

    def test_edit_links(self):
        config = {"repo_url": site.REPO}
        page = SimpleNamespace(meta={"edit_uri": "README.md"}, edit_url="incorrect")
        site_hooks.on_page_context({}, page, config, None)
        self.assertEqual(page.edit_url, site.REPO + "/edit/main/README.md")
        page.meta["edit_uri"] = ""
        site_hooks.on_page_context({}, page, config, None)
        self.assertIsNone(page.edit_url)

    def test_broken_links(self):
        errors = []
        site.rewrite_links(
            "[bad](missing.md) [escape](../../outside.md)",
            Path("a/SKILL.md"),
            Path("."),
            {},
            set(),
            errors,
        )
        self.assertEqual(len(errors), 2)
        self.assertIn("missing target", errors[0])
        self.assertIn("outside repository", errors[1])

    def test_skill_display_names_and_legacy_category_anchor(self):
        topic = Path("laws/example/topic/SKILL.md")
        rules = Path("rules/read/SKILL.md")
        standard = Path("appraisal-practice-standards/assets/land/SKILL.md")
        documents = {
            topic: "# topic\n\n> 손실보상의 원칙 — 세부 설명\n",
            rules: "# read — 읽기 규칙\n",
            standard: "# land\n",
            Path(
                "appraisal-practice-standards/README.md"
            ): "| [610-1] | 토지의 감정평가 | [land](assets/land/SKILL.md) |\n",
        }
        skills = site.skill_index(
            [topic, rules, standard], documents, {"example": "예시법"}
        )
        self.assertIn(
            "[손실보상의 원칙](laws/example/topic/SKILL.md) · `topic`", skills
        )
        self.assertIn("[읽기 규칙](rules/read/SKILL.md) · `read`", skills)
        self.assertIn(
            "[토지의 감정평가](appraisal-practice-standards/assets/land/SKILL.md) · `land`",
            skills,
        )
        rendered = markdown.markdown(skills, extensions=["toc", "attr_list"])
        self.assertIn('<h2 id="lawsexample">관계법령 · 예시법</h2>', rendered)

    def test_law_index_collapses_groups_and_sorts_naturally(self):
        def article(title, deleted=False):
            return {
                "title": title,
                "deleted": deleted,
                "skill": "laws/example/topic/SKILL.md",
            }

        index = site.law_index(
            {
                "laws": {
                    "1": {
                        "name": "가법",
                        "collection": "example",
                        "current": {"lsiSeq": "99", "efYd": "20260101"},
                    },
                    "2": {
                        "name": "나법",
                        "collection": "example",
                        "current": {"lsiSeq": "98", "efYd": "20260102"},
                    },
                },
                "articles": {
                    "law/1@99#a10": article("절차"),
                    "law/1@99#a2-10": article("신청"),
                    "law/1@99#a2": article("정의"),
                    "law/1@99#a2-2": article("예외", True),
                    "law/1@99#a1": article("목적"),
                    "law/2@98#a3": article("별도 규정"),
                    "law/1@90#a100": article("이전 판본"),
                },
                "standards": {
                    "apps@9#100": {"title": "총칙", "skill": "standard/SKILL.md"}
                },
            }
        )
        self.assertIn("lsiSeq=99", index)
        self.assertIn("시행일: 20260101", index)
        self.assertNotIn("이전 판본", index)
        self.assertEqual(
            re.findall(r"- \[(제[^\]]+)\]", index),
            [
                "제1조 목적",
                "제2조 정의",
                "제2조의2 예외 (삭제)",
                "제2조의10 신청",
                "제10조 절차",
                "제3조 별도 규정",
            ],
        )
        rendered = markdown.markdown(index, extensions=["toc", "md_in_html"])
        self.assertIn('<h2 id="_2">가법</h2>', rendered)
        first_law, second_law, standards = rendered.split("<details>")[-3:]
        self.assertIn("<summary>수록 조문 5개 보기</summary>", first_law)
        self.assertIn('<a href="laws/example/topic/SKILL.md">제2조 정의</a>', first_law)
        self.assertNotIn("별도 규정", first_law)
        self.assertIn("제3조 별도 규정", second_law)
        self.assertIn('<a href="standard/SKILL.md">100 총칙</a>', standards)

    def test_market_source_selection(self):
        guide = (site.ROOT / "docs/PRACTITIONER.md").read_text("utf8")
        section = guide.split("**자료 선택**", 1)[1].split("아파트 실거래는 전국", 1)[0]
        for term in (
            "R-ONE",
            "공시가격",
            "KOSIS",
            "원/㎡",
            "원/호",
            "기준년",
            "수준값",
        ):
            self.assertIn(term, section)
        self.assertIn("직접 조회를 지원하지 않는다", section)
        self.assertIn("PRACTITIONER-TIME-ADJUSTMENT.md", section)

    def test_official_price_sources(self):
        guide = (site.ROOT / "docs/PRACTITIONER.md").read_text("utf8")
        section = guide.split("### 공시가격 유형별", 1)[1].split("###", 1)[0]
        base = "https://huggingface.co/datasets/kapanet-dev/kapa-official-prices-"
        for label, kind in (
            ("표준지공시지가", "standard-land"),
            ("표준주택가격", "standard-house"),
            ("공동주택가격", "apartment"),
        ):
            self.assertIn(f"| {label} | [{kind}]({base}{kind})", section)
        self.assertEqual(section.count(base), 3)
        self.assertIn("공시가격 직접 조회를 지원하지 않는다", section)
        self.assertIn("`search_transactions`는 실거래 조회용", section)

    def test_top_nav_has_practitioner_guide(self):
        config = yaml.safe_load((site.ROOT / "mkdocs.yml").read_text(encoding="utf-8"))
        self.assertIn(
            {
                "실무자 안내": [
                    {"시작 안내": "docs/PRACTITIONER.md"},
                    {"토지 목적별 비교": "docs/comparisons/land.md"},
                ]
            },
            config["nav"],
        )

    def test_staging_strict_and_related(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            readme = (
                "# Home\n\n[사이트](https://kapanet-dev.github.io/kapa_skills/) · "
                "[로컬 빌드](NOTICE.md)\n"
            )
            files = {
                "README.md": readme + "[bad](missing.md)\n",
                "00-kapa-start/SKILL.md": "# Start\n",
                "docs/PRACTITIONER.md": "# 실무자 안내\n",
                "docs/PRACTITIONER-COMPARABLES.md": "# 거래사례 비교표\n",
                "docs/PRACTITIONER-TIME-ADJUSTMENT.md": "# 시점수정\n",
                "tools/laws/catalog.json": '{"collections": []}',
                "rules/skill-reading-rules/SKILL.md": "# Rules\n",
                "NOTICE.md": "# Notice\n",
                "docs/graph.json": json.dumps(
                    [{"src": "00-kapa-start", "dst": "skill-reading-rules"}]
                ),
                "docs/law-index.json": json.dumps(
                    {"laws": {}, "articles": {}, "standards": {}}
                ),
            }
            for name, text in files.items():
                p = root / name
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(text, encoding="utf-8")
            files["NOTICE.md"] = (
                "--- \ntitle: 공지\ndescription: 영: 토지\n...  \n본문\n"
            )
            (root / "NOTICE.md").write_text(files["NOTICE.md"], encoding="utf-8")
            tracked = {Path(p) for p in files}
            with (
                patch.object(site, "tracked_files", return_value=tracked),
                contextlib.redirect_stdout(io.StringIO()),
            ):
                with self.assertRaisesRegex(ValueError, "broken local links"):
                    site.build(root, strict=True)
                self.assertFalse((root / ".site-src").exists())
                (root / "README.md").write_text(readme, encoding="utf-8")
                count, errors = site.build(root, strict=True)
            self.assertFalse(errors)
            self.assertGreater(count, 4)
            staged = root / ".site-src"
            self.assertIn(
                "관련 스킬",
                (staged / "00-kapa-start/SKILL.md").read_text(encoding="utf-8"),
            )
            notice = (staged / "NOTICE.md").read_text(encoding="utf-8")
            self.assertEqual(
                get_data(notice),
                ("본문\n", {"title": "공지", "description": "영: 토지"}),
            )
            self.assertIn(
                "edit_uri: README.md",
                (staged / "overview.md").read_text(encoding="utf-8"),
            )
            index = (staged / "index.md").read_text(encoding="utf-8")
            descriptions = set()
            for page, topic in (
                ("index.md", "거래사례"),
                ("skills-index.md", "분야별"),
                ("law-index.md", "조문"),
            ):
                _, meta = get_data((staged / page).read_text(encoding="utf-8"))
                self.assertEqual(meta["edit_uri"], "")
                self.assertIn(topic, meta["description"])
                descriptions.add(meta["description"])
            self.assertEqual(len(descriptions), 3)
            self.assertIn("<!-- SPDX-License-Identifier: AGPL-3.0-only -->", index)
            self.assertIn("[저장소 안내](overview.md)", index)
            self.assertEqual(
                re.findall(r"\[([^\]\n]+)\]\(([^)]+)\)", index)[:3],
                [
                    ("실무자 안내", "docs/PRACTITIONER.md"),
                    ("거래사례 비교표 만들기", "docs/PRACTITIONER-COMPARABLES.md"),
                    (
                        "시점수정 계산표 확인하기",
                        "docs/PRACTITIONER-TIME-ADJUSTMENT.md",
                    ),
                ],
            )
            self.assertNotIn("https://kapanet-dev.github.io/kapa_skills/", index)
            self.assertEqual((root / "README.md").read_text(encoding="utf-8"), readme)
            with self.assertRaises(ValueError):
                site.build(root, root / "canonical", strict=True)


class PagesWorkflowTests(unittest.TestCase):
    def test_action_pins_and_permissions(self):
        root = Path(__file__).resolve().parents[1]
        workflow = (root / ".github/workflows/pages.yml").read_text(encoding="utf-8")
        actions = re.findall(r"uses: (actions/[\w-]+)@([^\s]+) # (v[\d.]+)", workflow)
        self.assertEqual(len(actions), 5)
        for _, sha, _ in actions:
            self.assertRegex(sha, r"^[0-9a-f]{40}$")
        build, deploy = workflow.split("  deploy:\n")
        self.assertNotIn("pages: write", build)
        self.assertNotIn("id-token: write", build)
        self.assertIn("pages: write", deploy)
        self.assertIn("id-token: write", deploy)
        self.assertIn("group: pages", workflow)
        self.assertIn("branches: [main]", workflow)
        self.assertIn("workflow_dispatch:", workflow)
        self.assertIn("python -m tools.zensical_pilot build", build)
        ci = (root / ".github/workflows/ci.yml").read_text(encoding="utf-8")
        self.assertIn("  offline-checks:", ci)
        self.assertIn("  docs-build:", ci)
        self.assertIn("python -m tools.zensical_pilot build", ci)


if __name__ == "__main__":
    unittest.main()
