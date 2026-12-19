#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Offline interrupt/resume tests for fetch_laws and fetch_versions with a fake law.go.kr."""

import datetime
import io
import json
import pathlib
import sys
import tempfile
import unittest
import urllib.parse
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import fetch_laws
import fetch_versions
import lawgo


class Output(io.StringIO):
    def reconfigure(self, **kwargs):
        pass


class Killed(BaseException):
    """Simulated kill: not caught by the tools' `except Exception` handlers."""


DOCS = [
    dict(level="act", name="시험 법", label="법"),
    dict(level="decree", name="시험 법 시행령", label="시행령"),
    dict(level="rule", name="시험 법 시행규칙", label="시행규칙"),
]
CAT = dict(collections=[dict(id="test", docs=DOCS)])
ANNEXES = {"act": ["501", "502", "503"], "decree": ["601"], "rule": []}


class FakeLaw:
    """Deterministic law.go.kr stand-in that counts requests and can be killed."""

    def __init__(self, seqs=None, kill_body=None, kill_download=None):
        self.seqs = dict(
            seqs
            or {"시험 법": "100", "시험 법 시행령": "200", "시험 법 시행규칙": "300"}
        )
        self.kill_body, self.kill_download = kill_body, kill_download
        self.bodies, self.downloads = [], []

    def resolve(self, name):
        seq = self.seqs[name]
        return dict(
            lsiSeq=seq,
            efYd="20261201",
            ancYd="20261101",
            ancNo="0" + seq,
            lsNm=name,
            lsClsCd="L",
        )

    def fetch_body(self, seq, ef):
        if self.kill_body is not None and len(self.bodies) >= self.kill_body:
            raise Killed
        self.bodies.append(seq)
        return f"page:{seq}"

    def parse(self, page):
        seq = page.split(":")[1]
        level = {"1": "act", "2": "decree", "3": "rule"}[seq[0]]
        lines = [f"제1조 {seq}"]
        if level == "decree":
            lines.append("[이미지 flSeq=900]")
        annexes = [
            dict(id=f"{fl}0", title=f"[별표 {i}] 표", pdf=fl, hwp=None)
            for i, fl in enumerate(ANNEXES[level], 1)
        ]
        annexes.append(dict(id="77", title="[별지 1] 서식", pdf="778", hwp=None))
        return dict(
            headings=[dict(title="제1장")],
            articles=[dict(no="1", lines=lines)],
            annexes=annexes,
            addenda=f"부칙 {seq}",
        )

    def download(self, fl, seq):
        if self.kill_download is not None and len(self.downloads) >= self.kill_download:
            raise Killed
        self.downloads.append(fl)
        return f"file:{fl}:{seq}".encode()


def tree(root, skip=(fetch_laws.STATE_NAME, fetch_versions.JOURNAL_NAME)):
    return {
        p.relative_to(root).as_posix(): p.read_bytes()
        for p in sorted(root.rglob("*"))
        if p.is_file() and p.name not in skip
    }


def run_laws(src, fake, *flags):
    with (
        patch.object(fetch_laws, "SRC", src),
        patch.object(fetch_laws, "MAN", src / "manifest.json"),
        patch.object(fetch_laws, "CAT", CAT),
        patch.object(fetch_laws, "today", return_value="2026-12-12"),
        patch.object(
            fetch_laws, "pdf_text", side_effect=lambda data: data.decode() + " text"
        ),
        patch.object(lawgo, "resolve", side_effect=fake.resolve),
        patch.object(lawgo, "fetch_body", side_effect=fake.fetch_body),
        patch.object(lawgo, "verify_body"),
        patch.object(lawgo, "hidden", return_value="000123"),
        patch.object(lawgo, "parse", side_effect=fake.parse),
        patch.object(lawgo, "download", side_effect=fake.download),
        patch.object(sys, "argv", ["fetch_laws", *flags]),
        patch("sys.stdout", Output()),
    ):
        return fetch_laws.main()


class FetchLawsResumeTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        base = pathlib.Path(self.tmp.name)
        self.full, self.src = base / "full", base / "src"
        self.full.mkdir()
        self.src.mkdir()
        self.assertEqual(run_laws(self.full, FakeLaw()), 0)
        self.expected = tree(self.full)

    def test_uninterrupted_layout(self):
        man = json.loads(self.expected["manifest.json"])
        self.assertEqual(list(man), ["test/act", "test/decree", "test/rule"])
        self.assertEqual(
            list(man["test/act"]),
            [
                "name",
                "lsId",
                "lsiSeq",
                "ancNo",
                "ancYd",
                "efYd",
                "fetched",
                "articles",
                "annexes",
                "sha256",
            ],
        )
        self.assertEqual(self.expected["test/annex/act-5010.txt"], b"file:501:100 text")
        self.assertNotIn("test/annex/act-77.txt", self.expected)
        self.assertEqual(self.expected["test/img/900.gif"], b"file:900:200")

    def test_kill_between_documents_resumes_remaining_only(self):
        killed = FakeLaw(kill_body=1)
        with self.assertRaises(Killed):
            run_laws(self.src, killed)
        # The finished document is already committed to the manifest.
        self.assertEqual(
            list(json.loads((self.src / "manifest.json").read_bytes())), ["test/act"]
        )
        rerun = FakeLaw()
        self.assertEqual(run_laws(self.src, rerun), 0)
        self.assertEqual(rerun.bodies, ["200", "300"])
        self.assertEqual(rerun.downloads, ["900", "601"])
        self.assertEqual(tree(self.src), self.expected)

    def test_kill_inside_annexes_reuses_body_and_done_annexes(self):
        killed = FakeLaw(kill_download=2)
        with self.assertRaises(Killed):
            run_laws(self.src, killed)
        self.assertEqual(killed.downloads, ["501", "502"])
        self.assertFalse((self.src / "manifest.json").exists())
        rerun = FakeLaw()
        self.assertEqual(run_laws(self.src, rerun), 0)
        self.assertEqual(rerun.bodies, ["200", "300"])
        self.assertEqual(rerun.downloads, ["503", "900", "601"])
        self.assertEqual(tree(self.src), self.expected)

    def test_kill_at_every_step_converges(self):
        for n in range(4):
            with self.subTest(kill_download=n):
                src = pathlib.Path(self.tmp.name) / f"step{n}"
                src.mkdir()
                with self.assertRaises(Killed):
                    run_laws(src, FakeLaw(kill_download=n))
                total = FakeLaw()
                self.assertEqual(run_laws(src, total), 0)
                self.assertEqual(tree(src), self.expected)
                self.assertEqual(len(total.downloads), 5 - n)

    def test_unchanged_rerun_fetches_nothing_and_force_refetches(self):
        again = FakeLaw()
        self.assertEqual(run_laws(self.full, again), 0)
        self.assertEqual((again.bodies, again.downloads), ([], []))
        self.assertEqual(tree(self.full), self.expected)
        forced = FakeLaw()
        self.assertEqual(run_laws(self.full, forced, "--force"), 0)
        self.assertEqual(forced.bodies, ["100", "200", "300"])
        self.assertEqual(
            forced.downloads, ["501", "502", "503", "601"]
        )  # image 900 is immutable by flSeq
        self.assertEqual(tree(self.full), self.expected)

    def test_new_version_is_refetched(self):
        fake = FakeLaw()
        fake.seqs["시험 법 시행령"] = "201"
        self.assertEqual(run_laws(self.full, fake), 0)
        self.assertEqual(fake.bodies, ["201"])
        self.assertEqual(fake.downloads, ["601"])
        man = json.loads((self.full / "manifest.json").read_bytes())
        self.assertEqual(man["test/decree"]["lsiSeq"], "201")

    def test_manifest_fallback_without_state_and_failed_annex_retry(self):
        (self.full / fetch_laws.STATE_NAME).unlink()
        failed = self.full / "test/annex/act-5020.txt"
        failed.write_bytes("(PDF 텍스트 추출 실패: boom)".encode())
        fake = FakeLaw()
        self.assertEqual(run_laws(self.full, fake), 0)
        self.assertEqual((fake.bodies, fake.downloads), ([], ["502"]))
        self.assertEqual(tree(self.full), self.expected)

    def test_tampered_annex_is_refetched(self):
        (self.full / "test/annex/act-5030.txt").write_bytes(b"edited")
        fake = FakeLaw()
        self.assertEqual(run_laws(self.full, fake), 0)
        self.assertEqual((fake.bodies, fake.downloads), ([], ["503"]))
        self.assertEqual(tree(self.full), self.expected)

    def test_tampered_body_is_refetched(self):
        body = self.full / "test/rule.json"
        body.write_bytes(body.read_bytes().replace(b"300", b"999"))
        fake = FakeLaw()
        self.assertEqual(run_laws(self.full, fake), 0)
        self.assertEqual(fake.bodies, ["300"])
        self.assertEqual(tree(self.full), self.expected)


def history_item(seq, name, anc="20200101", ef="20200101", kind="일부개정"):
    return (
        f"<li><a onclick=\"lsViewLsHst2('{seq}', '{anc}', '00100', '{ef}', 'N', '0', '{kind}')\">"
        f"<b>1. {name}</b></a></li>"
    )


OTHER = dict(id="other", docs=[dict(level="act", name="다른 법", label="법")])
CAT2 = dict(collections=[*CAT["collections"], OTHER])
SEQ_NAME = {
    "1": "시험 법",
    "2": "시험 법 시행령",
    "3": "시험 법 시행규칙",
    "4": "다른 법",
}
# The act's lineage has a repeal promulgated 2026-12-01 that takes effect on 2026-12-13.
REPEAL = history_item("9", "시험 법", anc="20261201", ef="20261213", kind="폐지")


def write_manifest(src, cat):
    seqs = iter("1234")
    man = {
        f"{c['id']}/{d['level']}": dict(lsiSeq=next(seqs), efYd="20200101")
        for c in cat["collections"]
        for d in c["docs"]
    }
    (src / "manifest.json").write_text(json.dumps(man), encoding="utf-8")


class FakeHistory:
    def __init__(self, kill_after=None, extra=None):
        self.kill_after = kill_after
        self.extra = extra or {}
        self.bodies, self.histories = [], []

    def fetch_body(self, seq, ef):
        self.bodies.append(seq)
        return f"body:{seq}"

    def get(self, url, data=None, **kwargs):
        if self.kill_after is not None and len(self.histories) >= self.kill_after:
            raise Killed
        seq = urllib.parse.parse_qs(data.decode())["lsiSeq"][0]
        self.histories.append(seq)
        return (self.extra.get(seq, "") + history_item(seq, SEQ_NAME[seq])).encode()


def run_versions(src, fake, *flags, today=datetime.date(2026, 12, 12), cat=CAT):
    output = Output()
    with (
        patch.object(fetch_versions, "SRC", src),
        patch.object(fetch_versions, "MAN", src / "manifest.json"),
        patch.object(fetch_versions, "CAT", cat),
        patch.object(fetch_versions, "korea_today", return_value=today),
        patch.object(fetch_versions.time, "sleep"),
        patch.object(lawgo, "fetch_body", side_effect=fake.fetch_body),
        patch.object(lawgo, "verify_body"),
        patch.object(lawgo, "hidden", return_value="009471"),
        patch.object(lawgo, "_get", side_effect=fake.get),
        patch.object(sys, "argv", ["fetch_versions", *flags]),
        patch("sys.stdout", output),
    ):
        return fetch_versions.main(), output.getvalue()


class FetchVersionsResumeTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dirs = []
        for name in ("full", "src"):
            src = pathlib.Path(self.tmp.name) / name
            src.mkdir()
            write_manifest(src, CAT)
            self.dirs.append(src)
        self.full, self.src = self.dirs
        code, _ = run_versions(self.full, FakeHistory())
        self.assertEqual(code, 0)
        self.expected = tree(self.full)
        self.assertFalse((self.full / fetch_versions.JOURNAL_NAME).exists())

    def test_kill_then_resume_skips_finished_documents(self):
        with self.assertRaises(Killed):
            run_versions(self.src, FakeHistory(kill_after=2))
        journal = json.loads((self.src / fetch_versions.JOURNAL_NAME).read_bytes())
        self.assertEqual(sorted(journal["done"]), ["test/act", "test/decree"])
        rerun = FakeHistory()
        code, out = run_versions(self.src, rerun)
        self.assertEqual(code, 0)
        self.assertEqual((rerun.bodies, rerun.histories), (["3"], ["3"]))
        self.assertIn("SKIP test/act", out)
        self.assertIn("documents: 3; changed: 3; failures: 0", out)
        self.assertEqual(tree(self.src), self.expected)
        self.assertFalse((self.src / fetch_versions.JOURNAL_NAME).exists())

    def test_journal_ignored_when_history_file_or_identity_differs_or_forced(self):
        with self.assertRaises(Killed):
            run_versions(self.src, FakeHistory(kill_after=2))
        (self.src / "test/versions/act.json").write_text("{}", encoding="utf-8")
        man = json.loads((self.src / "manifest.json").read_bytes())
        man["test/decree"]["efYd"] = "20200102"
        (self.src / "manifest.json").write_text(json.dumps(man), encoding="utf-8")
        rerun = FakeHistory()
        run_versions(self.src, rerun)
        self.assertEqual(rerun.bodies, ["1", "2", "3"])
        with self.assertRaises(Killed):
            run_versions(self.full, FakeHistory(kill_after=1), "--force")
        forced = FakeHistory()
        self.assertEqual(run_versions(self.full, forced, "--force")[0], 0)
        self.assertEqual(forced.bodies, ["1", "2", "3"])
        self.assertEqual(tree(self.full), self.expected)

    def test_resume_on_later_date_reclassifies_statuses_offline(self):
        """Killed on 12-12, resumed on 12-13 after a repeal took effect (Codex P2 on PR #70)."""
        later = datetime.date(2026, 12, 13)
        expected_dir = pathlib.Path(self.tmp.name) / "later"
        expected_dir.mkdir()
        write_manifest(expected_dir, CAT)
        self.assertEqual(
            run_versions(expected_dir, FakeHistory(extra={"1": REPEAL}), today=later)[
                0
            ],
            0,
        )
        expected = tree(expected_dir)
        statuses = [
            v["status"]
            for v in json.loads(expected["test/versions/act.json"])["versions"]
        ]
        self.assertEqual(statuses, ["repealed", "past"])
        with self.assertRaises(Killed):
            run_versions(self.src, FakeHistory(kill_after=1, extra={"1": REPEAL}))
        before = json.loads((self.src / "test/versions/act.json").read_bytes())
        self.assertEqual(
            [v["status"] for v in before["versions"]], ["scheduled", "current"]
        )
        rerun = FakeHistory(extra={"1": REPEAL})
        code, out = run_versions(self.src, rerun, today=later)
        self.assertEqual(code, 0)
        self.assertEqual(
            rerun.histories, ["2", "3"]
        )  # the act is reused, not requested
        self.assertIn("SKIP test/act", out)
        self.assertEqual(tree(self.src), expected)
        self.assertFalse((self.src / fetch_versions.JOURNAL_NAME).exists())

    def test_subset_run_keeps_journal_for_unfinished_scope(self):
        """A one-collection run must not erase an unfinished full run's records (Codex P2 on PR #70)."""
        full = pathlib.Path(self.tmp.name) / "full2"
        full.mkdir()
        write_manifest(full, CAT2)
        self.assertEqual(run_versions(full, FakeHistory(), cat=CAT2)[0], 0)
        expected = tree(full)
        src = pathlib.Path(self.tmp.name) / "src2"
        src.mkdir()
        write_manifest(src, CAT2)
        with self.assertRaises(Killed):
            run_versions(src, FakeHistory(kill_after=2), cat=CAT2)
        only = FakeHistory()
        self.assertEqual(run_versions(src, only, "other", cat=CAT2)[0], 0)
        self.assertEqual(only.histories, ["4"])
        journal = json.loads((src / fetch_versions.JOURNAL_NAME).read_bytes())
        self.assertEqual(
            sorted(journal["done"]), ["other/act", "test/act", "test/decree"]
        )
        self.assertEqual(journal["scope"], ["other", "test"])
        rest = FakeHistory()
        self.assertEqual(run_versions(src, rest, cat=CAT2)[0], 0)
        self.assertEqual(rest.histories, ["3"])
        self.assertFalse((src / fetch_versions.JOURNAL_NAME).exists())
        self.assertEqual(tree(src), expected)

    def test_check_mode_ignores_journal(self):
        with self.assertRaises(Killed):
            run_versions(self.src, FakeHistory(kill_after=2))
        before = tree(self.src)
        journal = (self.src / fetch_versions.JOURNAL_NAME).read_bytes()
        check = FakeHistory()
        run_versions(self.src, check, "--check")
        self.assertEqual(check.bodies, ["1", "2", "3"])
        self.assertEqual(tree(self.src), before)
        self.assertEqual((self.src / fetch_versions.JOURNAL_NAME).read_bytes(), journal)


if __name__ == "__main__":
    unittest.main()
