#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Generate both plugin catalogs and the installed plugin copies from one approved source.

usage: python -I tools/plugin_catalogs.py [--check] [--base REF]
  (no option) write every generated file
  --check     fail if any generated file differs from the approved source (packaging/)
  --base REF  also fail if a package changed without a higher version than at REF

Approved source (hand-edited, reviewed): packaging/catalog.json, packaging/skills/<name>/SKILL.md,
packaging/bootstrap/entry.py. Everything below is generated and must not be edited by hand:
  .claude-plugin/marketplace.json, .agents/plugins/marketplace.json, plugins/**,
  packaging/packages.lock.json (per-package file SHA-256, version and package digest).

Package digest = SHA-256 of encode({"files": {path: sha256}, "name": ..., "version": ...}) with
encode = sorted keys, ASCII, compact separators. The U4 host trial recomputes it from an
immutable checkout and from the installed copy. Catalogs use relative plugin paths, so no
file here names its own commit (no self-SHA cycle); users pin the marketplace by tag/commit.
"""

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
SOURCE = "packaging/catalog.json"
LOCK = "packaging/packages.lock.json"
CLAUDE_CATALOG = ".claude-plugin/marketplace.json"
CODEX_CATALOG = ".agents/plugins/marketplace.json"
GENERATED_DIRS = ("plugins", ".claude-plugin", ".agents/plugins")
HOSTS = {"claude-code", "codex"}
MCP_ARGS = ["-I", "-B", "${CLAUDE_PLUGIN_ROOT}/entry.py"]
REPO_URL = "https://github.com/kapanet-dev/kapa_skills"
LICENSE = "AGPL-3.0-only"
VERSION = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")
NAME = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
HEX = re.compile(r"[0-9a-f]{64}")
LINK = re.compile(
    r"https://github\.com/kapanet-dev/kapa_skills/(?:blob|tree)/([^/\s)]+)/([^\s)#]+)"
)
NETWORK_IMPORTS = {
    "socket",
    "ssl",
    "urllib",
    "http",
    "ftplib",
    "smtplib",
    "subprocess",
    "asyncio",
}


def encode(obj):
    return json.dumps(
        obj, sort_keys=True, ensure_ascii=True, separators=(",", ":"), allow_nan=False
    ).encode()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def pretty(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def package_digest(name, version, files):
    """files: {relative posix path inside the plugin root: sha256}."""
    return sha(encode({"files": files, "name": name, "version": version}))


def need(ok, message, errors):
    if not ok:
        errors.append(message)
    return ok


def load_source(root):
    """Validate the approved rows. Returns (catalog, errors)."""
    errors = []
    c = json.loads((root / SOURCE).read_text(encoding="utf-8"))
    need(
        set(c) == {"schema", "marketplace", "release", "plugins", "runtime"}
        and c["schema"] == 1,
        "catalog fields",
        errors,
    )
    m, rel, rt = c.get("marketplace", {}), c.get("release", {}), c.get("runtime", {})
    need(
        set(m) == {"name", "display_name", "owner", "description"}
        and NAME.fullmatch(m.get("name", "")),
        "marketplace fields",
        errors,
    )
    need(
        set(rel) == {"version", "tag_prefix"}
        and VERSION.fullmatch(rel.get("version", ""))
        and rel.get("tag_prefix") == "plugin-v",
        "release fields",
        errors,
    )
    need(
        set(rt) == {"release", "payload_sha256"}
        and (rt.get("release") is None) == (rt.get("payload_sha256") is None),
        "runtime fields",
        errors,
    )
    if rt.get("release") is not None:
        r = rt["release"]
        need(
            type(r) is dict
            and set(r) == {"repo", "tag", "commit"}
            and r["repo"] == "kapanet-dev/kapa_mcp"
            and re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", r["tag"])
            and re.fullmatch("[0-9a-f]{40}", r["commit"])
            and HEX.fullmatch(rt["payload_sha256"] or ""),
            "runtime release identity",
            errors,
        )
    plugins = c.get("plugins", [])
    need(
        type(plugins) is list
        and {p.get("host") for p in plugins} == HOSTS
        and len(plugins) == len(HOSTS),
        "one plugin per host",
        errors,
    )
    roots = set()
    for p in plugins:
        need(
            set(p) == {"host", "name", "root", "description", "skills", "mcp"}
            and NAME.fullmatch(p.get("name", ""))
            and re.fullmatch(r"plugins/[a-z0-9-]+", p.get("root", ""))
            and p.get("description")
            and type(p.get("skills")) is list
            and p["skills"]
            and all(NAME.fullmatch(s) for s in p["skills"]),
            f"plugin row {p.get('host')}",
            errors,
        )
        need(
            p.get("mcp") is (p.get("host") == "claude-code"),
            f"MCP only in the Claude Code package ({p.get('host')})",
            errors,
        )
        need(p.get("root") not in roots, "duplicate plugin root", errors)
        roots.add(p.get("root"))
    return c, errors


def skill_bytes(root, name):
    return (root / "packaging/skills" / name / "SKILL.md").read_bytes()


def build(root=ROOT):
    """Return ({relative path: bytes} for every generated file, errors)."""
    c, errors = load_source(root)
    if errors:
        return {}, errors
    m, version, rt = c["marketplace"], c["release"]["version"], c["runtime"]
    out = {}
    by_host = {p["host"]: p for p in c["plugins"]}
    author = {"name": m["owner"]}
    for host, p in sorted(by_host.items()):
        base = p["root"]
        files = {}
        for s in p["skills"]:
            files[f"skills/{s}/SKILL.md"] = skill_bytes(root, s)
        common = dict(
            name=p["name"],
            version=version,
            description=p["description"],
            author=author,
            homepage=REPO_URL,
            repository=REPO_URL,
            license=LICENSE,
        )
        if host == "claude-code":
            files[".claude-plugin/plugin.json"] = pretty(
                dict(
                    common,
                    userConfig={
                        "python": {
                            "type": "string",
                            "title": "Python 3.12",
                            "description": "Absolute path of a Python 3.12 interpreter (no PATH search)",
                            "required": True,
                            "sensitive": False,
                        }
                    },
                )
            )
            files[".mcp.json"] = pretty(
                {
                    "mcpServers": {
                        "kapa": {"command": "${user_config.python}", "args": MCP_ARGS}
                    }
                }
            )
            files["entry.py"] = (root / "packaging/bootstrap/entry.py").read_bytes()
            files["runtime.json"] = pretty(
                dict(
                    schema=1, release=rt["release"], payload_sha256=rt["payload_sha256"]
                )
            )
        else:
            files[".codex-plugin/plugin.json"] = pretty(
                dict(
                    common,
                    skills="./skills/",
                    interface={
                        "displayName": m["display_name"],
                        "shortDescription": p["description"],
                        "developerName": m["owner"],
                        "category": "Productivity",
                    },
                )
            )
        for rel, raw in files.items():
            out[f"{base}/{rel}"] = raw
    claude, codex = by_host["claude-code"], by_host["codex"]
    out[CLAUDE_CATALOG] = pretty(
        {
            "name": m["name"],
            "owner": author,
            "description": m["description"],
            "plugins": [
                {
                    "name": claude["name"],
                    "source": "./" + claude["root"],
                    "description": claude["description"],
                    "version": version,
                    "author": author,
                    "license": LICENSE,
                    "category": "productivity",
                }
            ],
        }
    )
    out[CODEX_CATALOG] = pretty(
        {
            "name": m["name"],
            "interface": {"displayName": m["display_name"]},
            "plugins": [
                {
                    "name": codex["name"],
                    "source": {"source": "local", "path": "./" + codex["root"]},
                    "policy": {
                        "installation": "AVAILABLE",
                        "authentication": "ON_INSTALL",
                    },
                    "category": "Productivity",
                }
            ],
        }
    )
    packages = {}
    for host, p in sorted(by_host.items()):
        prefix = p["root"] + "/"
        files = {
            k[len(prefix) :]: sha(v)
            for k, v in sorted(out.items())
            if k.startswith(prefix)
        }
        packages[f"{host}/{p['name']}"] = dict(
            name=p["name"],
            version=version,
            root=p["root"],
            files=files,
            sha256=package_digest(p["name"], version, files),
        )
    out[LOCK] = pretty(
        {
            "schema": 1,
            "tag": c["release"]["tag_prefix"] + version,
            "runtime": rt,
            "packages": packages,
        }
    )
    errors += check_sources(root, c)
    return out, errors


def check_sources(root, c):
    """Packaged skills: same full checks as canonical skills, pinned links, no network in the bootstrap."""
    errors = []
    sys.path.insert(0, str(root / "tools"))
    import validate  # shared per-skill checks

    tag = c["release"]["tag_prefix"] + c["release"]["version"]
    canonical = {p.parent.name for p in validate.skill_files(root)}
    for p in c["plugins"]:
        for s in p["skills"]:
            f = root / "packaging/skills" / s / "SKILL.md"
            if not need(f.is_file(), f"missing packaged skill {s}", errors):
                continue
            validate.check_skill(f, root, errors, {})
            validate.check_maintenance_terms(f, root, errors)
            need(
                s not in canonical,
                f"packaged skill name {s} collides with a canonical skill",
                errors,
            )
            text = f.read_text(encoding="utf-8")
            for ref, path in LINK.findall(text):
                need(ref == tag, f"{s}: link pinned to {ref}, expected {tag}", errors)
                need((root / path).exists(), f"{s}: linked path {path} missing", errors)
            need(
                re.search(r"\]\((?![a-z]+:)", text) is None,
                f"{s}: relative links break in an installed copy",
                errors,
            )
    import ast

    tree = ast.parse(
        (root / "packaging/bootstrap/entry.py").read_text(encoding="utf-8")
    )
    imported = {
        a.name.split(".")[0]
        for n in ast.walk(tree)
        if isinstance(n, ast.Import)
        for a in n.names
    }
    imported |= {
        n.module.split(".")[0]
        for n in ast.walk(tree)
        if isinstance(n, ast.ImportFrom) and n.module
    }
    need(
        not imported & NETWORK_IMPORTS,
        f"bootstrap must not import {sorted(imported & NETWORK_IMPORTS)}",
        errors,
    )
    return errors


def on_disk(root):
    found = {}
    for d in GENERATED_DIRS:
        for f in sorted((root / d).rglob("*")) if (root / d).exists() else []:
            if f.is_file() and "__pycache__" not in f.parts:
                found[f.relative_to(root).as_posix()] = f.read_bytes()
    if (root / LOCK).is_file():
        found[LOCK] = (root / LOCK).read_bytes()
    return found


def check(root=ROOT):
    want, errors = build(root)
    if errors:
        return errors
    have = on_disk(root)
    for rel in sorted(set(want) | set(have)):
        if rel not in have:
            errors.append(f"{rel}: missing generated file")
        elif rel not in want:
            errors.append(
                f"{rel}: not generated from packaging/ (remove it or add it to the approved source)"
            )
        elif have[rel] != want[rel]:
            errors.append(
                f"{rel}: differs from the approved source (run tools/plugin_catalogs.py)"
            )
    return errors


def version_key(v):
    return tuple(int(x) for x in v.split("."))


def bump_errors(old, new):
    """A changed package needs a higher version; versions never go down."""
    errors = []
    for key, pkg in new.get("packages", {}).items():
        prev = old.get("packages", {}).get(key)
        if prev is None:
            continue
        if version_key(pkg["version"]) < version_key(prev["version"]):
            errors.append(
                f"{key}: version decreased {prev['version']} -> {pkg['version']}"
            )
        elif pkg["sha256"] != prev["sha256"] and pkg["version"] == prev["version"]:
            errors.append(
                f"{key}: package changed without a version bump ({pkg['version']})"
            )
    return errors


def base_lock(root, ref):
    r = subprocess.run(
        ["git", "-C", str(root), "show", f"{ref}:{LOCK}"], capture_output=True
    )
    return json.loads(r.stdout) if r.returncode == 0 else {}


def write(root=ROOT):
    want, errors = build(root)
    if errors:
        return errors
    for rel in set(on_disk(root)) - set(want):
        (root / rel).unlink()
    for rel, raw in want.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.is_file() or path.read_bytes() != raw:
            path.write_bytes(raw)
    return []


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--base")
    a = ap.parse_args(argv)
    errors = check() if a.check else write()
    if a.base and not errors:
        new = json.loads((ROOT / LOCK).read_text(encoding="utf-8"))
        errors += bump_errors(base_lock(ROOT, a.base), new)
    for e in errors:
        print("ERROR", e)
    print(f"plugin catalogs: errors: {len(errors)}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
