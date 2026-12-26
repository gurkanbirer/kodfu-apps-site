#!/usr/bin/env python3
"""How much a visitor has to read on a page before opening anything (owner 26/12/2026: "her yerden bilgi fışkırıyor"; the pattern is
in docs/seo-strategy.md, "Sparkwise page pattern"). No dependencies, reads the built pages.

    python3 tools/page_words.py [sparkwise]     # every page of the site, longest first, with the pages that already follow the pattern

tools/build.py calls problems() for a page with meta `layout: tool` or `layout: info` and stops when it is over its limit.
Counted: <main>. Not counted: what is inside a closed <details> (its summary is), the element after <details class="next">, which
opens with it, what shows only after an answer (UNSEEN), and the tool itself (TOOL)."""
import glob
import os
import re
import sys
from html.parser import HTMLParser

LIMITS = {"tool": 400, "info": 800}     # words a visitor sees without opening anything, the tool itself not counted; aim for 300 and 700
MAX_BLOCKS = 5                          # visible headings of the second level
MAX_LEAD = 30                           # words of the one sentence under the h1
TOOL = {"mm-list", "mm-bar", "cases"}   # the questions of a mock, the fault trainer
UNSEEN = {"reveal", "mm-end", "print-only"}   # shown only after an answer or on paper
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
WORD = re.compile(r"[A-Za-z0-9£][^\s]*")


class Reader(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.seen, self.total, self.h2, self.lead, self.hide_next = [], 0, 0, 0, "", None

    def handle_starttag(self, tag, attrs):
        if tag in VOID:
            return
        a = dict(attrs)
        cls = set((a.get("class") or "").split())
        up = self.stack[-1] if self.stack else dict(main=False, hidden=False, lead=False, closed=False)
        depth = len(self.stack)
        hidden = up["hidden"] or bool(cls & (TOOL | UNSEEN)) or tag in ("script", "style") or self.hide_next == depth or (up["closed"] and tag != "summary")
        if self.hide_next == depth:
            self.hide_next = None
        self.stack.append(dict(tag=tag, main=up["main"] or tag == "main", hidden=hidden, lead=up["lead"] or "lead" in cls, words=tag not in ("script", "style"),
                               closed=tag == "details" and "open" not in a, next="next" in cls))
        if tag == "h2" and self.stack[-1]["main"] and not hidden and not any(x["tag"] == "summary" for x in self.stack):
            self.h2 += 1

    def handle_endtag(self, tag):
        while self.stack:
            x = self.stack.pop()
            if x["tag"] == tag:
                if x["closed"] and x["next"]:
                    self.hide_next = len(self.stack)
                return

    def handle_data(self, data):
        if not self.stack or not self.stack[-1]["main"] or not self.stack[-1]["words"]:
            return
        n = len(WORD.findall(data))
        self.total += n
        if not self.stack[-1]["hidden"] and not (self.stack[-1]["closed"]):
            self.seen += n
            if self.stack[-1]["lead"]:
                self.lead += data


def read(doc):
    r = Reader()
    r.feed(doc)
    return r


def problems(layout, doc):
    """What a page with this layout has too much of, as a list of sentences (empty: it follows the pattern)."""
    if layout not in LIMITS:
        return [f"unknown layout '{layout}': use {' or '.join(LIMITS)}"]
    r, out = read(doc), []
    if r.seen > LIMITS[layout]:
        out.append(f"{r.seen} words are visible without opening anything, the limit is {LIMITS[layout]}: cut or fold")
    if r.h2 > MAX_BLOCKS:
        out.append(f"{r.h2} visible blocks (h2), the limit is {MAX_BLOCKS}")
    lead = re.sub(r"\s+", " ", r.lead).strip()
    if len(WORD.findall(lead)) > MAX_LEAD or len(re.findall(r"[.!?](?:\s|$)", lead)) > 1:
        out.append(f"the lead is more than one sentence of {MAX_LEAD} words: {lead[:80]!r}")
    return out


def main(site):
    root = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), site)
    rows = []
    for f in glob.glob(os.path.join(root, "**", "index.html"), recursive=True):
        doc = open(f, encoding="utf-8").read()
        if 'http-equiv="refresh"' in doc:
            continue
        r = read(doc)
        rows.append((r.seen, r.total, r.h2, "short" if re.search(r'<body class="[^"]*\bshort\b', doc) else "", "/" + os.path.relpath(os.path.dirname(f), root).replace(".", "") + "/"))
    print("seen  total  h2  layout  page")
    for seen, total, h2, layout, page in sorted(rows, reverse=True):
        print(f"{seen:5} {total:6} {h2:3}  {layout:6}  {page.replace('//', '/')}")
    seen = sorted(r[0] for r in rows)
    print(f"{len(rows)} pages, median {seen[len(seen) // 2]} words seen, {sum(1 for r in rows if r[3])} with the short layout")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "sparkwise")
