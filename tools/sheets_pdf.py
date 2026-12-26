#!/usr/bin/env python3
"""Make the PDF of every printable Sparkwise sheet (docs/deployment.md, "Printable sheets").

    SPARKWISE=<export of the app repo's committed state> python3 tools/sheets_pdf.py

Builds the site, prints each page that has a `.sheet` section with headless Chromium (Playwright; its own throwaway
profile, never a person's browser), checks that the sheet is exactly one A4 page (or the number in the
section's `data-pages`), writes src/sparkwise/sheets/<page>.pdf and sheets.json, then builds again so the check in sw_sheets()
runs. A PDF whose sheet has not changed is kept as it is; delete the file to make it again. Needs `pip install playwright` and its Chromium; the site
build itself does not. Commit src/sparkwise/sheets/ with the page.
"""
import glob
import json
import os
import re
import subprocess
import sys
import urllib.parse

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True   # no __pycache__ in the repo
sys.path.insert(0, os.path.join(ROOT, "tools"))
import build  # noqa: E402

HOST = "https://sparkwiseapp.co.uk"
OUT = os.path.join(ROOT, "sparkwise")
TYPES = {".html": "text/html; charset=utf-8", ".css": "text/css", ".svg": "image/svg+xml", ".js": "text/javascript", ".png": "image/png",
         ".webp": "image/webp"}


def site_build(**env):
    subprocess.run([sys.executable, os.path.join(ROOT, "tools", "build.py"), "sparkwise"], check=True, env=dict(os.environ, **env))


def serve(route):
    """The local build under the live address, so the links in the PDF are the live ones. Nothing goes to the network."""
    u = urllib.parse.urlparse(route.request.url)
    f = os.path.join(OUT, u.path.lstrip("/"))
    f = os.path.join(f, "index.html") if u.path.endswith("/") else f
    if f"{u.scheme}://{u.netloc}" != HOST or f.endswith("v.js") or not os.path.isfile(f):   # never the site's counter
        return route.abort()
    route.fulfill(status=200, content_type=TYPES.get(os.path.splitext(f)[1], "application/octet-stream"), body=open(f, "rb").read())


def chromium():
    """Playwright's own Chromium; if this Python's Playwright wants a version that is not downloaded, the newest one that is."""
    found = glob.glob(os.path.expanduser("~/Library/Caches/ms-playwright/chromium_headless_shell-*/*/*headless*shell"))
    return max(found, key=lambda f: int(re.search(r"shell-(\d+)", f).group(1)), default=None)


def main():
    site_build(SHEETS_PDF="making")
    made = {}
    os.makedirs(build.SHEETS_SRC, exist_ok=True)
    listed = os.path.join(build.SHEETS_SRC, "sheets.json")
    before = json.load(open(listed)) if os.path.exists(listed) else {}
    with sync_playwright() as p:
        want = p.chromium.executable_path
        browser = p.chromium.launch(executable_path=want if os.path.exists(want) else chromium())
        page = browser.new_context(color_scheme="light").new_page()
        page.route("**/*", serve)
        for f in sorted(glob.glob(os.path.join(OUT, "*", "index.html"))):
            doc = open(f, encoding="utf-8").read()
            key = build.sheet_key(doc)
            if not key:
                continue
            slug = os.path.basename(os.path.dirname(f))
            pages = int((re.search(r'<section class="[^"]*\bsheet\b[^>]*\bdata-pages="(\d+)"', doc) or [0, 1])[1])
            if before.get(slug) == key and os.path.exists(os.path.join(build.SHEETS_SRC, slug + ".pdf")):
                made[slug] = key
                continue
            page.goto(f"{HOST}/{slug}/")
            # A press on the sheet's own address in the PDF is told apart from other direct visits (utm tags, read in Vantage).
            page.evaluate("""s => document.querySelectorAll('.sheet-foot a[href], .sheet-top a[href]').forEach(a => {
                const u = new URL(a.href); if (u.hostname === location.hostname) {
                  u.search = '?utm_source=sheet-pdf&utm_medium=pdf&utm_campaign=' + s; a.href = u.href; } })""", slug)
            data = page.pdf(prefer_css_page_size=True, print_background=True, tagged=True)
            n = len(re.findall(rb"/Type\s*/Page\b(?!s)", data))
            if n != pages:
                raise SystemExit(f"{slug}: the sheet prints on {n} A4 pages, not {pages}; shorten it, or set data-pages and the page's own text")
            open(os.path.join(build.SHEETS_SRC, slug + ".pdf"), "wb").write(data)
            made[slug] = key
            print(f"{slug}.pdf: {n} page{'s' if n > 1 else ''}, {len(data) // 1024} KB")
        browser.close()
    for f in glob.glob(os.path.join(build.SHEETS_SRC, "*.pdf")):
        if os.path.basename(f)[:-4] not in made:
            os.remove(f)   # a sheet that no longer exists on the site
    with open(os.path.join(build.SHEETS_SRC, "sheets.json"), "w") as fh:
        json.dump(made, fh, indent=1, sort_keys=True)
        fh.write("\n")
    site_build()


if __name__ == "__main__":
    main()
