# SPDX-License-Identifier: AGPL-3.0-only
import unittest

from tools.zensical_metrics import ENGINES, TARGETS, search, timing


class MetricsTests(unittest.TestCase):
    def test_ranks(self):
        rows = [dict(query=q, mkdocs=[], zensical=[]) for q in TARGETS]
        self.assertEqual(len(rows), 20)
        fish = next(row for row in rows if row["query"] == "어업권")
        url = "/kapa_skills/appraisal-practice-standards/assets/intangibles/asset-fishery-right/"
        fish["mkdocs"] = ["wrong/"] * 5 + [url]
        fish["zensical"] = [url + "other/", url + "source/index.html#section"]
        result = search(rows)
        self.assertEqual(result["ranks"]["어업권"], dict(mkdocs=None, zensical=2))
        self.assertEqual(result["zensical"]["MRR@5"], 0.025)
        with self.assertRaises(ValueError):
            search(rows[:-1])
        with self.assertRaises(ValueError):
            search(rows + rows[:1])

    def test_pair_by_round(self):
        rows = []
        for engine in ENGINES:
            for i in range(1, 6):
                cmd = [engine, "build"]
                rows.append((f"{engine}-{i}-clean", 10, cmd + ["--clean"]))
                seconds = i if engine == "mkdocs" else 6
                flags = ["--dirty"] if engine == "mkdocs" else []
                rows.append((f"{engine}-{i}-incremental", seconds, cmd + flags))
        result = timing(reversed(rows))
        self.assertEqual(result["incremental_z_over_m"]["rounds"], [6, 3, 2, 1.5, 1.2])
        for invalid in (
            rows[:-1],
            rows[:-1] + rows[:1],
            rows[:-1] + [(rows[-1][0], 1, ["zensical", "build", "--clean"])],
        ):
            with self.assertRaises(ValueError):
                timing(invalid)
