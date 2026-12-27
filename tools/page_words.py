#!/usr/bin/env python3
"""How much a visitor has to read on a page before opening anything (owner 26/12/2026: "her yerden bilgi fışkırıyor"; the pattern is
in docs/seo-strategy.md, "Sparkwise page pattern"). No dependencies, reads the built pages.

    python3 tools/page_words.py [sparkwise]     # every page of the site, longest first, with the pages that already follow the pattern
    python3 tools/page_words.py lost ewa-entry-test/ [more/] [commit]   # what the page said at that commit (default origin/main) and says no more:
                                                # read every line before a release (26/12/2026: a correction of the same day was lost in the shortening)
    python3 tools/page_words.py folded ewa-entry-test/ [more/]          # what people decide, book or pay by that stands in a closed fold only:
                                                # say it in one visible line (meta `before:`), the detail may stay folded (26/12/2026)

tools/build.py calls problems() for a page with meta `layout: tool` or `layout: info` and stops when it is over its limit.
Counted: <main>. Not counted: what is inside a closed <details> (its summary is), the element after <details class="next">, which
opens with it, what shows only after an answer (UNSEEN), and the tool itself (TOOL)."""
import glob
import html
import os
import re
import subprocess
import sys
from html.parser import HTMLParser

LIMITS = {"tool": 400, "info": 800}     # words a visitor sees without opening anything, the tool itself not counted; aim for 300 and 700
MAX_BLOCKS = 5                          # visible headings of the second level
MAX_LEAD = 30                           # words of the one sentence under the h1
TOOL = {"mm-list", "mm-bar", "cases", "qs-one", "route"}   # the questions of a mock, the fault trainer, the route checker
UNSEEN = {"reveal", "mm-end", "print-only"}   # shown only after an answer or on paper
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
WORD = re.compile(r"[A-Za-z0-9£][^\s]*")
TOOL.add("calc")   # the calculators on /max-zs/ and /cable-sizing-voltage-drop/ (27/12/2026)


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


RULE = re.compile(r"\b(must|only|not|never|cannot|no|need|needs|before|after|until|unless|closed|closes|ends|ask|allowed|free|renew|without)\b", re.I)


def text_of(doc):
    """The sentences of <main>, folds included, the tool not (its words have their own checks), in order."""
    m = re.search(r"<main.*?</main>", doc, re.S)
    t = re.sub(r"<(script|style|svg|form)\b.*?</\1>", " ", m.group(0) if m else doc, flags=re.S)
    t = re.sub(r"</?(?:p|li|h[1-6]|td|th|tr|dd|dt|div|section|summary|legend|label|ul|ol|table|details|figcaption|aside|small|span|a class)\b[^>]*>", "\n", t)
    t = html.unescape(re.sub(r"<[^>]+>", "", t)).replace("\u00a0", " ").replace("\u2019", "'")
    return [re.sub(r"\s+", " ", x).strip() for line in t.split("\n") for x in re.split(r"(?<=[.!?:;]) (?=[A-Z£0-9\"])", line) if WORD.search(x)]


def lost(page, commit="origin/main"):
    """What the old page says and the new one no longer does: links, figures and names that are gone, and rules said in other words."""
    page = page.strip("/")
    rel = "/".join(x for x in ("sparkwise", page, "index.html") if x)
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    old = subprocess.run(["git", "-C", root, "show", f"{commit}:{rel}"], capture_output=True, text=True, check=True).stdout
    doc = open(os.path.join(root, rel), encoding="utf-8").read()
    new = text_of(doc)
    prices = lambda d: set(re.findall(r"£\d+\.\d\d", html.unescape(re.search(r"<main.*?</main>", d, re.S).group(0))))
    gone = prices(old) - prices(doc)
    full = old
    # the offers and the long notice are the same on every page and are shortened on purpose: only their prices are compared
    old = re.sub(r'<(aside|section|div|p) class="(?:notice|appcta|card cta|card aq|nudge|facts|next|actions)\b[^>]*>.*?</\1>', " ", old, flags=re.S)
    whole = " ".join(new).lower()
    word = lambda s: re.findall(r"[a-z0-9£%][a-z0-9%.,/+-]*[a-z0-9%]|[a-z0-9]", s.lower())
    have, bags = set(word(whole)), [set(word(x)) for x in new]
    # links: only the address, tracked shop links left out
    hrefs = lambda d: {html.unescape(h) for h in re.findall(r'href="([^"]+)"', re.search(r"<main.*?</main>", d, re.S).group(0)) if "utm_" not in h and "play.google" not in h and not h.startswith("#")}
    print(f"/{page}: links gone: {', '.join(sorted(hrefs(full) - hrefs(doc))) or 'none'}; prices gone: {', '.join(sorted(gone)) or 'none'}")
    done, counts = set(), [0, 0]
    for s in text_of(old):
        if s.lower() in whole or s in done:
            continue
        done.add(s)
        miss = sorted({w for w in re.findall(r"£?[A-Za-z0-9][A-Za-z0-9%.,/+-]*[A-Za-z0-9%]|\d", s)
                       if (re.search(r"\d", w) or w.isupper()) and w.lower() not in have})
        bag = set(word(s))
        near = max((len(bag & b) / len(bag) for b in bags), default=0)
        if miss:
            counts[0] += 1
            print(f"  FIGURE {', '.join(miss)}: {s}")
        elif RULE.search(s) and near < 0.6:
            counts[1] += 1
            print(f"  RULE {s}")
    print(f"  {counts[0]} sentences with a figure or a name that is gone, {counts[1]} rules without a near match")


DECIDE = re.compile(r"\b(must|cannot|may not|not accepted|no longer|not allowed|not enough|does not count|only if|only for|only once|unless|before you (?:book|pay|buy|register|apply|start)|"
                    r"check with|ask|first|Scotland|Wales|Northern Ireland|England|refund|exempt\w*|approv\w*|expires?|valid|wait|within \d|resit|not suitable|on its own|separate|extra|charge|deadline|until|since \d)\b", re.I)


class Folds(HTMLParser):
    """The words of <main> in two heaps: seen at once, and only in a closed fold. Offers, questions and sources are left out."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.seen, self.fold = [], [], []

    def add(self, x):
        kinds = [k for _, k in self.stack]
        if "main" in kinds and "out" not in kinds:
            (self.fold if "fold" in kinds and "label" not in kinds else self.seen).append(x)

    def handle_starttag(self, tag, attrs):
        if tag in VOID:
            return
        cls, i = set((dict(attrs).get("class") or "").split()), dict(attrs).get("id") or ""
        out = tag in ("script", "style", "svg", "form") or cls & {"appcta", "qs", "q"} or "sources" in i
        self.stack.append((tag, "out" if out else "main" if tag == "main" else "fold" if tag == "details" and "fold" in cls else "label" if tag == "summary" else ""))
        self.add("\n" if tag not in ("a", "strong", "em", "b", "i", "span") else "")

    def handle_endtag(self, tag):
        self.add("\n" if tag not in ("a", "strong", "em", "b", "i", "span") else "")
        while self.stack and self.stack.pop()[0] != tag:
            pass

    def handle_data(self, data):
        self.add(data)


def folded(page):
    """Rules, conditions and nations a visitor meets only after opening a fold."""
    page = page.strip("/")
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    r = Folds()
    r.feed(open(os.path.join(root, *(x for x in ("sparkwise", page, "index.html") if x)), encoding="utf-8").read())
    says = lambda t: [x.strip() for line in "".join(t).split("\n") for x in re.split(r"(?<=[.!?;]) (?=[A-Z\"])", re.sub(r"\s+", " ", line)) if len(x.split()) > 3]
    bag = lambda s: {w for w in re.findall(r"[a-z0-9£%/-]+", s.lower()) if len(w) > 3 or w.isdigit()}
    seen = [bag(x) for x in says(r.seen)]
    out = [x for x in dict.fromkeys(says(r.fold)) if DECIDE.search(x) and bag(x) and max((len(bag(x) & b) / len(bag(x)) for b in seen), default=0) < 0.6]
    print(f"/{page}: {len(out)} sentences people may decide by are only in a fold")
    for x in out:
        print("  " + x)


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
    if sys.argv[1:2] == ["lost"]:   # one page or several, then the commit if the last word is no page
        pages = sys.argv[2:]
        at = pages.pop() if len(pages) > 1 and not pages[-1].endswith("/") else "origin/main"
        for x in pages:
            lost(x, at)
    elif sys.argv[1:2] == ["folded"]:
        for x in sys.argv[2:]:
            folded(x)
    else:
        main(sys.argv[1] if len(sys.argv) > 1 else "sparkwise")
