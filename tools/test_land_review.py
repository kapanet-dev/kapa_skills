# SPDX-License-Identifier: AGPL-3.0-only
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SHEET = "docs/LAND-CASE-REVIEW.md"


class LandReviewTests(unittest.TestCase):
    def setUp(self):
        self.sheet = (ROOT / SHEET).read_text(encoding="utf-8")
        self.rows = [
            [cell.strip() for cell in line.strip("|").split("|")]
            for line in self.sheet.splitlines()
            if line.startswith("|")
        ]

    def test_sheet(self):
        self.assertIn(f"]({SHEET})", (ROOT / "README.md").read_text(encoding="utf-8"))
        factors = "가격시점 공법상제한 환경 접근 형상 규모 도로조건".split()
        rows = self.rows[2:9]
        self.assertEqual([r[0].replace(" ", "") for r in rows], factors)
        for row in rows:
            self.assertEqual(len(row), 5)
        for term in ["결측", "사정보정", "시점수정", "배분 가능성", "결론을 유보"]:
            self.assertIn(term, self.sheet)

    def test_signed_sensitivity(self):
        examples = self.rows[-3:]
        base = int(examples[0][1])
        self.assertGreater(base, 0)
        for _, price, delta, rate in examples:
            self.assertEqual(int(price) - base, int(delta))
            self.assertEqual(int(delta) * 100, int(rate.removesuffix("%")) * base)
        self.assertGreater(int(examples[1][2]), 0)
        self.assertLess(int(examples[2][2]), 0)


if __name__ == "__main__":
    unittest.main()
