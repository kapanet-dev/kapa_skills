# SPDX-License-Identifier: AGPL-3.0-only
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lawgo


class ArticleTitleTests(unittest.TestCase):
    def test_article_fields(self):
        cases = [
            ("제1조(목적) 이 법은", "1", "목적", ["이 법은"], False),
            # Preserve the existing split at the first closing parenthesis.
            (
                "제2조의3 (토지(대지) 및 건물(주택)) ① 본문(예시)",
                "2의3",
                "토지(대지",
                ["및 건물(주택)) ① 본문(예시)"],
                False,
            ),
            ("제3조 삭제", "3", "", ["삭제"], True),
            ("제4조 ① 본문", "4", "", ["① 본문"], False),
            ("제5조(정의)", "5", "정의", [], False),
        ]
        for text, key, title, lines, deleted in cases:
            with self.subTest(text=text):
                page = f'<div class="lawcon"><p>{text}</p></div></div>'
                (article,) = lawgo.parse(page)["articles"]
                self.assertEqual(
                    (
                        article["key"],
                        article["title"],
                        article["lines"],
                        article["deleted"],
                    ),
                    (key, title, lines, deleted),
                )


if __name__ == "__main__":
    unittest.main()
