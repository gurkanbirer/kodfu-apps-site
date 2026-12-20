#!/usr/bin/env python3
"""Send the Sparkwise pages that changed in a release to IndexNow (Bing and the other engines that share it; Google does not
use IndexNow). Called by deploy/deploy.sh after `deploy.sh sparkwise`; see docs/deployment.md, "IndexNow".

    python3 tools/indexnow.py <previous commit> <new commit> [--dry-run]

A page counts as changed when its entry in src/lastmod.json (content hash per URL) differs between the two commits, or is
new. Only URLs in the new sitemap are sent, at most 100. This script never fails a deploy: every problem is printed and it
exits 0. It is quick: one HTTPS request with a 10-second timeout."""
import json
import os
import re
import subprocess
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOST = "sparkwiseapp.co.uk"


def at(commit, path):
    r = subprocess.run(["git", "-C", ROOT, "show", f"{commit}:{path}"], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def main(argv):
    if len(argv) < 3:
        print("indexnow: usage: indexnow.py <previous commit> <new commit> [--dry-run]")
        return
    prev, new, dry = argv[1], argv[2], "--dry-run" in argv
    m = re.search(r'indexnow_key="([0-9a-f]{32})"', at(new, "tools/build.py") or "")
    if not m:
        print("indexnow: no key in tools/build.py, nothing sent")
        return
    key = m.group(1)
    sitemap = at(new, "sparkwise/sitemap.xml") or ""
    live = set(re.findall(r"<loc>(https://sparkwiseapp\.co\.uk/[^<]*)</loc>", sitemap))
    try:
        after = json.loads(at(new, "src/lastmod.json") or "{}")
        before = json.loads(at(prev, "src/lastmod.json") or "{}") if prev else {}
    except ValueError as e:
        print(f"indexnow: cannot read src/lastmod.json ({e}), nothing sent")
        return
    changed = sorted(u for u, v in after.items() if u in live and (before.get(u) or {}).get("hash") != v.get("hash"))[:100]
    if not changed:
        print("indexnow: no changed Sparkwise pages, nothing sent")
        return
    body = json.dumps({"host": HOST, "key": key, "keyLocation": f"https://{HOST}/{key}.txt", "urlList": changed}).encode()
    if dry:
        print(f"indexnow (dry run): would send {len(changed)} URLs: " + " ".join(changed))
        return
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body, method="POST",
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            print(f"indexnow: sent {len(changed)} URLs, HTTP {r.status}")
    except urllib.error.HTTPError as e:
        print(f"indexnow: HTTP {e.code} for {len(changed)} URLs (200 or 202 is success; 403 means the key file is not live yet)")
    except Exception as e:   # network trouble never stops a deploy
        print(f"indexnow: not sent ({e.__class__.__name__}: {e})")


if __name__ == "__main__":
    try:
        main(sys.argv)
    except Exception as e:
        print(f"indexnow: skipped ({e.__class__.__name__}: {e})")
    sys.exit(0)
