# SPDX-License-Identifier: AGPL-3.0-only
import unittest

from tools.zensical_pilot import adapt, links


class PilotTests(unittest.TestCase):
    repo = "https://github.com/example/project/"
    action = '<a href="staged" rel="edit">\n<svg></svg></a>'
    body = '<a href="staged">body</a>'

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
