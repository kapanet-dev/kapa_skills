# SPDX-License-Identifier: AGPL-3.0-only
"""Select offline checks and the PR site build."""

import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
GROUPS = ("standards", "laws", "validation", "tests", "comparisons")


def select_checks(paths, force_reason=None):
    flags = dict.fromkeys(GROUPS, False)
    reasons = set()
    if force_reason:
        return dict.fromkeys(flags, True), {force_reason}
    for path in paths:
        # Any path can be a Markdown link target (for example LICENSE).
        flags["validation"] = True
        reasons.add("changed path may be a link target")
        name = path.rsplit("/", 1)[-1]
        if (
            path.startswith(
                (
                    "comparisons/",
                    "docs/comparisons/",
                    "sources/laws/",
                    "sources/appraisal-practice-standards/",
                    "tools/laws/",
                )
            )
            or path.endswith(("/source.md", "/SKILL.md", "/relations.json"))
            or path
            in {
                ".gitattributes",
                "mkdocs.yml",
                "docs/PRACTITIONER.md",
                "docs/graph.json",
                "docs/law-index.json",
                "docs/comparison-index.json",
                "tools/comparisons.py",
                "tools/comparisons.schema.json",
                "tools/check_land_baseline.py",
                "tools/land_router.py",
                "tools/comparison_tests.py",
                "tools/ci_changes.py",
                "tools/ci_base.sh",
                "tools/graph.py",
                "tools/relations.py",
                "tools/relations.schema.json",
                "tools/validate.py",
                "tools/build_site.py",
                "tools/split_standard.py",
                ".github/workflows/ci.yml",
                "appraisal-practice-standards/workflows/workflow-appraisal/facets.md",
                "appraisal-practice-standards/workflows/lookup-clause/terms.md",
            }
        ):
            flags["comparisons"] = True
            reasons.add("land comparison sources, registry, links, or tests changed")
        # Shared helpers/configuration can affect both generators.
        known_tools = {
            "tools/split_standard.py",
            "tools/graph.py",
            "tools/validate.py",
            "tools/markdown_prose.py",
            "tools/laws/build_laws.py",
            "tools/laws/build_index.py",
        }
        shared_tool = (
            path.startswith("tools/")
            and path not in known_tools
            and not (name.startswith("test_") and name.endswith(".py"))
        )
        if (
            path.startswith(".github/workflows/")
            or "manifest" in name.lower()
            or shared_tool
        ):
            flags.update({group: True for group in GROUPS if group != "comparisons"})
            reasons.add("workflow, manifest, or shared tool changed")
        if (
            path.startswith("appraisal-practice-standards/")
            or path == "tools/split_standard.py"
        ):
            flags["standards"] = flags["validation"] = True
            reasons.add("standard generation inputs")
        # Law B-layer generation parses the standard source and imports its parser.
        if (
            path.startswith("sources/appraisal-practice-standards/")
            or path == "tools/split_standard.py"
        ):
            flags["standards"] = flags["laws"] = flags["validation"] = True
            reasons.add("standard source/parser also feeds law citations")
        if (
            path.startswith(("laws/", "sources/laws/", "tools/laws/"))
            or path == "docs/law-index.json"
        ):
            flags["laws"] = flags["validation"] = True
            reasons.add("law generation inputs")
        # Standard references use lawindex, which reads law JSON and topic assignments.
        if path.startswith(("sources/laws/", "tools/laws/")):
            flags["standards"] = True
            reasons.add("law data/tools also feed standard references")
        if (
            path.endswith(".md")
            or path.startswith(("rules/", "00-"))
            or path
            in {
                "docs/law-index.json",
                "tools/graph.py",
                "tools/validate.py",
                "tools/markdown_prose.py",
            }
        ):
            flags["validation"] = True
            reasons.add("Markdown, routing, or validation inputs")
        if path.startswith(("tools/", "sources/laws/")):
            flags["tests"] = True
            reasons.add("tool changes")
    return flags, reasons or {"no check-specific inputs changed"}


def main():
    if os.environ.get("CI_EVENT") == "pull_request":
        # A reachable base alone does not identify the tested PR merge tree.
        entries = pr_diff(os.environ, ROOT)
        flags, reasons = select_pr_checks(entries)
        whitespace_base = (
            os.environ["CI_BASE"]
            if entries is not None
            else subprocess.check_output(
                ["git", "hash-object", "-t", "tree", "--stdin"], cwd=ROOT, input=b""
            )
            .decode("ascii")
            .strip()
        )
        report(flags, reasons, whitespace_base)
        return
    resolved = dict(
        line.split("=", 1)
        for line in subprocess.check_output(
            ["bash", "tools/ci_base.sh"], cwd=ROOT, text=True
        ).splitlines()
    )
    base = resolved["base"]
    force_reason = (
        "no usable base, manual run, or rewritten history"
        if resolved["all"] == "true"
        else None
    )
    paths = []
    if not force_reason:
        try:
            result = subprocess.run(
                ["git", "diff", "--no-renames", "--name-only", "-z", f"{base}..HEAD"],
                cwd=ROOT,
                check=True,
                stdout=subprocess.PIPE,
            )
            paths = result.stdout.decode("utf-8", errors="surrogateescape").split("\0")
            paths = [path for path in paths if path]
        except (OSError, subprocess.CalledProcessError, UnicodeError):
            force_reason = "git diff failed; conservative fallback"
    flags, reasons = select_checks(paths, force_reason)
    report(flags, reasons, resolved["whitespace_base"])


def report(flags, reasons, whitespace_base):
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
        print(f"whitespace_base={whitespace_base}", file=output)
        for group, enabled in flags.items():
            print(f"{group}={str(enabled).lower()}", file=output)
    summary = "## CI check selection\n\n" + "\n".join(
        f"- {group}: {'run' if enabled else 'skip'}" for group, enabled in flags.items()
    )
    summary += (
        "\n- whitespace: selected unless no new commits (see resolver note)\n\nReason: "
        + "; ".join(sorted(reasons))
        + "\n"
    )
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as output:
        output.write(summary)
    print(summary)


def pr_diff(env, root):
    """Return raw diff records for the exact tested PR merge, or None if uncertain."""
    if env.get("CI_EVENT") != "pull_request":
        return None
    base, head = (env.get(key, "") for key in ("CI_BASE", "CI_PR_HEAD"))
    if not all(re.fullmatch("[0-9a-f]{40}", sha) for sha in (base, head)):
        return None

    def git(*args):
        return subprocess.check_output(["git", "--no-replace-objects", *args], cwd=root)

    try:
        parents = (
            git("rev-list", "--parents", "-n", "1", "HEAD").decode("ascii").split()
        )
        if parents[1:] != [base, head]:
            return None
        raw = git(
            "diff",
            "--no-ext-diff",
            "--no-textconv",
            "--no-renames",
            "--raw",
            "-z",
            base,
            "HEAD",
            "--",
        ).decode("utf-8")
        if not raw:
            return []
        if not raw.endswith("\0"):
            return None
        fields = raw[:-1].split("\0")
        return list(zip(fields[::2], fields[1::2], strict=True))
    except (OSError, subprocess.CalledProcessError, UnicodeError, ValueError):
        return None


def docs_build(entries):
    # The site ingests all non-hidden Markdown and selected images/JSON.
    # Even other tracked files may be link targets: ignore only changes to
    # contents of existing ordinary test code or raw law JSON, not moves,
    # additions/deletions, or type/mode changes.
    if entries is not None and all(
        meta.split()[:2] == [":100644", "100644"]
        and meta.endswith(" M")
        and re.fullmatch(r"tools/(?:laws/)?test_[^/]+\.py|sources/laws/.+\.json", path)
        for meta, path in entries
    ):
        return "skip"
    return "full"


def select_pr_checks(entries):
    return select_checks(
        [] if entries is None else [path for _, path in entries],
        "PR merge tree could not be resolved" if entries is None else None,
    )


def pr_impact():
    entries = pr_diff(os.environ, ROOT)
    flags, reasons = select_pr_checks(entries)
    report(flags, reasons, "" if entries is None else os.environ["CI_BASE"])
    value = docs_build(entries)
    print(f"PR impact: docs_build={value}")
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
        print(f"docs_build={value}", file=output)


if __name__ == "__main__":
    pr_impact() if sys.argv[1:] == ["--pr-impact"] else main()
