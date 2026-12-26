#!/usr/bin/env python3
# Description: Writes redirect pages so old links to moved pages keep working on the site.
"""generate_redirects.py: write redirect pages for moved guides.

Run after `zensical build`. For every old address in redirects.yml it writes a
tiny HTML page into site/ that forwards the browser to the page's new address,
keeping any #section in the link. GitHub Pages has no server-side redirects,
so this is the standard way to keep old links working.
"""
import argparse
import html
import json
from pathlib import Path
from urllib.parse import urlparse

import yaml

TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Moved: {title}</title>
<link rel="canonical" href="{url}">
<meta name="robots" content="noindex">
<meta http-equiv="refresh" content="0; url={url}">
<script>location.replace({url_js} + location.hash);</script>
</head>
<body>
<p>This page has moved to <a href="{url}">{title}</a>.</p>
</body>
</html>
"""


def built_url(site: Path, base: str, page_md: str) -> str:
    """The URL the build gave a .md page (directory or .html style)."""
    stem = page_md[:-3] if page_md.endswith(".md") else page_md
    if stem == "index":
        return base
    if (site / stem / "index.html").exists():
        return base + stem + "/"
    if (site / f"{stem}.html").exists():
        return base + stem + ".html"
    raise SystemExit(f"redirect target not built: {page_md}")


def write_redirect(site: Path, old_stem: str, url: str, title: str) -> int:
    page = TEMPLATE.format(url=html.escape(url), url_js=json.dumps(url), title=html.escape(title))
    written = 0
    # Cover both URL styles for the old address: /old/ and /old.html
    for path in (site / old_stem / "index.html", site / f"{old_stem}.html"):
        if path.exists():
            raise SystemExit(f"refusing to overwrite a real page: {path}")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(page, encoding="utf-8")
        written += 1
    return written


def main() -> None:
    parser = argparse.ArgumentParser(description="Write redirect pages for moved guides.")
    parser.add_argument("site", nargs="?", default="site", help="Built site directory (default: site)")
    parser.add_argument("--config", default="redirects.yml", help="Path to redirects YAML file (default: redirects.yml)")
    parser.add_argument("--mkdocs", default="mkdocs.yml", help="Path to mkdocs.yml (default: mkdocs.yml)")
    args = parser.parse_args()

    site = Path(args.site)
    config = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))
    base = urlparse(yaml.safe_load(
        "\n".join(line for line in Path(args.mkdocs).read_text(encoding="utf-8").splitlines() if line.startswith("site_url:"))
    )["site_url"]).path.rstrip("/") + "/"

    count = 0
    for old, new in (config.get("pages") or {}).items():
        count += write_redirect(site, old[:-3], built_url(site, base, new), Path(new).stem.replace("-", " "))
    for old, new in (config.get("folders") or {}).items():
        target = base + (new.strip("/") + "/" if new.strip("/") else "")
        count += write_redirect(site, old.rstrip("/"), target, new.strip("/").replace("-", " ") or "home page")
    print(f"wrote {count} redirect pages")


if __name__ == "__main__":
    main()
