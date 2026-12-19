# SPDX-License-Identifier: AGPL-3.0-only
"""Test the selector extracted from the workflow, without running event handling."""

import os
import subprocess
import sys
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch

from tools import ci_changes

select_checks = ci_changes.select_checks
RELATION_NAVIGATION_PATHS = (
    "appraisal-practice-standards/workflows/workflow-appraisal/facets.md",
    "appraisal-practice-standards/workflows/lookup-clause/terms.md",
)


class ChangeSelectionTests(unittest.TestCase):
    def test_selection(self):
        cases = [
            ("LICENSE", (False, False, True, False)),
            ("assets/example.png", (False, False, True, False)),
            ("README.md", (False, False, True, False)),
            ("docs/law-index.json", (False, True, True, False)),
            ("docs/graph.json", (False, False, True, False)),
            ("tools/test_ci_changes.py", (False, False, True, True)),
            ("tools/split_standard.py", (True, True, True, True)),
            ("sources/laws/example.json", (True, True, True, True)),
            (
                "sources/laws/public-works-acts/versions/pw028.json",
                (True, True, True, True),
            ),
            (".github/workflows/ci.yml", (True, True, True, True)),
        ]
        relevant = {
            "docs/law-index.json",
            "docs/graph.json",
            "tools/split_standard.py",
            "sources/laws/example.json",
            "sources/laws/public-works-acts/versions/pw028.json",
            ".github/workflows/ci.yml",
        }
        for path, expected in cases:
            with self.subTest(path=path):
                flags, _ = select_checks([path])
                self.assertEqual(tuple(flags.values()), (*expected, path in relevant))

    def test_manual_fallback(self):
        flags, _ = select_checks([], "manual run")
        self.assertTrue(all(flags.values()))

    def test_no_changes(self):
        flags, _ = select_checks([])
        self.assertFalse(any(flags.values()))

    def test_missing_base_selects_all(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "tools").mkdir()
            (root / "tools/ci_base.sh").write_text(
                (Path(__file__).parent / "ci_base.sh").read_text()
            )
            selector = root / "tools/ci_changes.py"
            selector.write_bytes(Path(ci_changes.__file__).read_bytes())
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            for event in ("push", "pull_request"):
                with self.subTest(event=event):
                    output = root / f"{event}-output"
                    result = subprocess.run(
                        [sys.executable, "-I", "-B", str(selector)],
                        cwd=root,
                        env={
                            **os.environ,
                            "CI_EVENT": event,
                            "CI_BASE": "f" * 40,
                            "CI_BEFORE": "f" * 40,
                            "GITHUB_OUTPUT": str(output),
                            "GITHUB_STEP_SUMMARY": str(root / "summary"),
                        },
                        capture_output=True,
                        text=True,
                    )
                    self.assertEqual(result.returncode, 0, result.stderr)
                    flags = dict(
                        line.split("=") for line in output.read_text().splitlines()
                    )
                    flags.pop("whitespace_base")
                    self.assertEqual(flags, dict.fromkeys(ci_changes.GROUPS, "true"))

    def test_site_selection_tracks_sources_and_potential_link_targets(self):
        edit = ":100644 100644 aaaaaaa bbbbbbb M"
        delete = ":100644 000000 aaaaaaa 0000000 D"
        self.assertEqual(ci_changes.docs_build(None), "full")
        self.assertEqual(ci_changes.docs_build([]), "skip")
        self.assertEqual(
            ci_changes.docs_build(
                [
                    (edit, "tools/test_ci_changes.py"),
                    (edit, "sources/laws/sample/version.json"),
                ]
            ),
            "skip",
        )
        for path in (
            "sources/laws/source.md",
            "sources/laws/figure.png",
            "docs/graph.json",
            "docs/law-index.json",
            "mkdocs.yml",
            "site-overrides/main.html",
            "requirements-docs.txt",
            "tools/build_site.py",
            "tools/markdown_prose.py",
            "tools/site_hooks.py",
            "README.md",
            "LICENSE",
            ".github/workflows/ci.yml",
        ):
            with self.subTest(path=path):
                self.assertEqual(ci_changes.docs_build([(edit, path)]), "full")
        self.assertEqual(
            ci_changes.docs_build([(delete, "tools/test_ci_changes.py")]), "full"
        )

    def test_pr_impact_emits_full_checks_when_diff_is_uncertain(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "output"
            with (
                patch.object(ci_changes, "pr_diff", return_value=None),
                patch.dict(
                    os.environ,
                    {
                        "GITHUB_OUTPUT": str(output),
                        "GITHUB_STEP_SUMMARY": str(output.with_suffix(".summary")),
                    },
                ),
            ):
                ci_changes.pr_impact()
            flags = dict(line.split("=") for line in output.read_text().splitlines())
            self.assertEqual(
                flags,
                dict.fromkeys(ci_changes.GROUPS, "true")
                | {"whitespace_base": "", "docs_build": "full"},
            )

    def test_comparisons_selection_is_not_validation_alias(self):
        for path in (
            "comparisons/land.json",
            "comparisons/fixtures/pilot-land-fixtures.json",
            "sources/laws/land-compensation-act/rule.addenda.txt",
            "docs/comparisons/land.md",
            "docs/relations.json",
            "tools/comparisons.schema.json",
        ):
            with self.subTest(path=path):
                self.assertTrue(select_checks([path])[0]["comparisons"])
        for path in (
            "README.md",
            "tools/changelog_fragments.py",
            "changes/land-skill-links-pilot.md",
        ):
            with self.subTest(path=path):
                flags, _ = select_checks([path])
                self.assertTrue(flags["validation"])
                self.assertFalse(flags["comparisons"])

    def test_comparison_paths_select_with_pr_merge_and_local_fallback(self):
        for path in (
            "comparisons/land.json",
            "sources/laws/land-compensation-act/rule.addenda.txt",
            "README.md",
            *RELATION_NAVIGATION_PATHS,
        ):
            with self.subTest(path=path), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                (root / "tools").mkdir()
                for script in ("ci_changes.py", "ci_base.sh"):
                    (root / "tools" / script).write_bytes(
                        Path(__file__).with_name(script).read_bytes()
                    )

                def git(*args):
                    return subprocess.check_output(
                        [
                            "git",
                            "-c",
                            "user.name=Test",
                            "-c",
                            "user.email=test@example.invalid",
                            "-c",
                            "core.autocrlf=false",
                            *args,
                        ],
                        cwd=root,
                        text=True,
                    ).strip()

                git("init", "-q")
                git("add", "tools")
                git("commit", "-qm", "base")
                base = git("rev-parse", "HEAD")
                target = root / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(b"changed")
                git("add", "--", path)
                git("commit", "-qm", "PR")
                head = git("rev-parse", "HEAD")
                merge = git(
                    "commit-tree",
                    "HEAD^{tree}",
                    "-p",
                    base,
                    "-p",
                    head,
                    "-m",
                    "test merge",
                )
                git("update-ref", "HEAD", merge)
                for args in (["--pr-impact"], []):
                    output = root / ("pr-output" if args else "fallback-output")
                    subprocess.run(
                        [sys.executable, "-I", "-B", "tools/ci_changes.py", *args],
                        cwd=root,
                        env={
                            **os.environ,
                            "CI_EVENT": "pull_request",
                            "CI_BASE": base,
                            "CI_PR_HEAD": head,
                            "GITHUB_OUTPUT": str(output),
                            "GITHUB_STEP_SUMMARY": str(root / "summary"),
                        },
                        check=True,
                        capture_output=True,
                    )
                    flags = dict(
                        line.split("=") for line in output.read_text().splitlines()
                    )
                    self.assertEqual(flags["whitespace_base"], base)
                    self.assertEqual(flags["validation"], "true")
                    self.assertEqual(
                        flags["comparisons"], "false" if path == "README.md" else "true"
                    )

    def test_unverified_pr_head_cannot_downgrade_conservative_selection(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "tools").mkdir()
            # Make the old reachability-only fallback runnable in this repro.
            (root / "tools/ci_base.sh").write_bytes(
                Path(__file__).with_name("ci_base.sh").read_bytes()
            )
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            subprocess.run(
                [
                    "git",
                    "-c",
                    "user.name=Test",
                    "-c",
                    "user.email=test@example.invalid",
                    "commit",
                    "--allow-empty",
                    "-qm",
                    "checkout",
                ],
                cwd=root,
                check=True,
            )
            checkout = subprocess.check_output(
                ["git", "rev-parse", "HEAD"], cwd=root, text=True
            ).strip()
            empty_tree = subprocess.check_output(
                ["git", "hash-object", "-t", "tree", "--stdin"],
                input="",
                cwd=root,
                text=True,
            ).strip()
            for args, whitespace in ((["--pr-impact"], ""), ([], empty_tree)):
                with self.subTest(args=args):
                    output = root / ("first" if args else "fallback")
                    with (
                        patch.object(ci_changes, "ROOT", root),
                        patch.dict(
                            os.environ,
                            {
                                "CI_EVENT": "pull_request",
                                "CI_BASE": checkout,
                                "CI_PR_HEAD": "f" * 40,
                                "GITHUB_OUTPUT": str(output),
                                "GITHUB_STEP_SUMMARY": str(root / "summary"),
                            },
                        ),
                    ):
                        (ci_changes.pr_impact if args else ci_changes.main)()
                    flags = dict(
                        line.split("=") for line in output.read_text().splitlines()
                    )
                    flags.pop("docs_build", None)
                    self.assertEqual(
                        flags,
                        dict.fromkeys(ci_changes.GROUPS, "true")
                        | {"whitespace_base": whitespace},
                    )

    def test_workflow_honors_first_stage_comparison_selection(self):
        workflow = (ci_changes.ROOT / ".github/workflows/ci.yml").read_text(
            encoding="utf-8"
        )

        def step(name):
            return workflow.split(f"- name: {name}\n", 1)[1].split("\n      - ", 1)[0]

        fallback = step("Select checks from changed paths")
        comparison = step("Check land comparison generation and decision baseline")
        self.assertIn("CI_PR_HEAD: ${{ github.event.pull_request.head.sha }}", fallback)
        self.assertIn(
            "if: (needs.changes.outputs.comparisons || steps.changes.outputs.comparisons) != 'false'",
            comparison,
        )
