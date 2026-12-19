# SPDX-License-Identifier: AGPL-3.0-only
import unittest
from unittest.mock import patch

from tools import zensical_pilot as pilot

from tools.zensical_pilot import adapt, links


class PilotTests(unittest.TestCase):
    repo = "https://github.com/example/project/"
    action = '<a href="staged" rel="edit">\n<svg></svg></a>'
    body = '<a href="staged">body</a>'

    @patch("http.server.ThreadingHTTPServer")
    @patch.object(pilot, "build")
    @patch.object(pilot.subprocess, "run")
    def test_preview(self, run, build, server):
        with patch.object(pilot.sys, "argv", ["pilot", "preview"]):
            pilot.main()
        self.assertIn("--strict", run.call_args.args[0])
        self.assertTrue(run.call_args.kwargs["check"])
        build.assert_called_once_with(pilot.ROOT)
        address, handler = server.call_args.args
        self.assertEqual(address, ("127.0.0.1", 8000))
        self.assertEqual(handler.keywords["directory"], str(pilot.ROOT / "site"))
        server.reset_mock()
        build.side_effect = ValueError("invalid links")
        with self.assertRaises(ValueError):
            pilot.preview()
        server.assert_not_called()

    def test_alias(self):
        result = adapt(self.action + self.body, {"edit_uri": "README.md"}, self.repo)
        self.assertEqual(links(result), [self.repo + "edit/main/README.md"])
        self.assertTrue(result.endswith(self.body))

    def test_generated(self):
        self.assertEqual(
            adapt(self.action + self.body, {"edit_uri": ""}, self.repo), self.body
        )

    def test_default(self):
        for meta in ({}, {"edit_uri": None}):
            self.assertEqual(adapt(self.action, meta, self.repo), self.action)
