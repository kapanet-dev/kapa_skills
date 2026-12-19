# SPDX-License-Identifier: AGPL-3.0-only
"""Offline scoring for the isolated Skills pilot."""

import argparse
import json
import math
import re
from pathlib import Path
from statistics import mean, median
from urllib.parse import urlsplit

ENGINES = ("mkdocs", "zensical")
TARGETS = dict(
    zip(
        "권리금 스티그마 실질임대료 공장재단 기계기구류 광업재단 비상장채권 기업가치 어업권 영업권 "
        "지식재산권 광업권 상장주식 항공기 건설기계 동산 선박 자동차 집합건물 토지".split(),
        "key-money noise-value-loss rent factory-foundation machinery mining-foundation bond "
        "enterprise-value fishery-right goodwill intellectual-property mining-right stock "
        "aircraft construction-machinery movable ship vehicle condominium land".split(),
        strict=True,
    )
)


def page(url):
    path = urlsplit(url).path.removesuffix("/index.html").strip("/")
    return path.removeprefix("kapa_skills/")


def search(rows):
    targets = {}
    root = Path(__file__).resolve().parents[1]
    for skill in (root / "appraisal-practice-standards" / "assets").rglob("SKILL.md"):
        targets[skill.parent.name] = skill.parent.relative_to(root).as_posix()
    ranks = {}
    for row in rows:
        query = row["query"]
        if query in ranks:
            raise ValueError(query)
        target = targets["asset-" + TARGETS[query]]
        accepted = {target, target + "/SKILL", target + "/source"}
        ranks[query] = {}
        for engine in ENGINES:
            urls = row[engine]
            if not isinstance(urls, list) or not all(
                isinstance(u, str) and page(u) for u in urls
            ):
                raise ValueError(query)
            ranks[query][engine] = next(
                (i for i, url in enumerate(urls[:5], 1) if page(url) in accepted), None
            )
    if ranks.keys() != TARGETS.keys():
        raise ValueError(TARGETS.keys() - ranks.keys())
    report = {"ranks": ranks}
    for engine in ENGINES:
        values = [pair[engine] for pair in ranks.values()]
        report[engine] = {
            "hits@5": sum(bool(v) for v in values),
            "MRR@5": mean(1 / v if v else 0 for v in values),
        }
    return report


def timing(rows):
    samples = {}
    for tag, seconds, command in rows:
        if not re.fullmatch(r"(mkdocs|zensical)-[1-5]-(clean|incremental)", tag):
            raise ValueError(tag)
        engine, _, mode = tag.split("-")
        flags = (
            ["--clean"]
            if mode == "clean"
            else ["--dirty"]
            if engine == "mkdocs"
            else []
        )
        executable = re.split(r"[/\\]", command[0])[-1].removesuffix(".exe")
        if executable != engine or command[1:] != ["build", *flags]:
            raise ValueError(tag)
        if (
            tag in samples
            or type(seconds) not in (int, float)
            or not math.isfinite(seconds)
            or seconds <= 0
        ):
            raise ValueError(tag)
        samples[tag] = seconds
    if len(samples) != 20:
        raise ValueError("expected five complete rounds")
    result = {}
    for engine in ENGINES:
        clean = [samples[f"{engine}-{i}-clean"] for i in range(1, 6)]
        warm = [samples[f"{engine}-{i}-incremental"] for i in range(1, 6)]
        result[engine] = {
            "clean_s": median(clean),
            "incremental_s": median(warm),
            "median_incremental_over_clean": median(w / c for w, c in zip(warm, clean)),
        }
    ratios = [
        samples[f"zensical-{i}-incremental"] / samples[f"mkdocs-{i}-incremental"]
        for i in range(1, 6)
    ]
    result["incremental_z_over_m"] = {"rounds": ratios, "median": median(ratios)}
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["search", "timing"])
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    evaluate = search if args.mode == "search" else timing
    print(
        json.dumps(
            evaluate(map(json.loads, args.file.read_text("utf8").splitlines())),
            ensure_ascii=False,
            indent=2,
        )
    )
