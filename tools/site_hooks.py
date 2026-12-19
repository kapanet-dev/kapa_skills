# SPDX-License-Identifier: AGPL-3.0-only
"""Point staged aliases at canonical GitHub sources; hide generated edit links."""


def edit_url(meta, repo_url, default):
    canonical = meta.get("edit_uri")
    if canonical is None:
        return default
    if canonical == "":
        return None
    return repo_url.rstrip("/") + "/edit/main/" + canonical


def on_page_context(context, page, config, nav):
    page.edit_url = edit_url(page.meta, config["repo_url"], page.edit_url)
    return context
