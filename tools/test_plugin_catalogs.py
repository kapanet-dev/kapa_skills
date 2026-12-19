# SPDX-License-Identifier: AGPL-3.0-only
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from tools import plugin_catalogs as P

LINKED = [
    "rules/skill-reading-rules/SKILL.md",
    "00-kapa-start/SKILL.md",
    "appraisal-practice-standards/00-practice-standards-start/SKILL.md",
    "laws/00-laws-start/SKILL.md",
]


class ReaderGuideTests(unittest.TestCase):
    def test_standalone_paths_and_optional_server(self):
        root = Path(__file__).resolve().parents[1]
        for name in ("README.md", "docs/PRACTITIONER.md"):
            page = root / name
            guide = page.read_text(encoding="utf-8")
            with self.subTest(page=name):
                self.assertIn("https://kapanet-dev.github.io/kapa_mcp/", guide)
                for target in LINKED[:2]:
                    link = ("" if page.parent == root else "../") + target
                    self.assertIn(f"({link})", guide)
                    self.assertTrue((page.parent / link).is_file())


class CatalogTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        for rel in [
            "packaging/catalog.json",
            "packaging/skills/kapa-reader/SKILL.md",
            "packaging/bootstrap/entry.py",
            "tools/validate.py",
            "tools/markdown_prose.py",
            "tools/plugin_catalogs.py",
            *LINKED,
        ]:
            (self.root / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(P.ROOT / rel, self.root / rel)
        self.assertEqual(P.write(self.root), [])

    def edit(self, rel, old, new):
        path = self.root / rel
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new), encoding="utf-8", newline="\n")

    def catalog(self, change):
        c = json.loads((self.root / P.SOURCE).read_text(encoding="utf-8"))
        change(c)
        (self.root / P.SOURCE).write_text(json.dumps(c), encoding="utf-8")

    def test_repository_is_generated_from_approved_source(self):
        self.assertEqual(P.check(), [])

    def test_fresh_generation_is_consistent(self):
        self.assertEqual(P.check(self.root), [])

    def test_hand_edited_installed_copy_is_rejected(self):
        self.edit(
            "plugins/kapa-skills/skills/kapa-reader/SKILL.md",
            "# kapa-reader",
            "# kapa-reader (edited)",
        )
        self.assertIn(
            "plugins/kapa-skills/skills/kapa-reader/SKILL.md: differs from the approved source "
            "(run tools/plugin_catalogs.py)",
            P.check(self.root),
        )

    def test_hand_edited_catalog_is_rejected(self):
        self.edit(P.CODEX_CATALOG, "AVAILABLE", "INSTALLED_BY_DEFAULT")
        self.assertTrue(any(e.startswith(P.CODEX_CATALOG) for e in P.check(self.root)))

    def test_stray_package_file_is_rejected(self):
        (self.root / "plugins/kapa-skills/.mcp.json").write_text(
            '{"mcpServers":{}}', encoding="utf-8"
        )
        self.assertIn(
            "plugins/kapa-skills/.mcp.json: not generated from packaging/ (remove it or add it to the approved source)",
            P.check(self.root),
        )

    def test_codex_package_has_no_mcp(self):
        want, _ = P.build(self.root)
        codex = [k for k in want if k.startswith("plugins/kapa-skills/")]
        self.assertEqual(
            sorted(codex),
            [
                "plugins/kapa-skills/.codex-plugin/plugin.json",
                "plugins/kapa-skills/skills/kapa-reader/SKILL.md",
            ],
        )
        self.catalog(lambda c: c["plugins"][1].update(mcp=True))
        self.assertIn(
            "MCP only in the Claude Code package (codex)", P.build(self.root)[1]
        )

    def test_claude_mcp_declares_plugin_root_argv(self):
        want, _ = P.build(self.root)
        server = json.loads(want["plugins/kapa/.mcp.json"])["mcpServers"]
        self.assertEqual(list(server), ["kapa"])
        self.assertEqual(
            server["kapa"],
            {
                "command": "${user_config.python}",
                "args": ["-I", "-B", "${CLAUDE_PLUGIN_ROOT}/entry.py"],
            },
        )

    def test_lock_binds_installed_copies_by_hash(self):
        lock = json.loads((self.root / P.LOCK).read_text(encoding="utf-8"))
        for pkg in lock["packages"].values():
            files = {
                rel: P.sha((self.root / pkg["root"] / rel).read_bytes())
                for rel in pkg["files"]
            }
            self.assertEqual(files, pkg["files"])
            self.assertEqual(
                P.package_digest(pkg["name"], pkg["version"], files), pkg["sha256"]
            )
        self.assertEqual(
            lock["tag"], "plugin-v" + lock["packages"]["codex/kapa"]["version"]
        )

    def test_skill_links_are_pinned_to_the_release_tag(self):
        self.edit(
            "packaging/skills/kapa-reader/SKILL.md",
            "blob/plugin-v0.2.2/00-kapa-start",
            "blob/main/00-kapa-start",
        )
        self.assertIn(
            "kapa-reader: link pinned to main, expected plugin-v0.2.2",
            P.build(self.root)[1],
        )

    def test_packaged_skill_gets_full_skill_checks(self):
        self.edit(
            "packaging/skills/kapa-reader/SKILL.md",
            "## 언제 읽나",
            "## 언제 읽나\n\nTODO 와 git 명령",
        )
        errors = P.build(self.root)[1]
        self.assertTrue(any("TODO 남음" in e for e in errors))
        self.assertTrue(any("갱신 절차 내용('git')" in e for e in errors))

    def test_packaged_skill_rejects_relative_links(self):
        self.edit(
            "packaging/skills/kapa-reader/SKILL.md",
            "## 언제 읽나",
            "[x](../x.md)\n\n## 언제 읽나",
        )
        self.assertIn(
            "kapa-reader: relative links break in an installed copy",
            P.build(self.root)[1],
        )

    def test_bootstrap_has_no_network_imports(self):
        self.edit(
            "packaging/bootstrap/entry.py",
            "import hashlib\n",
            "import hashlib\nimport urllib.request\n",
        )
        self.assertIn("bootstrap must not import ['urllib']", P.build(self.root)[1])

    def test_runtime_pin_is_complete_or_absent(self):
        self.catalog(lambda c: c["runtime"].update(release=None))
        self.assertIn("runtime fields", P.build(self.root)[1])
        self.catalog(
            lambda c: c["runtime"].update(
                release=dict(repo="kapanet-dev/kapa_mcp", tag="v0.3.0", commit="main")
            )
        )
        self.assertIn("runtime release identity", P.build(self.root)[1])

    def test_changed_package_needs_version_bump(self):
        old = json.loads((self.root / P.LOCK).read_text(encoding="utf-8"))
        self.edit(
            "packaging/skills/kapa-reader/SKILL.md",
            "# kapa-reader",
            "# kapa-reader 입구",
        )
        P.write(self.root)
        new = json.loads((self.root / P.LOCK).read_text(encoding="utf-8"))
        self.assertEqual(
            sorted(P.bump_errors(old, new)),
            [
                "claude-code/kapa: package changed without a version bump (0.2.2)",
                "codex/kapa: package changed without a version bump (0.2.2)",
            ],
        )
        self.catalog(lambda c: c["release"].update(version="0.2.3"))
        self.assertIn(
            "kapa-reader: link pinned to plugin-v0.2.2, expected plugin-v0.2.3",
            P.write(self.root),
        )
        path = self.root / "packaging/skills/kapa-reader/SKILL.md"
        path.write_text(
            path.read_text(encoding="utf-8").replace("plugin-v0.2.2", "plugin-v0.2.3"),
            encoding="utf-8",
            newline="\n",
        )
        self.assertEqual(P.write(self.root), [])
        self.assertEqual(
            P.bump_errors(
                old, json.loads((self.root / P.LOCK).read_text(encoding="utf-8"))
            ),
            [],
        )
        self.assertEqual(
            P.bump_errors(
                json.loads((self.root / P.LOCK).read_text(encoding="utf-8")), old
            )[0],
            "claude-code/kapa: version decreased 0.2.3 -> 0.2.2",
        )


class BootstrapTests(unittest.TestCase):
    """The generated entry over a real stdio pipe: setup_required, launch evidence, no download."""

    def test_concurrent_launches_share_the_data_directory(self):
        """Several launches at once (same CLAUDE_PLUGIN_DATA) all serve; one complete record remains."""
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name).resolve()
        root, data = base / "plugin", base / "data"
        shutil.copytree(P.ROOT / "plugins/kapa", root)
        env = {
            k: v
            for k, v in os.environ.items()
            if k in ("SYSTEMROOT", "PATH", "TEMP", "TMP")
        }
        env.update(CLAUDE_PLUGIN_ROOT=str(root), CLAUDE_PLUGIN_DATA=str(data))
        call = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {"name": "kapa_setup_status", "arguments": {}},
        }
        procs = [
            subprocess.Popen(
                [sys.executable, "-I", "-B", str(root / "entry.py")],
                cwd=base,
                env=env,
                text=True,
                encoding="utf-8",
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            for _ in range(8)
        ]
        for proc in procs:
            out, err = proc.communicate(json.dumps(call) + "\n", timeout=60)
            self.assertEqual(proc.returncode, 0, err)
            self.assertEqual(
                json.loads(out)["result"]["structuredContent"]["status"],
                "setup_required",
            )
        self.assertEqual(
            sorted(p.name for p in data.iterdir()), ["launch.json"]
        )  # no stray temp files
        self.assertEqual(
            json.loads((data / "launch.json").read_text(encoding="utf-8"))["status"],
            "setup_required",
        )

    def test_unwritable_evidence_is_reported_not_fatal(self):
        sys.path.insert(0, str(P.ROOT / "plugins/kapa"))
        self.addCleanup(sys.path.remove, str(P.ROOT / "plugins/kapa"))
        import entry

        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        missing = Path(tmp.name) / "gone"
        self.assertFalse(entry.record(str(missing), {"status": "setup_required"}))
        self.assertTrue(entry.record(tmp.name, {"status": "setup_required"}))
        self.assertEqual(
            sorted(p.name for p in Path(tmp.name).iterdir()), ["launch.json"]
        )

    def run_entry(self, flags=("-I", "-B")):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name).resolve()
        root, data, project = base / "plugin", base / "data", base / "project"
        shutil.copytree(P.ROOT / "plugins/kapa", root)
        project.mkdir()
        env = {
            k: v
            for k, v in os.environ.items()
            if k in ("SYSTEMROOT", "PATH", "TEMP", "TMP")
        }
        env.update(
            CLAUDE_PLUGIN_ROOT=str(root),
            CLAUDE_PLUGIN_DATA=str(data),
            PYTHONSTARTUP="x.py",
        )
        requests = [
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {"protocolVersion": "2025-06-18"},
            },
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
            {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {"name": "kapa_setup_status", "arguments": {}},
            },
            {
                "jsonrpc": "2.0",
                "id": 4,
                "method": "tools/call",
                "params": {"name": "kapa_read_question"},
            },
        ]
        out = subprocess.run(
            [sys.executable, *flags, str(root / "entry.py")],
            cwd=project,
            env=env,
            capture_output=True,
            input="".join(json.dumps(r) + "\n" for r in requests),
            text=True,
            encoding="utf-8",
            timeout=60,
        )
        self.assertEqual(out.returncode, 0, out.stderr)
        replies = [json.loads(line) for line in out.stdout.splitlines()]
        return replies, root, data, project

    def test_setup_required_and_launch_evidence(self):
        replies, root, data, project = self.run_entry()
        self.assertEqual([r["id"] for r in replies], [1, 2, 3, 4])
        self.assertEqual(
            [t["name"] for t in replies[1]["result"]["tools"]], ["kapa_setup_status"]
        )
        status = replies[2]["result"]["structuredContent"]
        self.assertEqual(status["status"], "setup_required")
        self.assertEqual(
            replies[3]["error"]["code"], -32601
        )  # no KAPA tool without a promoted slot
        launch = status["launch"]
        self.assertEqual(
            launch["declared_args"], ["-I", "-B", "${CLAUDE_PLUGIN_ROOT}/entry.py"]
        )
        self.assertEqual(
            launch["observed_argv"][1:], ["-I", "-B", str(root / "entry.py")]
        )
        self.assertEqual(Path(launch["cwd"]), data)
        self.assertEqual(Path(launch["project_cwd"]), project)
        self.assertNotIn("PYTHONSTARTUP", launch["env_keys"])
        self.assertIn("KAPA_TRANSPORT", launch["env_keys"])
        self.assertEqual(
            launch["entry_sha256"], P.sha((root / "entry.py").read_bytes())
        )
        if sys.version_info[:2] == (3, 12):
            self.assertEqual(
                status["reasons"],
                [
                    "runtime preparation is not available in this plugin version; "
                    "no data is downloaded without separate consent"
                ],
            )
        # Nothing but the launch record is written: no slot, no download.
        self.assertEqual(sorted(p.name for p in data.iterdir()), ["launch.json"])
        self.assertEqual(
            json.loads((data / "launch.json").read_text(encoding="utf-8")), status
        )

    def test_non_isolated_interpreter_is_reported(self):
        replies, *_ = self.run_entry(flags=("-B",))
        self.assertIn(
            "interpreter must run with -I -B",
            replies[2]["result"]["structuredContent"]["reasons"],
        )


if __name__ == "__main__":
    unittest.main()
