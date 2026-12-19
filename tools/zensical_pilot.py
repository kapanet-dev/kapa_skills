# SPDX-License-Identifier: AGPL-3.0-only
"""Build the Pages site or compare both engines in a disposable clone."""

import re
import subprocess
import sys
import tempfile
from html import escape, unescape
from pathlib import Path

import yaml
from mkdocs.utils.meta import get_data

from tools.site_hooks import edit_url

ROOT = Path(__file__).resolve().parents[1]
ACTION = re.compile(r'<a\b(?=[^>]*\brel="edit")[^>]*>.*?</a>', re.S)
HREF = re.compile(r'href="([^"]+)"')


def adapt(html, meta, repo):
    def replace(match):
        tag = match.group()
        href = HREF.search(tag)
        url = edit_url(meta, repo, unescape(href[1]))
        if url is None:
            return ""
        return tag[: href.start(1)] + escape(url) + tag[href.end(1) :]

    return ACTION.sub(replace, html)


def links(html):
    return [unescape(url) for url in HREF.findall(html) if "/edit/main/" in url]


def finalize(root, compare=False):
    baseline = root / "baseline"
    candidate = root / "site"
    repo = yaml.safe_load((root / "mkdocs.yml").read_text("utf8"))["repo_url"]
    # Keep the local index usable while the hub still links back to it.
    for output in candidate.rglob("*.html"):
        html = output.read_text("utf8")
        nav = html.partition('class="kapa-skills-nav"')[2].partition("</nav>")[0]
        if HREF.findall(nav) != [
            "https://kapanet-dev.github.io/skills/",
            "https://kapanet-dev.github.io/kapa_skills/docs/PRACTITIONER/",
            "https://kapanet-dev.github.io/",
        ]:
            raise ValueError(f"{output}: missing or incorrect skills navigation")
    pages = set()
    hidden = changed = 0
    for source in (root / ".site-src").rglob("*.md"):
        path = source.relative_to(root / ".site-src")
        page = (
            path.parent / "index.html"
            if path.name == "index.md"
            else path.with_suffix("") / "index.html"
        )
        pages.add(page)
        _, meta = get_data(source.read_text("utf8"))
        output = candidate / page
        original = output.read_text("utf8")
        result = adapt(original, meta, repo)
        expected = links(original)
        if len(expected) != 1:
            raise ValueError(f"{page}: expected one source action")
        target = edit_url(meta, repo, expected[0])
        expected = [target] if target else []
        if compare:
            expected = links((baseline / page).read_text("utf8"))
        if links(result) != expected:
            raise ValueError(f"{page}: {links(result)} != {expected}")
        hidden += not expected
        if result != original:
            changed += 1
            output.write_text(result, encoding="utf8")
    for directory in [baseline, candidate] if compare else [candidate]:
        actual = {p.relative_to(directory) for p in directory.rglob("index.html")}
        if not pages or pages != actual:
            raise ValueError(f"{directory}: page mismatch {pages ^ actual}")
    print(
        f"{len(pages)} pages matched, {changed} corrected, {hidden} without edit links"
    )


def preview():
    from functools import partial
    from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

    subprocess.run(
        [sys.executable, "-I", "-B", "tools/build_site.py", "--strict"],
        cwd=ROOT,
        check=True,
    )
    build(ROOT)
    handler = partial(SimpleHTTPRequestHandler, directory=str(ROOT / "site"))
    with ThreadingHTTPServer(("127.0.0.1", 8000), handler) as server:
        print("http://127.0.0.1:8000/", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


def main():
    if sys.argv[1:] == ["preview"]:
        preview()
        return
    if sys.argv[1:] == ["build"]:
        build(ROOT)
        return
    root = Path(tempfile.mkdtemp(prefix="skills-pilot-"))
    print(root, flush=True)

    def run(*args):
        subprocess.run(args, cwd=root, check=True)

    run("git", "clone", "--quiet", "--no-local", "--depth=1", str(ROOT), ".")
    run(sys.executable, "tools/build_site.py", "--strict")
    run(sys.executable, "-m", "mkdocs", "build", "--strict", "-d", "baseline")
    build(root, compare=True)


def build(root, compare=False):
    subprocess.run(
        [
            sys.executable,
            "-m",
            "zensical",
            "build",
            "--clean",
            "--strict",
            "-f",
            "mkdocs.yml",
        ],
        cwd=root,
        check=True,
    )
    finalize(root, compare)


if __name__ == "__main__":
    main()
