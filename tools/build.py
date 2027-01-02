#!/usr/bin/env python3
"""Build the Kodfu app sites from src/ into <app>/ (served as is). No dependencies
(Pillow only if a screenshot in src/<app>/screens/ is missing and has to be made again).

    python3 tools/build.py            # writes sparkwise/ bluebell/ hivis/ tickover/ fareback/ burnerwise/

Goal (owner decision 27/11/2026): conversion. Every page sends visitors to the Google Play
listing (Sparkwise since 14/12/2026: to the browser version first and the Play listing, sw_two_routes()): the app's own look, a Play button above the fold, app screenshots, CTAs after the
content, a sticky mobile bar, and every Play link carries an install referrer (see play_link()).

Sources (edit these, never the generated <app>/ files):
  src/<app>/<page>.html      body fragment with a <!--meta ... --> header; `index.html` is `/`,
                             `guide.html` is `/guide/`, `practice/x.html` is `/practice/x/`
                             meta keys: title, description, updated, nav, pitch (one line under
                             the header), shots (comma list of screenshots for the CTA strip)
  src/<app>/<page>.questions.json   questions rendered where the fragment has <!--questions-->
  src/<app>/mark.svg         brand mark (else a letter tile); also the favicon
  src/<app>/screens/*.webp   optimised app screenshots (made from <app repo>/store/<app>/
                             screenshots/android/*.png if missing), copied to <app>/assets/screens/
  <app repo>/app/assets/content/<brand>.json   shipped question bundles: practice pages and
                             every question count on the sites; questions marked `verify: true`
                             in <app repo>/content/ are excluded again here as a second guard.

Fragment placeholders (all optional):
  ~/path/                    link inside the site (href or src), made relative here
  ~play:<position>           a Google Play link with the install referrer for this page + position
  ~web:<position>            Sparkwise only: the browser version, tagged like the Play referrer (web_link());
                             ~web:<position>@<exam id> sends that exam with the link (exam=); ~play:<position>@<exam id>
                             does the same for the browser link the build puts beside a Play button or text link
  <!--cta-->                 closing app card (Play button, free vs Pro, screenshot strip)
  <!--appcta\nkey: value\n-->  inline app box; keys: title, text, pos (default inline), exam (Sparkwise: exam= on its browser button)
  <!--after-questions:<exam>[/<topic>|/group:<n>]-->   "You've seen 10 of N" card
  <!--shots:a,b,c-->         screenshot strip; <!--shot:name[:eager]--> one screenshot
  <!--ios[:<position>]-->    the honest iPhone line (Sparkwise: the link to the browser version; position default `top`)
  <!--hero-->...<!--/hero--> home hero, moved into the coloured header band
  {{count:all|<exam>|<exam>/<topic>|<exam>/group:<n>|<exam>+<exam>}}, {{free:...}}, {{worked:...}},
                             (Sparkwise: use {{count:bs7671+ecs-hse}}, not all: the bundle also
                             holds the per-exam packs that the £12.99 Pro does not unlock)
  {{topics:<exam>}}          real numbers from the shipped bundle
  {{count:<a>|<b>}}          unique questions over exams that share topic files (2391, solar + battery);
                             {{count:exams}} = number of exams in the bundle; {{price:<pack>|pro|all}}
  <!--sample:<a>[|<b>] n=8 [ids=x,y]-->  free sample from the shipped bank (one per topic, spread)
  <!--after-sample:<a>[|<b>]-->          "You've seen 8 of N" card for that sample
  <!--qa:<exam>\nHeading | id,id\n-->    printable questions and answers (12/12/2026): grouped questions, then one answer key;
                             wrap it in <section class="qa-print"> and printing the page prints only that section
  meta `pack: <key>`         exam page of a Sparkwise 1.2.0 pack (PACKS): its own sticky bar, app boxes,
                             closing card, after-sample line and sources; meta `sticky:` overrides the bar
  <!--sources-->             official sources card (on pack pages: "Where the exam facts come from")
  <!--tutors-->              Sparkwise: one quiet line to /for-training-centres/ on pages tutors land on (22/12/2026)
  <section class="qa-print sheet">   Sparkwise: a printable sheet, one A4 page unless `data-pages` says more, also offered as assets/sheets/<page>.pdf (sw_sheets(),
                             tools/sheets_pdf.py; docs/deployment.md "Printable sheets")
  <!--am2get:<position>-->, <!--am2box-->, {{am2:<fact>}}, <!--am2:none-->…<!--/am2:none-->   Sparkwise AM2, the 3D practical app (22/12/2026): its buttons,
                             numbers and copy that follows the switches AM2_WEB_LIVE / AM2_PLAY_LIVE (am2_expand()); meta `chrome: am2`
                             is its page's own notice, footer and structured data (Granta Intella Ltd)
  <!--am2fault-->, <!--am2fault:cables-->, {{am2fault:cases}}   Sparkwise /am2-fault-finding/ (26/12/2026): the fault finding trainer, its cable
                             table and number of cases, all from tools/am2_fault.py; the page alone also loads assets/am2-fault.css
  <!--route:form-->, <!--route:tables-->, <!--route:cards-->, {{route:read}}, {{route:sources}}   Sparkwise /which-electrician-route/ (26/12/2026):
                             the route checker's questions, tables, answers and sources, all from tools/route_checker.py; the page alone
                             also loads assets/route-checker.css
  <!--readiness-->           Sparkwise /18th-edition-readiness-test/ (27/12/2026): ten questions, then a score, the Parts to look at first and a revision
                             route, all from tools/readiness.py, no script; the page alone also loads assets/readiness.css
  meta `quiet: yes`          no app buttons in the header and no sticky bar: the page offers the app further down, where it helps
  meta `chrome: plain`       Sparkwise pages the iPhone app opens (/privacy/, /terms/, /support/): a short menu, no store or browser button,
                             no price, no Smart App Banner; lint_plain() stops the build otherwise (26/12/2026)
  meta `layout: tool` or `layout: info`   Sparkwise short page (owner 26/12/2026; docs/seo-strategy.md, "Sparkwise page pattern"): no panel, no
                             header pitch on phones, the short notice where the fragment puts <!--notice--> (or <!--notice:one more sentence.-->), folded
                             sources; the build stops when too much is visible (tools/page_words.py). Folds are plain HTML:
                             <details class="fold" id="x"><summary><h2>Label</h2></summary>…</details>, in one <div class="folds">; `fold next` opens the element after it
  meta `open: id,id`         with `layout:`: the h2 sections that stay visible, in this order; the build folds all the others and drops the button row, contents
                             box and closing card of the old template (sw_short_src). Empty (`open:`) folds every section
                             <!--minimock:… steps=1--> shows one question at a time
  meta `redirect: <path>/`   moved page: a noindex stub with a meta refresh (nginx sends the real 301); not in the sitemap
  Sparkwise free pages (05/12/2026, docs/sparkwise-free-pages-plan-2026-12-05.md): meta `offer: open` [+ `exam: <key>`]
                             gives price-free chrome and a lint that stops the build on "pay once" wording, "official" or dashes;
                             <!--minimock:<exam>[/<topic>] n=10 [min=20] [kind=lookup] [ids=..] [title="..."] [books="..."]--> a script-free
                             timed mini mock; <!--sources\nTitle | Publisher | https://… | DD/MM/YYYY\n--> dated sources card;
                             <!--byline--> who wrote the page; <!--shortmock-->…<!--/shortmock--> app copy gated on SW_SHORT_MOCK_LIVE
FAQ items `<h3 class="faq-q">…</h3><div class="faq-a">…</div>` become FAQPage JSON-LD.
Sitemap lastmod (12/12/2026): the day each page's content last changed, kept in src/lastmod.json (see content_lastmod());
FareBack keeps its per-page `updated` dates.

Burnerwise (conversion site since 03/12/2026): /practice/ and one page per CCN1 topic come from the shipped bundle
(burnerwise_practice()). SITES["burnerwise"]["on_play"] is the one switch for the Play launch: False turns every
`~play:` button into a "Coming soon to Google Play" label (no sticky bar); True makes them live. A site's `css_extra`
adds CSS for that site only. Rules and keyword targets: docs/seo-strategy.md, "Burnerwise".

FareBack (owner decision 28/11/2026, a full rail passenger-rights site): FAREBACK_HOST below is the one setting for its
host (canonical, sitemap, robots, utm_source; deploy/deploy.sh reads it too). src/fareback/operators.json (facts read on
each train company's own pages) renders /train-companies/<slug>/ via fareback_operators(); fragments may use
<!--operator-list--> and {{operators}}. `python3 tools/linkcheck.py fareback` checks the links.
Runbook: docs/deployment.md.
"""
import datetime
import glob
import hashlib
import html
import json
import math
import os
import re
import shutil
import subprocess
import sys
import urllib.parse
from html.parser import HTMLParser

import calculators   # tools/calculators.py, max Zs, voltage drop, Ohm's law and calculation practice
import am2_fault   # tools/am2_fault.py, the AM2 fault finding trainer
import route_checker   # tools/route_checker.py, the route checker
import readiness   # tools/readiness.py, the 18th Edition readiness test
import page_words   # tools/page_words.py, the limits of a short page (meta `layout:`)
import sw_live   # tools/sw_live.py, which Sparkwise exams are public where (the 2366 switch)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXAM_APPS = os.environ.get("EXAM_APPS", os.path.expanduser("~/Code/exam-apps"))
# Sparkwise has its own repo since 03/12/2026 (owner decision, ~/Code/sparkwise/AGENTS.md).
SPARKWISE = os.environ.get("SPARKWISE", os.path.expanduser("~/Code/sparkwise"))
# Burnerwise has its own repo since 29/12/2026 (owner decision, ~/Code/burnerwise/AGENTS.md).
BURNERWISE = os.environ.get("BURNERWISE", os.path.expanduser("~/Code/burnerwise"))


def app_repo(brand):
    """The repo that holds a brand's bundle, content and store screenshots."""
    return {"sparkwise": SPARKWISE, "burnerwise": BURNERWISE}.get(brand, EXAM_APPS)


EMAIL = "gurkancaner@kodfu.com"
TODAY = "2026-11-27"
IOS_LINE = "Android now; iPhone version not yet available."
# Play Console's acquisition report breaks installs down by utm_source and utm_campaign. If the
# position (utm_content) turns out not to be visible there, set this to True: the position is then
# also appended to the campaign (`<page>--<position>`), so it shows up as its own row.
UTM_POSITION_IN_CAMPAIGN = True
# FareBack's canonical host. Owner decision 28/11/2026: FareBack moves to its own domain fareback.co.uk.
# This one setting moves the canonical links, og:url, JSON-LD, sitemap, robots.txt and the Play referrer's
# utm_source; deploy/deploy.sh reads it too (vhosts and checks). Switch-over steps: docs/deployment.md,
# "FareBack: switch to fareback.co.uk". FAREBACK_HOST=fareback.co.uk in the environment overrides it for a test build.
FAREBACK_HOST = os.environ.get("FAREBACK_HOST", "fareback.co.uk")
# FareBack app copy gate: describe only what the Google Play production version does. Fragments wrap copy for a
# release in <!--v12-->…<!--/v12--> (shown only when FAREBACK_PLAY_VERSION >= 1.2) and the copy it replaces in
# <!--v11-->…<!--/v11--> (shown only before). Set this after checking Play production (docs/deployment.md).
FAREBACK_PLAY_VERSION = os.environ.get("FAREBACK_PLAY_VERSION", "1.3")   # 1.3.0 on Play production since 04/12/2026


def fb_live13():
    """FareBack 1.3.0 on Google Play production: claim form filling and booking e-mail import (<!--v13-->)."""
    return tuple(int(x) for x in FAREBACK_PLAY_VERSION.split(".")[:2]) >= (1, 3)


# The optional AI rejection reader (Claim Coach C1, owner decision 03/12/2026: DeepSeek hosted by Verda in Germany).
# Copy for it sits in <!--coach-->…<!--/coach--> (shown only when True) and the wording it replaces in
# <!--nocoach-->…<!--/nocoach-->. Turn on only when the coordinator says the coach is live on prod
# (docs/fareback-pending-features.md). The privacy policy section is live regardless.
FAREBACK_COACH_LIVE = os.environ.get("FAREBACK_COACH_LIVE", "1") == "1"   # on since 03/12/2026 (coach live in prod)
# Flights in the app (owner decision 03/12/2026, ~/Code/fareback/AGENTS.md: UK261 "claim it yourself"). The flight guides
# under /flights/ are free pages and live regardless; copy that presents the APP's flight feature sits in
# <!--flights-->…<!--/flights--> (shown only when True) and the wording it replaces in <!--noflights-->…<!--/noflights-->,
# and the chrome of flight pages (pitch, sticky bar, closing card) follows FB_FLIGHT_CHROME below. Turn on only when a
# FareBack release with flights is live on Google Play production (docs/fareback-pending-features.md).
FAREBACK_FLIGHTS_LIVE = os.environ.get("FAREBACK_FLIGHTS_LIVE", "1") == "1"   # on since 04/12/2026 (1.3.0 on Play production)
# TfL refunds in the app (same owner decision). The London guides under /london-travel/ are free pages and live regardless;
# copy that presents the APP's TfL feature sits in <!--london-->…<!--/london--> (shown only when True) and the wording it
# replaces in <!--nolondon-->…<!--/nolondon-->; the chrome of London pages follows FB_LONDON_CHROME. Turn on only when a
# FareBack release with TfL refunds is live on Google Play production (docs/fareback-pending-features.md).
FAREBACK_LONDON_LIVE = os.environ.get("FAREBACK_LONDON_LIVE", "1") == "1"   # on since 04/12/2026 (1.3.0 on Play production)
# Parking ticket appeals in the app (same owner decision). The parking guides under /parking-tickets/ are free pages and
# live regardless; app copy sits in <!--parking-->…<!--/parking--> (shown only when True) and the wording it replaces in
# <!--noparking-->…<!--/noparking-->; chrome follows FB_PARKING_CHROME. Turn on only when a FareBack release with parking
# appeals is live on Google Play production (docs/fareback-pending-features.md).
FAREBACK_PARKING_LIVE = os.environ.get("FAREBACK_PARKING_LIVE", "1") == "1"   # on since 04/12/2026 (1.3.0 on Play production)
# FareBack Pro sold yearly only (owner decision 03/12/2026, ~/Code/fareback/AGENTS.md: £12.99 a year, renewing every year at
# the same price, 7-day free trial; the £1.99 monthly plan goes). The live app still sells the monthly plan, so the yearly
# wording sits in <!--yearly-->…<!--/yearly--> (shown only when True) and the monthly wording in <!--monthly-->…<!--/monthly-->;
# meta keys `sticky-yearly` / `description-yearly` replace `sticky` / `description`. Never a monthly comparison or "save 45%".
# Turn on only when the FareBack release that carries the yearly-only paywall is live on Google Play production
# (docs/fareback-pending-features.md).
FAREBACK_YEARLY_PRICE_LIVE = os.environ.get("FAREBACK_YEARLY_PRICE_LIVE", "1") == "1"   # on since 04/12/2026 (1.3.0, yearly-only paywall, on Play)
# The other claim kinds live in the app (flights, London travel, parking), for the train pitch and closing card.
FB_MORE_KINDS = [k for k, on in (("flight delay claims under UK261", FAREBACK_FLIGHTS_LIVE),
                                 ("TfL delay refunds", FAREBACK_LONDON_LIVE),
                                 ("parking ticket appeals", FAREBACK_PARKING_LIVE)) if on]
FB_MORE_TXT = (", ".join(FB_MORE_KINDS[:-1]) + " and " + FB_MORE_KINDS[-1]) if len(FB_MORE_KINDS) > 1 else "".join(FB_MORE_KINDS)
# Ends the "one delay pays ..." line inside appcta boxes (which cannot hold <!--yearly--> tags: they are comments themselves).
FB_PRO_PAYS = (": a few delayed journeys can cover a whole year of Pro." if FAREBACK_YEARLY_PRICE_LIVE else ", more than a month of Pro.")

E = html.escape


# ---------- site tracking (owner decision 20/12/2026, Sparkwise only; docs/deployment.md "Site tracking") ----------
# One small script of our own (tools/vantage-site.js), served from the site's own host as assets/v.js, sends page views,
# button presses and practice use to Vantage through the site's own /v/e (nginx proxy on the same server). No cookie,
# nothing stored in the browser, no IP address kept, no third party. A site opts in with `track=True` in SITES.
TRACK_JS = os.path.join(ROOT, "tools", "vantage-site.js")
TRACK_VERSION = hashlib.sha1(open(TRACK_JS, "rb").read()).hexdigest()[:8]
MM_SAVED = "Nothing is saved and nothing is sent: the page forgets your answers when you leave."
MM_SAVED_TRACKED = ("Nothing is saved on your device and your answers are never sent: the page forgets them when you leave "
                    "(the site only counts that a question was answered, see the privacy policy).")


def track_tag(cfg, pre):
    if not cfg.get("track"):
        return ""
    web = urllib.parse.urlparse(cfg.get("web_url", "")).hostname or ""
    return (f'<script defer src="{pre}assets/v.js?v={TRACK_VERSION}" data-host="{cfg["host"]}" data-web="{web}"></script>\n')


def track_footer(cfg, pre):
    if not cfg.get("track"):
        return "This site has no cookies, analytics or trackers."
    return (f'This site sets no cookies. It counts visits, clicks and scrolling with Kodfu\'s own analytics and keeps no IP address '
            f'(<a href="{pre}privacy/#website">how</a>).')


SCRIPT_TAG = re.compile(r"<script\b[^>]*>", re.I)

# A tool page may load one small script of our own, from this site, on that page only (coordinator's guess of 26/12/2026 inside the
# owner's order of that day for shareable tools; docs/seo-strategy.md, "Hard rules"): page path -> file in tools/, served as assets/<file>.
# The page must work without it, and the script sends and stores nothing: script_guard() refuses the words in TOOL_JS_BANNED.
TOOL_JS = {"sparkwise": {am2_fault.PATH: "am2-fault.js", route_checker.PATH: "route-checker.js"}}
TOOL_JS_BANNED = re.compile(r"fetch|XMLHttpRequest|sendBeacon|WebSocket|EventSource|import\b|eval|Function\(|innerHTML|insertAdjacentHTML|cookie\s*=|"
                            r"\.cookie|localStorage|sessionStorage|indexedDB|caches|serviceWorker|\.src\b|createElement\('(?:script|img|iframe|link)'")

TOOL_JS["sparkwise"].update(calculators.JS)   # /max-zs/, /cable-sizing-voltage-drop/ (27/12/2026), /ohms-law-calculator/ and /18th-edition-calculations/ (28/12/2026)


def tool_js_tag(app, path, pre):
    js = TOOL_JS.get(app, {}).get(path)
    if not js:
        return ""
    v = hashlib.sha1(open(os.path.join(ROOT, "tools", js), "rb").read()).hexdigest()[:8]
    return f'<script defer src="{pre}assets/{js}?v={v}"></script>\n'


def script_guard(app, cfg, out):
    """The no-scripts rule, enforced: a page may carry JSON-LD and, only on a site with track=True, exactly one tag for
    its own counter (assets/v.js), and a tool page exactly its own TOOL_JS file. Anything else stops the build. The vhost
    must match: a tracked site's CSP names exactly those files, allows connections to itself and proxies /v/; an untracked
    site's CSP allows no script at all."""
    bad = []
    tools = TOOL_JS.get(app, {})
    for js in tools.values():
        code = re.sub(r"/\*.*?\*/|(?<!:)//[^\n]*", "", open(os.path.join(ROOT, "tools", js), encoding="utf-8").read(), flags=re.S)
        if TOOL_JS_BANNED.search(code):
            bad.append(f"tools/{js}: a tool script may not use \"{TOOL_JS_BANNED.search(code).group(0)}\"")
    for f in glob.glob(os.path.join(out, "**", "*.html"), recursive=True):
        if os.path.basename(f).startswith("google"):   # Search Console verification file, not a page
            continue
        doc = open(f, encoding="utf-8").read()
        tags = [t for t in SCRIPT_TAG.findall(doc) if 'type="application/ld+json"' not in t]
        if "http-equiv=\"refresh\"" in doc and not tags:   # moved-page stubs
            continue
        own = [t for t in tags if re.fullmatch(r'<script defer src="[./]*assets/v\.js\?v=[0-9a-f]{8}" data-host="[a-z0-9.-]+" data-web="[a-z0-9.-]*">', t)]
        want = 1 if cfg.get("track") else 0
        rel = os.path.relpath(f, out).replace(os.sep, "/")
        tool = tool_js_tag(app, rel[:-len("index.html")], rel_prefix(rel[:-len("index.html")])).split("</script>")[0] if rel.endswith("index.html") else ""
        if len(tags) != want + bool(tool) or len(own) != want or tags.count(tool) != bool(tool):
            bad.append(f"{os.path.relpath(f, ROOT)}: {len(tags)} script tag(s)")
    host = cfg["host"] if app != "fareback" else FAREBACK_HOST
    conf = os.path.join(ROOT, "deploy", "nginx", f"{host}.conf")
    if os.path.exists(conf):
        csp = re.findall(r'Content-Security-Policy "([^"]*)"', open(conf).read())
        vh = open(conf).read()
        # Instant start (20/12/2026): a tracked site with a browser version may frame exactly that version's warm.html
        # (the counter opens it once a visitor shows interest); no other site may frame anything.
        web = urllib.parse.urlparse(cfg.get("web_url", "")).hostname if cfg.get("track") else None
        for c in csp:
            if cfg.get("track"):
                files = " ".join(f"https://{host}/assets/{js}" for js in ["v.js", *tools.values()])
                if re.findall(r"script-src[^;]*;", c) != [f"script-src {files};"] or "connect-src 'self';" not in c:
                    bad.append(f"{conf}: CSP must allow exactly {files} and connect-src 'self'")
            elif "script-src" in c or "connect-src" in c:
                bad.append(f"{conf}: an untracked site's CSP allows scripts or connections")
            frames = re.findall(r"frame-src ([^;]*);", c)
            if frames != ([f"https://{web}/warm.html"] if web else []) or "child-src" in c:
                bad.append(f"{conf}: frame-src must be " + (f"exactly https://{web}/warm.html" if web else "absent"))
        if cfg.get("track") and "location = /v/e" not in vh:
            bad.append(f"{conf}: no /v/e proxy for the counter")
    if bad:
        sys.exit("script_guard: the no-scripts rule is broken (docs/seo-strategy.md):\n  " + "\n  ".join(bad[:20]))


def play(pkg):
    """Plain store URL (JSON-LD downloadUrl, never a visible link)."""
    return f"https://play.google.com/store/apps/details?id={pkg}"


def campaign_slug(path):
    """'' -> 'home', 'practice/18th-edition/ppe/' -> 'practice-18th-edition-ppe'."""
    s = re.sub(r"[^a-z0-9]+", "-", path.lower().replace(".html", "")).strip("-")
    return s or "home"


def play_link(cfg, path, pos):
    """The one place Play links are made. Install referrer, read in Play Console (docs/deployment.md)."""
    camp = campaign_slug(path)
    if UTM_POSITION_IN_CAMPAIGN:
        camp = f"{camp}--{pos}"
    ref = f"utm_source={cfg['host']}&utm_medium=site&utm_campaign={camp}&utm_content={pos}"
    return play(cfg["pkg"]) + "&referrer=" + urllib.parse.quote(ref, safe="")


def web_link(cfg, path, pos):
    """Sparkwise in the browser (on sale through Stripe since 13/12/2026, ~/Code/sparkwise/docs/web-sales.md). Since the owner
    decision of 14/12/2026 it is one of the two equal routes: every Play button gets a "Start in your browser" button before
    it (sw_two_routes()). Tagged with the same source, page and position names as the Play referrer."""
    camp = campaign_slug(path)
    if UTM_POSITION_IN_CAMPAIGN:
        camp = f"{camp}--{pos}"
    q = {"utm_source": cfg["host"], "utm_medium": "site", "utm_campaign": camp, "utm_content": pos}
    if cfg.get("app_exam"):   # the exam travels with the visitor (owner 20/12/2026, sw_page_exam())
        q["exam"] = sw_check_exam(cfg["app_exam"], path)
    return cfg["web_url"] + "?" + urllib.parse.urlencode(q)


# The exam travels with the visitor (owner decision 20/12/2026 evening, "Smooth web"): every browser link on a page about one
# exam carries `exam=<the app's own exam id>`, so the browser version does not ask again which exam. The ids are the app's,
# read from its content manifests (~/Code/sparkwise/content/sparkwise/manifest.<id>.json); an id the manifests do not have
# stops the build. Which exam a page is about: meta `app-exam: <id>` (or `none`), else derived in sw_page_exam().
_SW_EXAM_IDS = None


def sw_exam_ids():
    global _SW_EXAM_IDS
    if _SW_EXAM_IDS is None:
        ids = set()
        for f in glob.glob(os.path.join(SPARKWISE, "content", "sparkwise", "manifest.*.json")):
            d = json.load(open(f))
            if isinstance(d, dict) and d.get("id") and (sw_live.WEB or d["id"] not in sw_live.EXAMS):
                ids.add(d["id"])
        if not ids:
            raise SystemExit(f"sparkwise: no exam manifests under {SPARKWISE}/content/sparkwise (needed for exam= links)")
        _SW_EXAM_IDS = ids
    return _SW_EXAM_IDS


def sw_check_exam(exam, path):
    if exam not in sw_exam_ids():
        raise SystemExit(f"sparkwise/{path}: exam id '{exam}' is not in the app's content manifests: {sorted(sw_exam_ids())}")
    return exam


SW_NAV_EXAM = {"exam": "bs7671", "a4": "bs7671", "ecs": "ecs-hse"}   # 18th Edition and ECS HS&E pages (meta `nav`)


def sw_page_exam(path, meta):
    """The app exam id a Sparkwise page is about, or None for pages about no single exam (home, chooser, guide, legal).
    Order: meta `app-exam` (an id or `none`), the free page's `exam`, the pack's first exam, the 18th Edition and ECS nav."""
    v = (meta.get("app-exam") or "").strip()
    if v:
        return None if v == "none" else v
    if meta.get("nav") == "guide" or path in ("", "exams/", "faq/", "privacy/", "terms/", "practice/"):
        return None
    if meta.get("exam"):
        return meta["exam"]
    if meta.get("pack"):
        return PACKS[meta["pack"]]["exams"][0]
    return SW_NAV_EXAM.get(meta.get("nav", ""))


# Sparkwise in the App Store (on sale since 26/12/2026; since 1.6.0 with everything the browser version has). In one place, because an iPhone
# release can fall behind again: exam ids, version and day. An exam that is not in the list gets no App Store button and the note "not on iPhone
# yet" where the site says so (docs/deployment.md, "App Store"). After an iPhone release: change this, build, read /faq/#iphone, deploy.
# pt = the provider token of App Store Connect, App Analytics, Campaigns: without it Apple shows no campaign, the ct= tag is there already.
SW_IOS = dict(app_id="6830720033", version="1.6.0", released="27/12/2026", pt="",
              exams={"bs7671", "ecs-hse", "cg2377", "cg2921", "cg2391", "cg2391-50", "cg2391-51", "ecs-esu", "am2", "ewa", "cg2922", "cg2923", "cg2366", "cg2366-350"})
SW_IOS_URL = f"https://apps.apple.com/gb/app/18th-edition-exam-sparkwise/id{SW_IOS['app_id']}"


def ios_link(cfg, path, pos):
    """The one place App Store links are made, tagged like the Play referrer: ct = <page>--<position>, at most 40 characters (Apple's limit)."""
    camp = campaign_slug(path)[:40 - len(pos) - 2].strip("-")
    q = {**({"pt": SW_IOS["pt"]} if SW_IOS["pt"] else {}), "ct": f"{camp}--{pos}", "mt": "8"}
    return SW_IOS_URL + "?" + urllib.parse.urlencode(q)


def sw_ios_line(exam=None):
    """The line under the buttons. A page about an exam that the iPhone app does not have says so."""
    if exam in sw_live.EXAMS and not sw_live.PLAY and exam not in SW_IOS["exams"]:
        return "The browser version needs no download, on an iPhone, Android phone or computer. The phone apps do not have this exam yet."
    if exam and exam not in SW_IOS["exams"]:
        return "The browser version needs no download. This exam is not in the iPhone app yet: on an iPhone, use the browser version."
    return "The browser version needs no download. The phone apps work offline."


def sw_plain(app, meta):
    """meta `chrome: plain` (Sparkwise, 26/12/2026): the pages that the iPhone app and its App Store listing open (/privacy/, /terms/, /support/)."""
    return app == "sparkwise" and meta.get("chrome") == "plain"


# What a plain page may not hold. The browser version's privacy notice is a legal text without anything to buy, so that one link stays.
_PLAIN_BANNED = re.compile(r'class="btn|class="sticky|class="pitch|apple-itunes-app|£|play\.google\.com|apps\.apple\.com|app\.sparkwiseapp\.co\.uk(?!/legal/privacy-web/| into its)')


def lint_plain(path, doc):
    """Stops the build when a page opened inside the iPhone app would send somebody to another store or to a purchase."""
    m = _PLAIN_BANNED.search(doc.replace('data-web="app.sparkwiseapp.co.uk"', ""))
    if m:
        raise SystemExit(f"sparkwise/{path}: a page with `chrome: plain` is opened from the iPhone app and may not hold {m.group(0)!r}")


def sw_app_banner(app, path, meta, body):
    """Apple's Smart App Banner (Safari on an iPhone shows it above the page). Only on pages about the app or about no single exam, without
    questions, a tool or a sheet: everywhere else it would push the first question and the browser button down (26/12/2026)."""
    if app != "sparkwise" or path == "404.html" or meta.get("chrome") in ("am2", "plain") or meta.get("quiet") == "yes" or meta.get("layout") == "tool" \
            or meta.get("robots") or path.startswith("practice/") or sw_page_exam(path, meta) or re.search(r'<form|class="q"|qa-print', body):
        return ""
    return f'<meta name="apple-itunes-app" content="app-id={SW_IOS["app_id"]}">\n'


_IOS_PAIR = re.compile(r'(<a class="btn web" href="([^"]*)"[^>]*>[^<]*</a>\s*)<a class="btn play" href="(https://play\.google\.com/[^"]*)"([^>]*)>([^<]*)</a>')


def sw_2366_where(s):
    """{{2366:where}} for a list line, {{2366:only}} inside a sentence or cell, {{2366:note}} for an answer: empty once every platform has the exams (or before the browser has)."""
    lacks = [n for n, on in (("Android", sw_live.PLAY), ("iPhone", sw_live.EXAMS <= SW_IOS["exams"])) if not on]
    where = note = ""
    if sw_live.WEB and len(lacks) == 2:
        where, note = " · browser only for now", " For now the 2366 exams are only in the browser version."
    elif sw_live.WEB and lacks:
        where, note = f" · not on {lacks[0]} yet", f" The 2366 exams are not in the {lacks[0]} app yet."
    return s.replace("{{2366:where}}", where).replace("{{2366:only}}", where.replace(" · ", ", ")).replace("{{2366:note}}", note)


def lint_2366(path, doc, own):
    """A page that offers the 2366 says where it is, and its own page names only the platforms that have it."""
    text = strip_tags(re.sub(r"<(script|style|footer).*?</\1>", " ", doc, flags=re.S))
    if not (sw_live.PLAY and sw_live.EXAMS <= SW_IOS["exams"]) and not re.search(r"browser only for now|only in the browser version|not on \w+ yet|not in the \w+ app yet", text):
        raise SystemExit(f"sparkwise/{path}: offers the 2366 and does not say where it is: {{{{2366:where}}}}, {{{{2366:only}}}} or {{{{2366:note}}}} (tools/sw_live.py)")
    if not own:
        return
    text = re.sub(r"The 2366 exams are not in the \w+ app yet\.", " ", text)   # saying where they are not is the point
    for name, on, bad in (("Google Play", sw_live.PLAY, r"play\.google\.com|Google Play|Android app"),
                          ("the App Store", sw_live.EXAMS <= SW_IOS["exams"], r"apps\.apple\.com|App Store|apple-itunes-app")):
        m = None if on else re.search(bad, text) or re.search(bad, "".join(re.findall(r"<(?:a|meta)\s[^>]*>", doc)))
        if m:
            raise SystemExit(f"sparkwise/{path}: names {name}, which does not have the 2366 exams yet: {m.group(0)!r} (tools/sw_live.py)")


def sw_app_store(doc, cfg, path):
    """The App Store button beside every Google Play button (coordinator 26/12/2026), on the finished page. The browser button before the pair
    names the exam (`exam=`): no App Store button for an exam that the iPhone app does not have. On a phone the two stores share one row,
    so the page grows by nothing; on an iPhone the App Store comes first, and takes the place of Google Play in the bottom bar (SW_IOS_CSS)."""
    def add(m):
        web, href, play_href, rest, label = m.groups()
        exam = urllib.parse.parse_qs(urllib.parse.urlsplit(href.replace("&amp;", "&")).query).get("exam", [""])[0]
        on_play, on_ios = exam not in sw_live.EXAMS or sw_live.PLAY, not exam or exam in SW_IOS["exams"]   # tools/sw_live.py
        if not on_ios:
            return m.group(0) if on_play else web.rstrip()
        ref = urllib.parse.parse_qs(urllib.parse.urlsplit(play_href.replace("&amp;", "&")).query)["referrer"][0]
        pos = urllib.parse.parse_qs(ref)["utm_content"][0]
        if not label.endswith("Google Play"):
            raise SystemExit(f"sparkwise/{path}: a Google Play button with another label: {label!r}")
        return (f'{web}' + (f'<a class="btn play" href="{play_href}"{rest}>Google Play</a> ' if on_play else "") +
                f'<a class="btn apple" href="{E(ios_link(cfg, path, pos))}" rel="nofollow noopener">App Store</a>')
    out, n = _IOS_PAIR.subn(add, doc)
    plays = doc.count('<a class="btn play"')
    if n != plays:
        raise SystemExit(f"sparkwise/{path}: {plays} Google Play buttons, but {n} with a browser button before them")
    return out


# Two routes on Sparkwise (owner decision 14/12/2026: "the site must sell through the web too"): wherever a page offers the
# Google Play app it offers the browser version first, because the browser works for every visitor (iPhone, iPad, computer,
# Android), has every exam and question, and each store only serves its own phones. No script changes the page (the CSP allows none,
# beyond Sparkwise's counter); the order of the two stores changes on an iPhone with CSS alone (SW_IOS_CSS).
WEB_BTN = "Start in your browser"
_PLAY_TEXT_GENERIC = {"get it on google play", "get sparkwise on google play"}


def sw_two_routes(body):
    """Every `btn play` button becomes a pair (browser button first); every Play text link gets the browser route beside
    it, unless its paragraph already offers one (a `~web:` link). Same position tag on both."""
    def btn(m):
        pos, exam, play_btn, web = m.group(1), m.group(2), m.group(0), WEB_BTN
        if exam:   # `~play:<pos>@<exam>`: the browser button carries that exam (a button about one exam on another page)
            play_btn = play_btn.replace(f"~play:{pos}@{exam}", f"~play:{pos}")
        lead = re.fullmatch(r"(.+?): (?:get )?Sparkwise on Google Play", m.group(3).strip())
        if lead:   # "Practise for it: Sparkwise on Google Play" -> "Practise for it in your browser" + "Get it on Google Play"
            web = f"{lead.group(1)} in your browser"
            play_btn = f'<a class="btn play" href="~play:{pos}">Get it on Google Play</a>'
        return f'<span class="get"><a class="btn web" href="~web:{pos}{"@" + exam if exam else ""}">{web}</a> {play_btn}</span>'
    body = re.sub(r'<a class="btn play" href="~play:([\w-]+)(?:@([\w-]+))?"[^>]*>(.*?)</a>', btn, body, flags=re.S)

    def txt(m):   # `~play:<pos>@<exam>` as above: the browser link carries that exam, the Play link stays as it is
        pos, exam, label = m.group(1), m.group(2), m.group(3)
        play = m.group(0).replace(f"~play:{pos}@{exam}", f"~play:{pos}") if exam else m.group(0)
        start, end = body.rfind("<p", 0, m.start()), body.find("</p>", m.end())
        if "~web:" in body[max(start, 0):end if end > 0 else m.end()]:   # the paragraph already offers the browser
            return play
        web = f"~web:{pos}{'@' + exam if exam else ''}"
        if strip_tags(label).strip().lower() in _PLAY_TEXT_GENERIC:
            return f'<a href="{web}">{WEB_BTN}</a> or <a href="~play:{pos}">get it on Google Play</a>' + ("" if exam and exam not in SW_IOS["exams"] else f' or <a href="~ios:{pos}">the App Store</a>')
        return f'{play} (or <a href="{web}">in your browser</a>)'
    return re.sub(r'<a href="~play:([\w-]+)(?:@([\w-]+))?"(?: rel="[^"]*")?>(.*?)</a>', txt, body, flags=re.S)


SOURCES = {
    "sparkwise": [
        ("BS 7671 18th Edition wiring regulations", "IET", "https://electrical.theiet.org/bs-7671-18th-edition-wiring-regulations/"),
        ("Requirements for Electrical Installations (2382)", "City & Guilds", "https://www.cityandguilds.com/qualifications-and-apprenticeships/building-services-industry/electrical-installation/2382-requirements-for-electrical-installations"),
        ("Health, Safety & Environmental Assessment", "ECS, run by the JIB", "https://www.ecscard.org.uk/hse-assessment"),
        ("Electrical safety at work", "Health and Safety Executive (HSE)", "https://www.hse.gov.uk/electricity/"),
        ("The Electricity at Work Regulations 1989", "legislation.gov.uk", "https://www.legislation.gov.uk/uksi/1989/635/contents"),
    ],
    "bluebell": [
        ("Life in the UK Test", "GOV.UK", "https://www.gov.uk/life-in-the-uk-test"),
        ("What happens at the test and the pass mark", "GOV.UK", "https://www.gov.uk/life-in-the-uk-test/what-happens-test"),
        ("Cancellations and refunds", "GOV.UK", "https://www.gov.uk/life-in-the-uk-test/cancellations-refunds-complaints"),
        ("Book the test", "Booking service linked from GOV.UK", "https://www.lituktestbooking.co.uk/lituk-web/"),
        ("The handbook and study materials", "Shop linked from GOV.UK", "https://www.officiallifeintheuk.co.uk/shop"),
        ("Settlement (indefinite leave to remain)", "GOV.UK", "https://www.gov.uk/indefinite-leave-to-remain"),
        ("British citizenship", "GOV.UK", "https://www.gov.uk/british-citizenship"),
        ("Citizenship requirements and time outside the UK", "GOV.UK", "https://www.gov.uk/apply-citizenship-indefinite-leave-to-remain"),
        ("Continuous residence and absences for settlement", "Immigration Rules, GOV.UK", "https://www.gov.uk/guidance/immigration-rules/immigration-rules-appendix-continuous-residence"),
    ],
    "hivis": [
        ("About the HS&E test", "CITB", "https://www.citb.co.uk/courses-tests/health-safety-and-environment-hse-test/about-the-health-safety-and-environment-hse-test"),
        ("Operatives test", "CITB", "https://www.citb.co.uk/courses-tests/health-safety-and-environment-hse-test/operatives-test"),
        ("Specialist tests", "CITB", "https://www.citb.co.uk/courses-tests/health-safety-and-environment-hse-test/specialist-test"),
        ("Book the HS&E test", "Pearson VUE, the CITB test provider", "https://www.pearsonvue.com/us/en/citb.html"),
        ("Card Finder", "CSCS", "https://www.cscsonline.uk.com/card-finder"),
        ("Types of CSCS cards", "CSCS", "https://www.cscs.uk.com/types-of-cscs-cards/"),
        ("HS&E test and alternatives", "CSCS", "https://www.cscs.uk.com/applying-for-cards/health-and-safety-test/"),
        ("Construction health and safety", "Health and Safety Executive (HSE)", "https://www.hse.gov.uk/construction/"),
        ("Construction (Design and Management) Regulations 2015", "legislation.gov.uk", "https://www.legislation.gov.uk/uksi/2015/51/contents"),
        ("Health and Safety at Work etc. Act 1974", "legislation.gov.uk", "https://www.legislation.gov.uk/ukpga/1974/37/contents"),
    ],
    "tickover": [
        ("Check MOT history and due date", "GOV.UK", "https://www.gov.uk/check-mot-history"),
        ("Check if a vehicle is taxed", "GOV.UK", "https://www.gov.uk/check-vehicle-tax"),
        ("Getting an MOT", "GOV.UK", "https://www.gov.uk/getting-an-mot"),
        ("Tax your vehicle", "GOV.UK", "https://www.gov.uk/vehicle-tax"),
        ("Make a SORN", "GOV.UK", "https://www.gov.uk/make-a-sorn"),
        ("Get an MOT reminder", "GOV.UK", "https://www.gov.uk/mot-reminder"),
        ("MOT in Northern Ireland", "nidirect", "https://www.nidirect.gov.uk/articles/mot-scheme"),
    ],
    "burnerwise": [
        ("The Gas Safety (Installation and Use) Regulations 1998", "legislation.gov.uk", "https://www.legislation.gov.uk/uksi/1998/2451/contents"),
        ("Safety in the installation and use of gas systems and appliances (L56)", "Health and Safety Executive (HSE)", "https://www.hse.gov.uk/pubns/books/l56.htm"),
        ("Domestic gas safety", "Health and Safety Executive (HSE)", "https://www.hse.gov.uk/gas/domestic/"),
        ("Combustion appliances and fuel storage systems: Approved Document J", "GOV.UK", "https://www.gov.uk/government/publications/combustion-appliances-and-fuel-storage-systems-approved-document-j"),
        ("Assessment standards", "IGEM", "https://www.igem.org.uk/technical/standard-setting-body/assessment.html"),
    ],
    "fareback": [
        ("Compensation and refunds", "National Rail", "https://www.nationalrail.co.uk/help-and-assistance/compensation-and-refunds/"),
        ("Find a train company", "National Rail", "https://www.nationalrail.co.uk/travel-information/find-a-train-company/"),
        ("National Rail Conditions of Travel (edition from 30/07/2026)", "National Rail", "https://www.nationalrail.co.uk/NRCoT"),
        ("Know your rail rights", "Office of Rail and Road (ORR)", "https://www.orr.gov.uk/rail/passengers/information/know-your-rail-rights"),
        ("Rail Ombudsman", "Rail Ombudsman", "https://www.railombudsman.org/"),
        ("Consumer Rights Act and transport services", "GOV.UK", "https://www.gov.uk/government/publications/consumer-rights-act-application-to-transport-services"),
    ],
}

PLAY_BTN = '<a class="btn play" href="~play:{pos}">Get it on Google Play</a>'
# Shown in place of every Play button while a site's `on_play` is False (the listing is not public yet).
SOON = '<span class="btn soon">Coming soon to Google Play</span>'

SITES = {
    "sparkwise": dict(
        host="sparkwiseapp.co.uk", name="Sparkwise", tagline="UK electrician exam practice",
        pkg="com.kodfu.sparkwise", category="EducationalApplication", bundle="sparkwise", promote=True, og_image="assets/og.png",
        alt_names=["Sparkwise app", "Sparkwise: UK electrician exam practice", "Sparkwise electrical exam app"],
        light="--bg:#FFFFFF;--fg:#14171C;--muted:#4A5260;--line:#E3E6EB;--card:#F6F7F9;--accent:#1D4ED8;--on-accent:#FFFFFF;--chip:#EEF2FF;--ok:#17733A;--okbg:#E7F4EC;--warnbg:#FFF3D6",
        dark="--bg:#0D1119;--fg:#ECEEF2;--muted:#B4BAC4;--line:#262D3A;--card:#161B26;--accent:#93C5FD;--on-accent:#0B1220;--chip:#1B2546;--ok:#4ADE80;--okbg:#10301C;--warnbg:#3A2A08",
        band="--band:#111827;--band2:#18233A;--on-band:#FFFFFF;--band-muted:#C9D1DE;--band-chip:rgba(255,255,255,.09);--band-hl:#FFC21A;--band-line:rgba(255,255,255,.12);--play:#FFC21A;--on-play:#111827",
        band_edge="1px solid #262D3A",
        nav=[("home", "Home", ""), ("exam", "18th Edition", "18th-edition-exam/"), ("ecs", "ECS HS&E", "ecs-hse-assessment/"),
             ("exams", "All {{count:exams}} exams", "exams/"), ("practice", "Practice", "practice/"), ("guide", "Free guide", "electrician-exams-guide/"),
             ("a4", "Amendment 4", "amendment-4/"), ("faq", "FAQ", "faq/")],
        pitch="Practise for the 18th Edition and the ECS HS&amp;E on your phone or computer: {{count:bs7671+ecs-hse}} original questions, timed mock exams and worked calculations.",
        # Price wording (owner decision 05/12/2026, live on Google Play with 1.3.0): one year of access for one payment, it
        # does not renew. Never "pay once", "one-off", "lifetime", "subscription" or "monthly" (docs/seo-strategy.md).
        sticky_sub="Free to try · 1 year from £7.99",
        appcta_sub="Free to try · 18th Edition + ECS HS&amp;E: £12.99 for 1 year, it does not renew",
        pro_line="The 18th Edition + ECS HS&amp;E unlock is £12.99 for 1 year of access: every question, every mock exam and every worked solution for both exams. One payment; it does not renew. Same price in your browser.",
        paid_name="a year of access",
        # The browser version (on sale since 13/12/2026; first of the routes since 14/12/2026, sw_two_routes()). The line under the
        # buttons (<!--ios-->) is made by sw_ios_line() from SW_IOS.
        web_url="https://app.sparkwiseapp.co.uk/",
        ios_line=sw_ios_line,
        footer_legal='<a href="https://app.sparkwiseapp.co.uk/legal/terms-of-sale/" rel="noopener">Browser terms of sale</a> · ',
        # "For training centres" (link earning, owner 22/12/2026): the page made for other sites to link to, quiet, on every page.
        footer_links='<a href="~/about/">About Sparkwise</a> · <a href="~/free-electrical-tools/">Free electrical tools</a> · <a href="~/for-training-centres/">For training centres</a> · <a href="~/am2-practical/">AM2 practical in 3D</a> · ',
        # IndexNow (SEO pass 2, 20/12/2026; docs/deployment.md "IndexNow"): a public key by design, served as /<key>.txt. Sparkwise only.
        indexnow_key="6f51ea3a4535434bbd82078c357b31bd",   # SEO pass 2 (20/12/2026): who makes it, on every page
        # Site tracking (owner decision 20/12/2026, ~/Code/sparkwise/AGENTS.md): the one switch. True puts the site's own
        # counter (tools/vantage-site.js -> assets/v.js) on every page and the honest footer line; the vhost needs the
        # matching CSP and /v/ proxy (script_guard() checks both). The other brands stay without it until the owner says so.
        track=True,
        screens={
            "01-home": ("Prepare for the 18th Edition", "Sparkwise home screen with a readiness score, the days left to the exam and today's practice"),
            "02-exams": ("ECS test and 18th Edition", "Choosing the ECS HS&E assessment, the 18th Edition exam or both in Sparkwise"),
            "03-exams": ("Your exams in one app", "The Sparkwise exam switcher: ECS HS&E, 18th Edition, PAT 2377, EV 2921-34, 2391-52, 2391-50, 2391-51, ECS ESU, AM2 knowledge, EWA entry test, Solar PV 2922, Battery 2923, 2366-350 and 2366-351"),
            "03-mock": ("Mock exams, real length", "An 18th Edition mock exam in Sparkwise: question 23 of 60 with the timer and an open-book reminder"),
            "04-question": ("Know where to look", "An answered question in Sparkwise with the explanation and the regulation and table to look up"),
            "05-worked": ("Every calculation, worked", "A Sparkwise worked solution: the maximum Zs for a 20 A Type B circuit-breaker, step by step, with the common mistake"),
            "06-max-zs": ("Max Zs in one tap", "The Sparkwise maximum Zs calculator for Type B, C and D circuit-breakers with the 80% rule"),
            "07-a4": ("What changed in A4:2026", "The Sparkwise Amendment 4 hub listing new and changed regulations to read"),
            "08-results": ("Pay once. Both exams.", "Sparkwise practice test results for the ECS HS&E, by topic (sample data)"),
            # Sparkwise 1.2.0 emulator screens (28/11/2026), 480x1067
            "11-exam-switch": ("Your exams in one app", "The Sparkwise exam switcher: ECS HS&E, 18th Edition, PAT 2377, EV 2921-34, 2391-52, 2391-50, 2391-51, ECS ESU, AM2 knowledge, EWA entry test, Solar PV 2922 and Battery 2923", (480, 1067)),
            "20-pat-home": ("PAT 2377 home", "Sparkwise home screen for PAT 2377 with today's practice, Quick 10 and a 105-minute mock test", (480, 1067)),
            "21-pat-mock": ("PAT mock: 50 questions, 1 h 45", "A Sparkwise PAT 2377 mock test: question 1 of 50, open book, with the timer at 1:44:56", (480, 1067)),
            "22-pat-explain": ("Every answer explained", "An answered PAT 2377 question on equipment types with the explanation and its source", (480, 1067)),
            "23-pat-result": ("Results by area", "A PAT 2377 mock result with the 40 of 50 pass mark and marks by area (sample data)", (480, 1067)),
            "24-pat-paywall": ("Unlock one exam, or all", "The Sparkwise unlock screen: PAT 2377 for £7.99 or All exams for £24.99, both one-off", (480, 1067)),
            "30-am2-mocks": ("AM2 mock tests", "The Sparkwise AM2 knowledge mock list: 45 questions, 90 minutes, open book, one free mock", (480, 1067)),
            "31-am2-mock": ("AM2 knowledge mock", "A Sparkwise AM2 knowledge mock: question 1 of 45, a Select TWO question on Section 443, with the timer", (480, 1067)),
            "32-am2-explain": ("Every answer explained", "An answered AM2 knowledge question on safe isolation with the explanation and where to look", (480, 1067)),
            "33-am2-paywall": ("AM2 knowledge: £9.99 once", "The Sparkwise unlock screen: AM2 knowledge for £9.99 or All exams for £24.99, both one-off", (480, 1067)),
            "40-ewa-topics": ("EWA topics by Part", "The Sparkwise EWA entry test topic list, Part 1 knowledge and Part 2 scenarios", (480, 1067)),
            "41-ewa-mock": ("EWA mock: 50 questions", "A Sparkwise EWA entry test mock: question 1 of 50, open book, with the 100-minute timer", (480, 1067)),
            "42-ewa-result": ("Scored by Part", "An EWA entry test mock result with the score for Part 1 and Part 2 (sample data)", (480, 1067)),
            "43-ewa-paywall": ("EWA entry test: £7.99 once", "The Sparkwise unlock screen: EWA entry test for £7.99 or All exams for £24.99, both one-off", (480, 1067)),
            "50-2391-paywall": ("Three 2391 exams, one unlock", "The Sparkwise unlock screen in dark mode and large text: 2391-52, 2391-50 and 2391-51 for £9.99, or All exams for £24.99", (480, 1067)),
            # Sparkwise AM2, the 3D app (22/12/2026): the screens inside its Google Play pictures, ~/Code/sparkwise-am2/store/play/screenshots/, only on /am2-practical/
            "60-am2p-safe-isolation": ("Prove dead", "Sparkwise AM2: the three-phase isolator locked off with a red padlock and a danger notice, two hands testing for voltage at its terminals; the indicator shows no voltage and six of ten pairs are done", (480, 945)),
            "61-am2p-tester": ("Read the tester", "Sparkwise AM2: two probes in the open consumer unit during the insulation resistance test, the tester reading 684 megohms at 500 V", (480, 945)),
            "62-am2p-ring-fault": ("Find the fault", "Sparkwise AM2: in a timed mock the tester reads OL, an open circuit, at socket RS4 of the ring", (480, 945)),
            "63-am2p-mocks": ("Mocks", "Sparkwise AM2: the list of mocks, the full mock of 3 h 44 min with 23 tasks and one mock for each of Sections A1, B, C and D", (480, 945)),
            "64-am2p-critical-step": ("The marking sheet", "Sparkwise AM2: a mock task not passed because of one critical step, named at the top with the reason, and the marking sheet below (sample run)", (480, 945)),
            "65-am2p-lock-off": ("Lock it off", "Sparkwise AM2: a padlock and lock-off on one breaker of the consumer unit, above the circuit chart", (480, 945)),
            "66-am2p-from-zero": ("From zero", "Sparkwise AM2: the from-zero track with its first stages, each two or three minutes long", (480, 945)),
            "67-am2p-marked-mock": ("Marked mock", "Sparkwise AM2: a passed mock task with every step of the marking sheet ticked (sample run)", (480, 945)),
        },
        shots=["03-mock", "04-question", "05-worked"],
        notice='<strong>Not a government app.</strong> Sparkwise is an independent study app made by Kodfu Bilisim. It is not affiliated with or endorsed by the IET, BSI, City &amp; Guilds, EAL, NET, the ECS, the JIB, NICEIC, NAPIT, MCS, HSE or OZEV. It does not contain the real exam questions and never reproduces BS 7671 text.',
        # The short notice of a page with meta `layout:` (26/12/2026). It keeps every point of the long one; the bodies are named in the footer.
        notice_short='<strong>Not a government app.</strong> Sparkwise is an independent study app by Kodfu Bilisim, <a href="#independent">not linked to any exam body</a>. Our own questions, not the real ones, and no BS 7671 text.',
        disclaimer='Sparkwise is an independent study app made by Kodfu Bilisim. Not affiliated with or endorsed by the IET, BSI, City &amp; Guilds, EAL, NET, the ECS, the JIB, NICEIC, NAPIT, MCS, HSE or OZEV. Practice questions are original; always check real installations against your own copy of BS 7671.',
        cta='''<section class="card cta" aria-labelledby="cta-h">
<div class="cta-head"><img src="~/favicon.svg" width="48" height="48" alt=""><h2 id="cta-h">Practise both exams in the Sparkwise app</h2></div>
<p>{{count:bs7671+ecs-hse}} original questions across every Part of BS 7671:2018+A4:2026 and every ECS HS&amp;E syllabus area, timed mock exams in the real format, worked solutions for calculations and explanations that show where to look in the book.</p>
<ul class="plain">
<li>18th Edition: {{count:bs7671}} questions, 60-question mock exams in 2 hours in book order, short mocks, timed Find it fast drills, a maximum Z<sub>s</sub> calculator and a guide to Amendment 4</li>
<li>ECS HS&amp;E: {{count:ecs-hse}} questions, 50-question mock tests in 30 minutes and short mocks</li>
<li>Works offline. No ads, no account.</li>
</ul>
<!--shots-->
<p><strong>Free:</strong> two full topics in each exam, three questions in every other topic, one full mock and one short mock for each exam, a Find it fast round, the maximum Z<sub>s</sub> calculator and checklists.<br><strong>18th Edition + ECS HS&amp;E, £12.99 for 1 year:</strong> every question, every mock exam and every worked solution, for both exams. One payment. Access for 12 months from the day you buy. It does not renew.<br>{{sw:where}}</p>
<p>''' + PLAY_BTN.format(pos="footer") + '''</p>
<p class="muted small">Also in Sparkwise, each sold on its own: <a href="~/pat-testing-exam-2377/">PAT 2377</a>, <a href="~/ev-charging-exam-2921/">EV 2921-34</a>, <a href="~/inspection-testing-exam-2391/">2391</a>, <a href="~/ecs-electrical-safety-unit/">ECS Electrical Safety Unit</a>, <a href="~/am2-knowledge-test/">AM2 knowledge test</a>, <a href="~/ewa-entry-test/">EWA entry test</a> and <a href="~/solar-pv-battery-exam-2922-2923/">solar PV and battery storage</a>, or <a href="~/exams/">all {{count:exams}} exams for {{price:all}} for 1 year</a>.</p>
<p class="muted small"><!--ios:footer--> Sparkwise helps you prepare; it cannot promise a pass.</p>
</section>'''),
    "bluebell": dict(
        host="bluebell.kodfu.com", name="Bluebell", tagline="Life in the UK Test practice",
        pkg="com.kodfu.bluebell", category="EducationalApplication", bundle="bluebell", promote=True, og_image="assets/og.png",
        light="--bg:#FFFFFF;--fg:#14171C;--muted:#4A5260;--line:#E3E6EB;--card:#F6F7F9;--accent:#4A4FB8;--on-accent:#FFFFFF;--chip:#E9EAFF;--ok:#17733A;--okbg:#E7F4EC;--warnbg:#FFF3D6",
        dark="--bg:#111316;--fg:#ECEEF2;--muted:#B4BAC4;--line:#2A2F36;--card:#1A1D22;--accent:#AEB1FF;--on-accent:#111316;--chip:#262A5C;--ok:#4ADE80;--okbg:#10301C;--warnbg:#3A2A08",
        band="--band:#4A4FB8;--band2:#3F44A8;--on-band:#FFFFFF;--band-muted:#E4E5FF;--band-chip:rgba(0,0,0,.18);--band-hl:#FFFFFF;--band-line:rgba(255,255,255,.18);--play:#FFFFFF;--on-play:#3F44A8",
        band_edge="0",
        nav=[("home", "Home", ""), ("guide", "Test guide", "guide/"), ("practice", "Free practice", "practice/")],
        pitch="Practise for the Life in the UK Test on your phone: {{count:all}} original questions and full 24-question mock tests.",
        sticky_sub="Free to try · Pro £6.99 for 1 year",
        appcta_sub="Free to try · Pro £6.99 for 1 year · it does not renew",
        pro_line="Bluebell Pro is £6.99 for 1 year of access: every question, every mock test and every study note. One payment; it does not renew.",
        screens={
            "01-home": ("Life in the UK Test practice", "Bluebell home screen with a readiness score, a test date countdown and today's practice"),
            "02-mock": ("Mock tests like the real one", "A Bluebell mock test: question 7 of 24 with the 45-minute timer"),
            "04-question": ("Clear answers, every time", "An answered Bluebell question with a plain-English explanation and its source"),
            "05-checklist": ("Never miss your refund date", "The Bluebell test-day checklist with the free cancellation deadline"),
            "07-handbook": ("See what's changed since 2013", "Bluebell's Handbook vs today screen: facts that changed since the handbook was printed"),
        },
        shots=["02-mock", "04-question", "07-handbook"],
        notice='<strong>Not a government app.</strong> Bluebell is an independent study app made by Kodfu Bilisim. It does not represent the Home Office, UK Visas and Immigration or any government body, and it is not affiliated with or endorsed by them or by TSO.',
        disclaimer='Not a government app. Bluebell is an independent study app made by Kodfu Bilisim. It is not affiliated with or endorsed by the Home Office, UK Visas and Immigration or TSO (The Stationery Office). Bluebell&#8217;s guides are general information, not immigration advice.',
        cta='''<section class="card cta" aria-labelledby="cta-h">
<div class="cta-head"><img src="~/favicon.svg" width="48" height="48" alt=""><h2 id="cta-h">Want more practice? Get the Bluebell app</h2></div>
<p>{{count:all}} original practice questions across all five chapters of the handbook, plain-English explanations, full mock tests of 24 questions in 45 minutes, spaced review and a mistakes list. It works offline, with no ads and no account.</p>
<!--shots-->
<p><strong>Free:</strong> Chapter 1 in full, six free questions in every other topic, two full mock tests and all the tools.<br><strong>Bluebell Pro, £6.99 for 1 year:</strong> every question, every mock test and every study note. One payment; it does not renew and your card is not charged again.</p>
<p>''' + PLAY_BTN.format(pos="footer") + '''</p>
<p class="muted small"><!--ios--> Bluebell helps you prepare; it cannot promise a pass.</p>
</section>'''),
    "hivis": dict(
        host="hivis.kodfu.com", name="HiVis", tagline="CITB HS&E test practice",
        pkg="com.kodfu.hivis", category="EducationalApplication", bundle="hivis", promote=True, og_image="assets/og.png",
        light="--bg:#FFFFFF;--fg:#14171C;--muted:#4A5260;--line:#E3E6EB;--card:#F6F7F9;--accent:#C2410C;--on-accent:#FFFFFF;--chip:#FFF7ED;--ok:#17733A;--okbg:#E7F4EC;--warnbg:#FFF3D6",
        dark="--bg:#111316;--fg:#ECEEF2;--muted:#B4BAC4;--line:#2A2F36;--card:#1A1D22;--accent:#FDBA74;--on-accent:#111316;--chip:#3A2416;--ok:#4ADE80;--okbg:#10301C;--warnbg:#3A2A08",
        band="--band:#B23A09;--band2:#C2410C;--on-band:#FFFFFF;--band-muted:#FFE7D1;--band-chip:rgba(0,0,0,.2);--band-hl:#FFD400;--band-line:rgba(255,255,255,.18);--play:#FFD400;--on-play:#14171C",
        band_edge="4px solid #FFD400",
        nav=[("home", "Home", ""), ("guide", "Test guide", "guide/"), ("practice", "Free practice", "practice/")],
        pitch="Practise for the CITB HS&amp;E test on your phone: {{count:all}} original questions for seven tests and full 50-question mock tests.",
        sticky_sub="Free to try · Pro £5.99 for 1 year",
        appcta_sub="Free to try · Pro £5.99 for 1 year, every test · it does not renew",
        pro_line="HiVis Pro is £5.99 for 1 year of access: every question and every mock test for all test levels. One payment; it does not renew.",
        screens={
            "01-home": ("Prepare for your HS&E test", "HiVis home screen for the Operatives test with a readiness score and the days left to the test"),
            "02-mock": ("50 questions in 45 minutes", "A HiVis mock test: question 23 of 50 with the 45-minute timer"),
            "04-question": ("Simple English, read aloud", "An answered HiVis question with a simple explanation, its source and a read aloud button"),
            "05-card-finder": ("Find the card you need", "The HiVis Card Finder suggesting a card and the test to practise"),
            "06-choose-test": ("Every test, one payment", "Choosing a test in HiVis: Operatives, Supervisory, Managers and Professionals and specialist tests"),
        },
        shots=["02-mock", "04-question", "05-card-finder"],
        notice='<strong>Not a government app.</strong> HiVis is an independent study app made by Kodfu Bilisim. It is not affiliated with or endorsed by CITB, CSCS, Pearson VUE or HSE, and it does not contain the real test questions.',
        disclaimer='Not a government app. HiVis is an independent study app made by Kodfu Bilisim. It is not affiliated with or endorsed by CITB, CSCS or Pearson VUE.',
        cta='''<section class="card cta" aria-labelledby="cta-h">
<div class="cta-head"><img src="~/favicon.svg" width="48" height="48" alt=""><h2 id="cta-h">Practise every test in the HiVis app</h2></div>
<p>{{count:all}} original questions for the Operatives, Supervisory, Managers and Professionals and specialist HS&amp;E tests, full timed mock tests of 50 questions in 45 minutes, simple explanations with read aloud, a study plan and spaced review. It works offline, with no ads and no account.</p>
<!--shots-->
<p><strong>Free:</strong> three topics in full, three questions in every other topic, one full mock test for each test, the Card Finder and Site words.<br><strong>HiVis Pro, £5.99 for 1 year:</strong> every question and every mock test for all test levels. One payment; it does not renew.</p>
<p>''' + PLAY_BTN.format(pos="footer") + '''</p>
<p class="muted small"><!--ios--> HiVis helps you prepare; it cannot promise a pass.</p>
</section>'''),
    "tickover": dict(
        host="tickover.kodfu.com", name="Tickover", tagline="MOT, tax and insurance reminders",
        pkg="com.kodfu.tickover", category="UtilitiesApplication", promote=False, og_image="assets/og.png",
        # Unpublished from Google Play on 27/11/2026 (owner, ~/Code/tickover/AGENTS.md): no store links, no
        # "coming soon" label (no date is recorded), and only privacy and terms stay indexable (meta `robots`).
        on_play=False, soon="",
        light="--bg:#FFFFFF;--fg:#14171C;--muted:#4A5260;--line:#E3E6EB;--card:#F6F7F9;--accent:#0B6E4F;--on-accent:#FFFFFF;--chip:#D5F2E6;--ok:#17733A;--okbg:#E7F4EC;--warnbg:#FFF3D6",
        dark="--bg:#111316;--fg:#ECEEF2;--muted:#B4BAC4;--line:#2A2F36;--card:#1A1D22;--accent:#4CC9A0;--on-accent:#00261A;--chip:#0F3B2D;--ok:#4ADE80;--okbg:#10301C;--warnbg:#3A2A08",
        band="--band:#0B6E4F;--band2:#0B6E4F;--on-band:#FFFFFF;--band-muted:#D5F2E6;--band-chip:rgba(0,0,0,.18);--band-hl:#FFFFFF;--band-line:rgba(255,255,255,.18);--play:#FFFFFF;--on-play:#0B6E4F",
        band_edge="0",
        nav=[("home", "Home", ""), ("guide", "MOT and tax guide", "guide/")],
        notice='<strong>Not a government service.</strong> Tickover is an independent app made by Kodfu Bilisim. It is not affiliated with or endorsed by DVLA, DVSA, HMRC, TfL or any local council. To tax a vehicle, make a SORN or book an MOT, use GOV.UK.',
        disclaimer='Tickover is an independent app made by Kodfu Bilisim. It is not a government service and is not affiliated with or endorsed by DVLA, DVSA, HMRC, TfL or any local council. For official services, visit <a href="https://www.gov.uk/" rel="noopener">GOV.UK</a>.',
        cta='''<section class="card cta" aria-labelledby="cta-h">
<h2 id="cta-h">Never miss an MOT or tax date</h2>
<p>Tickover keeps your vehicles&#8217; MOT, tax and insurance dates in one place and reminds you before each one runs out. Unlimited vehicles and reminders are free. No account, no ads.</p>
<p><strong>Tickover Pro:</strong> £7.99 a year with a 7-day free trial, or £24.99 once for lifetime. Prices include VAT.</p>
<p><a class="btn" href="~play:footer" rel="noopener">Get Tickover on Google Play</a></p>
<p class="muted small">For Android phones, in the United Kingdom.</p>
</section>'''),
    # Burnerwise (conversion site since 03/12/2026). ONE switch for the Play launch: `on_play`.
    # on_play=False (the app is still in Google Play's review): no link to a listing that does not exist yet. Every
    # `~play:` button becomes a "Coming soon to Google Play" label (expand()), the header pitch offers the free
    # questions instead, there is no sticky bar and no JSON-LD downloadUrl.
    # on_play=True (the public Play page answers 200): buttons, header button and sticky bar go live with their
    # install referrers. Flip it, build, deploy: docs/seo-strategy.md, "Burnerwise". Android only: no App Store wording.
    "burnerwise": dict(
        host="burnerwise.kodfu.com", name="Burnerwise", tagline="CCN1 gas safety revision",
        pkg="com.kodfu.burnerwise", category="EducationalApplication", bundle="burnerwise", promote=True, on_play=True,
        today="2026-12-10", og_image="assets/og.png", ios_line="For Android phones.", paid_name="Burnerwise Pro",
        mocks_line="timed 40-question mock tests of 1 hour in the app&#8217;s own practice format",
        css_extra=(".btn.soon{background:var(--chip);color:var(--fg);border:1.5px dashed var(--accent);cursor:default}\n"
                   ".band .btn.soon{background:var(--band-chip);color:var(--on-band);border-color:var(--band-hl)}\n"
                   ".more-notes{margin-top:16px}\n"),
        light="--bg:#FFFFFF;--fg:#14171C;--muted:#4A5260;--line:#E3E6EB;--card:#F6F7F9;--accent:#0F766E;--on-accent:#FFFFFF;--chip:#F0FDFA;--ok:#17733A;--okbg:#E7F4EC;--warnbg:#FFF3D6",
        dark="--bg:#111316;--fg:#ECEEF2;--muted:#B4BAC4;--line:#2A2F36;--card:#1A1D22;--accent:#2DD4BF;--on-accent:#042F2E;--chip:#134E4A;--ok:#4ADE80;--okbg:#10301C;--warnbg:#3A2A08",
        band="--band:#0F766E;--band2:#134E4A;--on-band:#FFFFFF;--band-muted:#CCFBF1;--band-chip:rgba(0,0,0,.18);--band-hl:#5EEAD4;--band-line:rgba(255,255,255,.18);--play:#FFFFFF;--on-play:#0F766E",
        band_edge="0",
        nav=[("home", "Home", ""), ("exam", "CCN1 guide", "ccn1-exam/"), ("practice", "Free practice", "practice/"),
             ("mock", "Mock exam", "ccn1-mock-exam/"), ("reassess", "Re-assessment", "acs-reassessment/"),
             ("regs", "Gas regulations", "gas-safety-regulations-1998/"), ("faq", "FAQ", "faq/")],
        pitch="Revise for the theory side of CCN1 on your phone: {{count:ccn1}} original questions in {{topics:ccn1}} topics, every answer with its source, and timed mock tests.",
        sticky_sub="Free to try · Pro £9.99 for 1 year",
        appcta_sub="Free to try · Burnerwise Pro £9.99 for 1 year · it does not renew",
        pro_line="Burnerwise Pro is £9.99 for 1 year of access: every question, every mock test and the Find it fast drills. One payment; it does not renew.",
        screens={
            "01-home": ("Revise for your ACS: CCN1", "Burnerwise home screen with a readiness score, the days left to the test and today's practice"),
            "02-results": ("Results by area after every mock", "A Burnerwise practice mock result: 35 of 40 with the score by area (sample data)"),
            "03-topics": ("11 topics, every one sourced", "The Burnerwise topic list for CCN1 with progress in each topic"),
            "04-question": ("Know where the rule is", "An answered Burnerwise question with the explanation and its source, GSIUR 1998 regulation 3(3)"),
            "05-mock": ("Timed 40-question mocks", "A Burnerwise practice mock: question 23 of 40 with the timer and the open book label"),
            "06-find-it-fast": ("Find it fast drills", "A Burnerwise Find it fast drill asking which regulation covers a duty, answered with the explanation"),
            "07-notes": ("Notes for every topic", "A Burnerwise study note on ventilation and air supply"),
            "08-progress": ("Track what needs work", "The Burnerwise progress screen with readiness, a trend and accuracy by topic (sample data)"),
        },
        shots=["05-mock", "04-question", "06-find-it-fast"],
        notice='<strong>Independent study aid.</strong> Burnerwise is made by Kodfu Bilisim. It is not affiliated with, endorsed by or connected to Gas Safe Register, the Health and Safety Executive (HSE), IGEM, any certification body, awarding body or government body, and it does not contain real assessment questions.',
        disclaimer='Burnerwise is an independent study aid made by Kodfu Bilisim. It is not affiliated with, endorsed by or connected to Gas Safe Register, the Health and Safety Executive (HSE), IGEM, any certification body, awarding body or government body. It cannot promise a pass, and it is not a substitute for training, the current regulations, standards and manufacturer&#8217;s instructions, or for assessment at an approved centre.',
        cta='''<section class="card cta" aria-labelledby="cta-h">
<div class="cta-head"><img src="~/favicon.svg" width="48" height="48" alt=""><h2 id="cta-h">Revise for CCN1 in the Burnerwise app</h2></div>
<p>{{count:ccn1}} original practice questions in {{topics:ccn1}} topics, each with an explanation that names the regulation or paragraph it comes from, timed 40-question mock tests, study notes and the &#8220;Find it fast&#8221; look-up drill. It works offline, with no ads and no account.</p>
<!--shots-->
<p><strong>Free:</strong> two full topics (gas escapes and emergency actions, combustion and carbon monoxide), three questions in every other topic and one full mock test: {{free:ccn1}} questions in all.<br><strong>Burnerwise Pro, £9.99 for 1 year:</strong> every question, every mock test and the Find it fast drills. One payment for 12 months; it does not renew and your card is not charged again.</p>
<p>''' + PLAY_BTN.format(pos="footer") + '''</p>
<p class="muted small"><!--ios--> Burnerwise covers the theory side only. It helps you revise; it cannot promise a pass.</p>
</section>'''),
    "fareback": dict(
        host=FAREBACK_HOST, name="FareBack", tagline="Train delay claims and rail passenger rights",
        pkg="com.kodfu.fareback", category="TravelApplication", promote=True, today="2026-12-03", og_image="assets/og.png",
        feature_list=["Checks your exact train with live National Rail data (Darwin and Historical Service Performance)",
                      "Delay evidence for every result, with a PDF", "Claim Pack for the train company's Delay Repay form",
                      "Before you send: checks a claim against the usual rejection reasons",
                      "Ticket reader: fills in a journey from a ticket photo, read on the phone",
                      "Rejection reader: names the train company's reason, compares it with the train data and drafts a reply you edit and send",
                      "Reason-based replies and challenge letters with Rail Ombudsman dates",
                      "Commute checked every travel day, season ticket maths, 28-day look-back (Pro)"]
                     + (["Fill in this page: puts your Claim Pack into the train company's claim form when you tap, for you to check and submit",
                         "Booking e-mail import: share or paste a booking e-mail or PDF ticket, read on the phone"] if fb_live13() else [])
                     + (["Flight delay claims under UK261: what you may be owed, a letter you send the airline, the dates and the next step"] if FAREBACK_FLIGHTS_LIVE else [])
                     + (["TfL delay refunds for the Tube, DLR, London Overground and Elizabeth line: whether one applies and the 28-day limit"] if FAREBACK_LONDON_LIVE else [])
                     + (["Parking ticket appeals for council PCNs and private parking charges: deadlines, grounds and a letter you send"] if FAREBACK_PARKING_LIVE else []),
        light="--bg:#F5F6F3;--fg:#10212B;--muted:#4A5A63;--line:#DCE1DD;--card:#FFFFFF;--accent:#0A6B57;--on-accent:#FFFFFF;--chip:#E2F1EC;--ok:#17733A;--okbg:#E7F4EC;--warnbg:#FFF3D6",
        dark="--bg:#121412;--fg:#E9EFEB;--muted:#A9B3AE;--line:#2E3833;--card:#1B211E;--accent:#4CD9A0;--on-accent:#0A2E22;--chip:#12392B;--ok:#4ADE80;--okbg:#10301C;--warnbg:#3A2A08",
        band="--band:#0A6B57;--band2:#085747;--on-band:#FFFFFF;--band-muted:#D5EFE6;--band-chip:rgba(0,0,0,.18);--band-hl:#FFD66B;--band-line:rgba(255,255,255,.18);--play:#FFFFFF;--on-play:#0A6B57",
        band_edge="0",
        nav=[("home", "Home", ""), ("delay-repay", "Delay Repay", "delay-repay/"), ("operators", "Train companies", "train-companies/"),
             ("commuters", "Commuters", "commuters/"), ("rejected", "Claim rejected?", "rejected-claim/"),
             ("rights", "More rights", "more-rights/"), ("faq", "FAQ", "faq/"), ("support", "Support", "support/")],
        pitch="Train late? FareBack checks your exact train with live National Rail data, tells you what you can claim, gets your Delay Repay claim ready and helps you challenge a refusal."
              + (f" It also helps with {FB_MORE_TXT} and writes what you send." if FB_MORE_KINDS else "") + " Free to use.",
        sticky_sub="Free · checks your trains",
        appcta_sub="Free to use · Pro <!--monthly-->£1.99 a month or £12.99 a year, 7-day free trial on annual<!--/monthly--><!--yearly-->£12.99 a year, 7-day free trial<!--/yearly-->",
        pro_line=("FareBack Pro is £12.99 a year, renews every year at the same price, with a 7-day free trial." if FAREBACK_YEARLY_PRICE_LIVE
                  else "FareBack Pro is £1.99 a month or £12.99 a year, with a 7-day free trial on the annual plan."),
        footer_links='<a href="~/support/">Support</a> · <a href="~/#delete">Delete your data</a> · ',
        screens={
            "01-owed": ("Late train? See what you're owed", "A FareBack journey from Brighton to London Bridge, 34 minutes late, with an estimate of about £6.20 and how it was worked out from National Rail Darwin data (example)"),
            "02-journeys": ("We check every journey for you", "The FareBack home screen with money paid, on its way and to claim, a claim that needs you and today's journeys"),
            "03-claim-pack": ("Your claim, ready in a minute", "A FareBack Claim Pack: every detail the train company's form asks for with a copy button, and a button to open the train company's claim form"),
            "04-deadlines": ("Never miss the 28-day deadline", "The FareBack claims list with the date each claim closes and the days left"),
            "05-commute": ("Your commute, checked daily", "Setting up a commute in FareBack: stations, departure times, travel days and a season ticket (Pro)"),
            "06-tracker": ("Track every claim to payout", "FareBack's paid claims list with the amount and date paid for each claim"),
            "07-money": ("See your money recovered", "FareBack's money screen: £109.75 recovered, by month and by train company (example)"),
            # FareBack 1.2.2 (03/12/2026): rejection reader walk on prod with sample data, and two commuter store shots
            "20-reader-paste": ("Paste their reply", "FareBack's Read their reply screen with a sample rejection from the train company pasted in, and buttons to paste, pick a screenshot or take a photo", (480, 1067)),
            "21-reader-preview": ("This is exactly what's sent", "FareBack's preview: the name and claim reference replaced by placeholders on the phone before anything is sent, with the Send and check button (sample data)", (480, 1067)),
            "22-reader-result": ("Their reason, checked", "What FareBack found: they say the train was on time; National Rail data shows it arrived 40 minutes late, so the claim is worth challenging, with the amount due (sample data)", (480, 1067)),
            "23-reader-reply": ("A reply to edit and send", "The reply FareBack drafted, with the journey, the recorded arrival and the condition of travel it relies on, ready to copy into the train company's form (sample data)", (480, 1067)),
            "24-reply-check": ("Claim rejected? FareBack reads it", "FareBack checking a rejection: their reason against the train data, with the reply below (example)"),
            "25-evidence": ("Proof of every delay", "FareBack's delay evidence: the data source, time checked, train identity and planned against actual times, with a Share delay evidence PDF button (example)"),
            "26-challenge": ("Claim rejected? Challenge it", "A FareBack challenge: the letter, the Delay evidence PDF, links to the claim site and complaints page, and the reply due date (example)"),
        },
        shots=["01-owed", "03-claim-pack", "05-commute"],
        notice='<strong>Independent app.</strong> FareBack is made by Kodfu Bilisim. It is not affiliated with or endorsed by any train company, National Rail, Network Rail, Rail Delivery Group, Great British Railways or the Department for Transport. You submit every claim yourself; the train company decides whether to pay.',
        disclaimer='FareBack is made by Kodfu Bilisim. It is not affiliated with or endorsed by any train company, National Rail, Network Rail, Rail Delivery Group, Great British Railways, the Rail Ombudsman or the Department for Transport' + (', nor with any airline, airport, the Civil Aviation Authority, Transport for London, any council, any parking company, POPLA or the IAS' if FB_MORE_KINDS else '') + '. &#8220;Delay Repay&#8221; is the name of the train companies&#8217; compensation scheme and is used here only to describe that scheme. This site is general information, not legal advice.',
        cta='''<section class="card cta" aria-labelledby="cta-h">
<div class="cta-head"><img src="~/favicon.svg" width="48" height="48" alt=""><h2 id="cta-h">Let FareBack watch your trains</h2></div>
<p>Add a journey or your whole commute and FareBack checks your exact train with live National Rail data once it is due. If you can claim, you see the delay, the train company&#8217;s rule, an estimate and the evidence behind it, and your Claim Pack is ready: every detail with a copy button and a link to the right claim form.<!--v13--> On the claim form, Fill in this page puts those details into the empty boxes for you to check.<!--/v13--> If the claim is rejected, underpaid or ignored, FareBack writes your challenge letter and tracks the dates to the Rail Ombudsman. You submit everything yourself, and every penny goes to you.</p>
''' + (f'<p>The same app also helps with {FB_MORE_TXT}: it works out what you may be owed or which grounds may fit, and by when, writes what you send and keeps a dated record. The check is free, and so is your first claim of each kind. General information, not legal advice.</p>\n' if FB_MORE_KINDS else '') + '''<!--shots-->
<p><strong>Free:</strong> 30 journeys a month, Claim Packs, delay evidence with a PDF, a dated record of every claim, challenge letters with reminders, and an offline Delay Repay calculator with claim links for every train company.<br><!--monthly--><strong>FareBack Pro, £1.99 a month or £12.99 a year</strong> (7-day free trial on annual): <!--/monthly--><!--yearly--><strong>FareBack Pro, £12.99 a year</strong> (renews every year at the same price, with a 7-day free trial): <!--/yearly-->your commute checked every travel day, the full 28-day look-back, season ticket maths, journeys with changes, split tickets and missed connections, a monthly reliability report, unlimited journeys<!--v13-->, claim forms filled in on every claim<!--/v13--> and claim history export. Prices include VAT.</p>
<p>''' + PLAY_BTN.format(pos="footer") + '''</p>
<p class="muted small"><!--ios--> ''' + ("Train claims in Great Britain, plus flights, London travel and parking tickets." if FB_MORE_KINDS else "For train journeys in Great Britain.") + ''' FareBack never takes a cut.</p>
</section>'''),
}

# Sparkwise 1.2.0 (Google Play, 28/11/2026): every new exam is sold on its own inside the one app
# (owner decision 27/11/2026, ~/Code/sparkwise/AGENTS.md; product ids and prices in
# ~/Code/sparkwise/config/sparkwise.json PRODUCTS). `sparkwise_pro_lifetime` (£12.99) keeps covering
# 18th Edition + ECS HS&E; "All exams" (£24.99) covers every exam, present and future.
# A fragment with `pack: <key>` in its meta gets the pack's sticky bar, app boxes, after-questions
# line, closing card (<!--cta-->) and sources card (<!--sources-->). {{price:<key>|pro|all}} prints a price.
PRO_PRICE = "£12.99"
# The terms line of the 1.3.0 paywall on Google Play (~/Code/sparkwise/docs/yearly-access-2026-12-05.md, section 4).
SW_TERMS = "One payment. Access for 12 months from the day you buy. It does not renew."
# Owner decision 14/12/2026 (two routes): the browser shop sells the same products at the same prices (its deploy refuses a
# price that differs from ~/Code/sparkwise/config/sparkwise.json; sw_price_guard() checks the site against both), and a
# purchase unlocks only the version it was made in (terms of sale, section 7).
SW_WHERE = 'Same price in your browser, on Google Play and in the App Store; a purchase unlocks the version you buy it in.'
SITES["sparkwise"]["cta"] = SITES["sparkwise"]["cta"].replace("{{sw:where}}", SW_WHERE)
ALL_EXAMS_PRICE = "£24.99"
C_G = "https://www.cityandguilds.com/qualifications-and-apprenticeships/building-services-industry/electrical-installation/"
PACKS = {
    "cg2377": dict(
        short="PAT 2377", exams=["cg2377"], unlock="PAT 2377", price="£7.99", page="pat-testing-exam-2377/",
        label="PAT testing (2377-77)", what="the C&amp;G 2377-77 PAT testing exam",
        mocks="timed 50-question mocks of 1 hour 45 minutes with the 40-of-50 pass mark",
        shots=["21-pat-mock", "22-pat-explain", "23-pat-result"],
        sources=[("2377 Electrical Equipment Maintenance and Testing", "City & Guilds", C_G + "2377-electrical-equipment-maintenance-and-testing"),
                 ("Maintaining portable electrical equipment (INDG236)", "Health and Safety Executive (HSE)", "https://www.hse.gov.uk/pubns/indg236.htm"),
                 ("Portable appliance testing FAQs", "Health and Safety Executive (HSE)", "https://www.hse.gov.uk/electricity/faq-portable-appliance-testing.htm"),
                 ("The Electricity at Work Regulations 1989", "legislation.gov.uk", "https://www.legislation.gov.uk/uksi/1989/635/contents")]),
    "cg2921": dict(
        short="EV 2921", exams=["cg2921"], unlock="EV 2921-34", price="£7.99", page="ev-charging-exam-2921/",
        label="EV charging (2921-34)", what="the C&amp;G 2921-34 EV charging exam",
        mocks="timed 30-question mocks of 1 hour",
        shots=["03-exams", "32-am2-explain", "24-pat-paywall"],
        sources=[("2921 Electric Vehicle Charging", "City & Guilds", C_G + "2921-electric-vehicle-charging"),
                 ("Regulations: electric vehicle smart charge points", "GOV.UK", "https://www.gov.uk/guidance/regulations-electric-vehicle-smart-charge-points"),
                 ("Infrastructure for charging electric vehicles: Approved Document S", "GOV.UK", "https://www.gov.uk/government/publications/infrastructure-for-charging-electric-vehicles-approved-document-s"),
                 ("BS 7671 18th Edition wiring regulations", "IET", "https://electrical.theiet.org/bs-7671-18th-edition-wiring-regulations/")]),
    "cg2391": dict(
        short="2391", exams=["cg2391", "cg2391-50", "cg2391-51"], unlock="2391-52 + 2391-50 + 2391-51", price="£9.99",
        page="inspection-testing-exam-2391/", label="2391 inspection and testing", what="the C&amp;G 2391-52, 2391-50 and 2391-51 exams",
        mocks="timed mocks in each format: 60 questions in 2 hours for 2391-52, 40 questions in 90 minutes for 2391-50 and 2391-51",
        shots=["03-exams", "22-pat-explain", "50-2391-paywall"],
        sources=[("2391 Initial and Periodic Electrical Inspection and Testing", "City & Guilds", C_G + "2391-initial-and-periodic-electrical-inspection-and-testing"),
                 ("BS 7671 18th Edition wiring regulations", "IET", "https://electrical.theiet.org/bs-7671-18th-edition-wiring-regulations/"),
                 ("Electrical safety standards in the private and social rented sectors", "GOV.UK", "https://www.gov.uk/government/publications/electrical-safety-standards-in-the-private-and-social-rented-sectors-guidance")]),
    "ecs-esu": dict(
        short="ECS ESU", exams=["ecs-esu"], unlock="ECS ESU", price="£7.99", page="ecs-electrical-safety-unit/",
        label="ECS Electrical Safety Unit", what="the ECS Electrical Safety Unit assessment",
        mocks="timed 30-question mocks of 30 minutes with the 21-of-30 pass mark",
        shots=["03-exams", "32-am2-explain", "24-pat-paywall"],
        sources=[("Electrical Safety Unit assessment", "ECS, run by the JIB", "https://www.ecscard.org.uk/content/Electrical-Safety-Unit-Assessment"),
                 ("ECS Related Discipline card", "ECS, run by the JIB", "https://www.ecscard.org.uk/card-types/Related-Disciplines/ECS-Related-Discipline"),
                 ("Electricity at work: safe working practices (HSG85)", "Health and Safety Executive (HSE)", "https://www.hse.gov.uk/pubns/books/hsg85.htm")]),
    "am2": dict(
        short="AM2", exams=["am2"], unlock="AM2 knowledge", price="£9.99", page="am2-knowledge-test/",
        label="AM2 knowledge test", what="the AM2, AM2S and AM2E knowledge test (Section E)",
        mocks="timed 45-question mocks of 90 minutes, the AM2S v1 Section E format",
        shots=["30-am2-mocks", "31-am2-mock", "32-am2-explain"],
        sources=[("AM2", "NET", "https://www.netservices.org.uk/am2/"),
                 ("AM2S v1", "NET", "https://www.netservices.org.uk/am2s-v1/"),
                 ("AM2E", "NET", "https://www.netservices.org.uk/am2e/"),
                 ("AM2 pre-assessment manual", "NET", "https://www.netservices.org.uk/pre-assessment-manual/"),
                 ("AM2E v1 Full Candidate Checklist (October 2026)", "NET", "https://www.netservices.org.uk/wp-content/uploads/2026/10/NET-AM2E-v1-Full-Candidate-Checklist-2610-WE2.pdf")]),
    "ewa": dict(
        short="EWA", exams=["ewa"], unlock="EWA entry test", price="£7.99", page="ewa-entry-test/",
        label="EWA entry test", what="the EWA entry test",
        mocks="timed 50-question mocks of 100 minutes, scored by Part 1 and Part 2",
        shots=["40-ewa-topics", "41-ewa-mock", "42-ewa-result"],
        sources=[("EWA entry test", "Electrotechnical Skills Partnership (TESP)", "https://www.electrical-ewa.org.uk/entry-test/"),
                 ("Experienced Worker Entry Test", "NAPIT", "https://www.napit.org.uk/napit-training/electrical-training/ewet/"),
                 ("BS 7671 18th Edition wiring regulations", "IET", "https://electrical.theiet.org/bs-7671-18th-edition-wiring-regulations/")]),
    "cg2922": dict(
        short="Solar + battery", exams=["cg2922", "cg2923"], unlock="Solar PV 2922 + Battery 2923", price="£7.99",
        page="solar-pv-battery-exam-2922-2923/", label="solar PV and battery storage", what="the C&amp;G 2922-34 solar PV and 2923-34 battery storage exams",
        mocks="timed 30-question mocks of 1 hour for each exam",
        shots=["03-exams", "22-pat-explain", "24-pat-paywall"],
        sources=[("2922 Small Solar Photovoltaic Systems", "City & Guilds", C_G + "2922-small-solar-photovoltaic-systems"),
                 ("2923 Small Electrical Energy Storage Systems", "City & Guilds", C_G + "2923-small-electrical-energy-storage-systems"),
                 ("BS 7671 18th Edition wiring regulations", "IET", "https://electrical.theiet.org/bs-7671-18th-edition-wiring-regulations/")]),
    # 26/12/2026: only while SW_2366_WEB is on (tools/sw_live.py). Then sw_price_guard() stops the build until the app repo sells and ships
    # both exams. {{count:exams}} takes the number of exams everywhere from the app's own content.
    "cg2366": dict(
        short="2366", exams=["cg2366", "cg2366-350"], unlock="2366 exams 350 and 351", price="£7.99", page="2366-exam-350-351/",
        label="2366 exam", what="the C&amp;G 2366 exams 350 and 351",
        mocks="timed mocks in each format: 60 questions in 2 hours for exam 350, 50 questions in 90 minutes for exam 351",
        shots=["03-exams", "22-pat-explain", "24-pat-paywall"],
        sources=[("2366 Level 3 Technical Occupational Entry in Electrical Installation (Diploma)", "City & Guilds",
                  C_G + "2366-level-3-technical-occupational-entry-in-electrical-installation-diploma"),
                 ("BS 7671 18th Edition wiring regulations", "IET", "https://electrical.theiet.org/bs-7671-18th-edition-wiring-regulations/")]),
}
if not sw_live.WEB:
    del PACKS["cg2366"]


def sw_price_guard():
    """Owner decision 14/12/2026 (two routes): the site names one price per unlock for both routes, so it must equal the
    Google Play price (`1y` products of ~/Code/sparkwise/config/sparkwise.json PRODUCTS) and the browser shop's price
    (~/Code/sparkwise/web/shop/shop.json, the shop's source of truth). Stops the build on any difference. When a price
    changes: the app repo first (config, stores, shop.json, terms of sale), then PRO_PRICE, ALL_EXAMS_PRICE and PACKS here."""
    cfgf, shopf = os.path.join(SPARKWISE, "config", "sparkwise.json"), os.path.join(SPARKWISE, "web", "shop", "shop.json")
    if not (os.path.exists(cfgf) and os.path.exists(shopf)):
        raise SystemExit(f"sparkwise: price guard needs {cfgf} and {shopf}")
    want = {frozenset(["ecs-hse", "bs7671"]): PRO_PRICE, frozenset(["*"]): ALL_EXAMS_PRICE,
            **{frozenset(p["exams"]): p["price"] for p in PACKS.values()}}
    play_prices, web_prices = {}, {}
    for entry in json.load(open(cfgf))["PRODUCTS"].split(";"):
        pid, exams, gbp, term, sale = entry.split("|")
        if term == "1y" and "android" in sale.split(","):
            play_prices[frozenset(exams.split(","))] = gbp
    for prod in json.load(open(shopf))["products"]:
        web_prices[frozenset(prod["exams"])] = f"£{prod['price_pence'] / 100:.2f}"
    for exams, gbp in want.items():
        for where, got in (("Google Play (config/sparkwise.json)", play_prices), ("the browser shop (web/shop/shop.json)", web_prices)):
            if got.get(exams) != gbp:
                raise SystemExit(f"sparkwise: site price {gbp} for {sorted(exams)} differs from {where}: {got.get(exams)}")


# ---------- Sparkwise AM2, the 3D app for the AM2 practical (owner 22/12/2026; docs/deployment.md "Sparkwise AM2") ----------
# A separate app from Granta Intella Ltd (repo ~/Code/sparkwise-am2) with one page here, /am2-practical/. Two switches, one per
# button: a button is built only when its target is live, so no dead link is ever public. A third says whether the browser version
# sells: until it does (and until Google Play sells) no sentence may read as if full access can be bought today. After a change: build,
# commit, deploy. The environment overrides them for a test build (AM2_WEB_SALE=1 AM2_PLAY_LIVE=1 python3 tools/build.py sparkwise).
AM2_WEB_LIVE = os.environ.get("AM2_WEB_LIVE", "1") == "1"     # https://am2.sparkwiseapp.co.uk/ answers and starts the app (since 22/12/2026)
AM2_WEB_SALE = os.environ.get("AM2_WEB_SALE", "1") == "1"     # https://am2.sparkwiseapp.co.uk/api/shop says "sale_enabled": true (since 23/12/2026)
AM2_PLAY_LIVE = os.environ.get("AM2_PLAY_LIVE", "1") == "1"   # the Google Play listing is public (since 27/12/2026)
AM2_WEB_URL = "https://am2.sparkwiseapp.co.uk/"
AM2_PKG = "uk.co.sparkwiseapp.am2"
AM2_BUY = AM2_PLAY_LIVE or (AM2_WEB_LIVE and AM2_WEB_SALE)   # full access can be bought somewhere today
AM2_TERMS_OF_SALE = "https://am2.sparkwiseapp.co.uk/legal/terms-of-sale/"   # linked (by the price, in the footer) only while the browser sells
AM2_WEB_PRIVACY = "https://am2.sparkwiseapp.co.uk/legal/privacy/"
AM2_SUPPORT = "https://grantaintella.com/sparkwise-am2"
AM2_PRIVACY = "https://grantaintella.com/sparkwise-am2/privacy"
# Every number on the page, as {{am2:<key>}}. am2_facts_check() compares them with the app repo at each build and prints a line
# when they differ (a warning, not a stop: the app repo is worked on by others).
AM2_FACTS = {"price": "£24.99", "tasks": 26, "a1": 2, "b": 15, "c": 3, "d": 5, "faults": 48, "mock_tasks": 23,
             "mock_time": "3 h 44 min", "stages": 8, "free_tasks": 4, "mini_time": "40 minute", "mini_tasks": 3}


def am2_facts_check():
    repo = os.environ.get("SPARKWISE_AM2", os.path.expanduser("~/Code/sparkwise-am2"))
    try:
        pack = json.load(open(os.path.join(repo, "app/content/packs/core.json")))
        skills = {t["id"]: json.load(open(os.path.join(repo, "app/content/skills", t["id"] + ".json"))) for t in pack["skills"]}
        stages = json.load(open(os.path.join(repo, "app/content/track.json")))["stages"]
        listing = open(os.path.join(repo, "store/play/listing-en-GB.md"), encoding="utf-8").read()
        sections = {x["id"]: len(x["skills"]) for x in pack["sections"]}
    except (OSError, KeyError, TypeError, ValueError) as e:
        print(f"sparkwise: Sparkwise AM2 facts not checked ({type(e).__name__}: {e})")
        return
    minutes = round(sum(skills[t].get("mock_time_s", 0) for t in pack["mock"]) / 60)
    mini = round(sum(skills[t].get("mock_time_s", 0) for t in pack["mock"] if t in pack["free"]) / 60)
    real = {"tasks": len(pack["skills"]), **{k: sections.get(k) for k in ("a1", "b", "c", "d")}, "mock_tasks": len(pack["mock"]),
            "faults": sum(len(((skills[t].get("setting") or {}).get("fault") or {}).get("variants", [])) for t in skills if t.startswith("find_")),
            "mock_time": f"{minutes // 60} h {minutes % 60} min", "mini_time": f"{mini} minute", "mini_tasks": sum(t in pack["free"] for t in pack["mock"]), "stages": len(stages),
            "free_tasks": len(pack["free"])}
    m = re.search(r"\| Default price \| \*\*(£[\d.]+)\*\*", listing)
    real["price"] = m.group(1) if m else None
    off = {k: (AM2_FACTS[k], v) for k, v in real.items() if AM2_FACTS[k] != v}
    if off:
        print(f"sparkwise: WARNING, AM2_FACTS differ from the app repo (page, app): {off}")


def am2_link(route, pos):
    """The one place the AM2 page's own links to the browser version and to Google Play are made, tagged like play_link()."""
    tags = {"utm_source": "sparkwiseapp.co.uk", "utm_medium": "site", "utm_campaign": f"am2-practical--{pos}", "utm_content": pos}
    if route == "web":
        return AM2_WEB_URL + "?" + urllib.parse.urlencode(tags)
    return play(AM2_PKG) + "&referrer=" + urllib.parse.quote("&".join(f"{k}={v}" for k, v in tags.items()), safe="")


def am2_buttons(pos, web="Start in your browser"):
    """The browser button first, Google Play second, each only while its switch is on; Google Play is a "coming soon" label before."""
    btns = []
    if AM2_WEB_LIVE:
        btns.append(f'<a class="btn web" href="{E(am2_link("web", pos))}" rel="nofollow noopener">{web}</a>')
    if AM2_PLAY_LIVE:
        btns.append(f'<a class="btn play" href="{E(am2_link("play", pos))}">Get it on Google Play</a>')
    else:
        btns.append(SOON if AM2_WEB_LIVE else '<span class="btn soon">Coming soon to Google Play and to your browser</span>')
    return '<span class="get">' + " ".join(btns) + "</span>"


# <!--am2box-->: the same short line on the home page and the AM2 pages; how the knowledge pack and the practical app differ.
AM2_BOX = ('<aside class="appcta" aria-label="Sparkwise AM2"><img src="~/assets/am2/icon.webp" width="44" height="44" alt="">'
           '<div><p><strong>Sitting the AM2 practical too?</strong></p>'
           '<p>The AM2 questions in Sparkwise are for Section E, the knowledge test. For the practical sections there is a separate app, Sparkwise AM2, '
           'from Granta Intella Ltd: safe isolation, testing and fault finding in a 3D bay, with timed mocks that are marked.<!--am2:buy--> It is sold on its own.<!--/am2:buy--><!--am2:nobuy--><!--am2:web--> Its free part runs in your browser now.<!--/am2:web--><!--/am2:nobuy--></p>'
           '<p><a href="~/am2-practical/">See the AM2 practical in 3D</a><!--am2:none--> <span class="muted">(coming soon)</span><!--/am2:none--></p></div></aside>')


def am2_expand(body):
    """Sparkwise AM2 copy on any Sparkwise page: numbers {{am2:<key>}}, buttons <!--am2get:<position>-->, and copy that is shown only
    while a switch is on or off: <!--am2:web-->, noweb, play, noplay, any (one route is live), none, sale (the browser version sells),
    nosale, buy (full access can be bought somewhere), nobuy; each closed with <!--/am2:x-->, nested if needed."""
    on = {"web": AM2_WEB_LIVE, "noweb": not AM2_WEB_LIVE, "play": AM2_PLAY_LIVE, "noplay": not AM2_PLAY_LIVE,
          "any": AM2_WEB_LIVE or AM2_PLAY_LIVE, "none": not (AM2_WEB_LIVE or AM2_PLAY_LIVE),
          "sale": AM2_WEB_LIVE and AM2_WEB_SALE, "nosale": not (AM2_WEB_LIVE and AM2_WEB_SALE), "buy": AM2_BUY, "nobuy": not AM2_BUY}
    body = body.replace("<!--am2box-->", AM2_BOX)
    while "<!--am2:" in body:   # they may be nested, so until none is left
        body, n = re.subn(r"<!--am2:(\w+)-->(.*?)<!--/am2:\1-->", lambda m: m.group(2) if on[m.group(1)] else "", body, flags=re.S)
        if not n:
            raise SystemExit(f"sparkwise: a <!--am2:...--> tag is not closed: {body[body.index('<!--am2:'):][:80]!r}")
    body = re.sub(r"<!--am2get:([\w-]+)-->", lambda m: am2_buttons(m.group(1)), body)
    body = body.replace("{{am2:terms}}", E(AM2_TERMS_OF_SALE)).replace("{{am2:support}}", AM2_SUPPORT).replace("{{am2:privacy}}", AM2_PRIVACY).replace("{{am2:webprivacy}}", AM2_WEB_PRIVACY)
    return re.sub(r"\{\{am2:(\w+)\}\}", lambda m: str(AM2_FACTS[m.group(1)]).replace(" h ", "&nbsp;h&nbsp;").replace(" min", "&nbsp;min"), body)


def am2_chrome(cfg):
    """/am2-practical/ keeps the site's header and look, but it is another company's app: its own notice, footer, share card, structured
    data and phone bar, and nothing on it names the maker of Sparkwise (owner 22/12/2026: "kodfu geçmesin"; am2_guard() checks)."""
    legal = f'<a href="{E(AM2_TERMS_OF_SALE)}" rel="noopener">Browser terms of sale</a> · ' if AM2_WEB_LIVE and AM2_WEB_SALE else ""
    maker = "made and sold by" if AM2_BUY else "made by"
    sticky = ""
    if AM2_WEB_LIVE or AM2_PLAY_LIVE:
        sticky = ('<div class="sticky" role="complementary" aria-label="Get Sparkwise AM2"><div class="wrap">'
                  '<img src="{pre}assets/am2/icon.webp" width="36" height="36" alt="">'
                  f'<span class="s-txt"><strong>Sparkwise AM2</strong><small>Free to start{" · 1 year " + AM2_FACTS["price"] if AM2_BUY else ""}</small></span>'
                  + (f'<a class="btn web" href="{E(am2_link("web", "sticky"))}" rel="nofollow noopener">Start in browser</a>' if AM2_WEB_LIVE else "")
                  + (f'<a class="btn play" href="{E(am2_link("play", "sticky"))}">Google Play</a>' if AM2_PLAY_LIVE else "")
                  + "</div></div>\n")
    return dict(
        web_url=None, promote=False, og_image="assets/am2/og.png", og_alt="Sparkwise AM2: AM2 practical rehearsal in 3D", own_sticky=sticky,
        notice=f"<strong>Independent app.</strong> Sparkwise AM2 is {maker} Granta Intella Ltd. It is not affiliated with or endorsed by NET (National Electrotechnical Training) or any awarding body. The steps are written in our own words from public guidance, and the critical steps are our practice rules: the marking scheme of the assessment is not published.",
        disclaimer=f"Sparkwise AM2 is an independent practice app {maker} Granta Intella Ltd. Not affiliated with or endorsed by NET (National Electrotechnical Training) or any awarding body. It is practice for an assessment, never a guide for working on a real installation. Your assessment centre&#8217;s candidate information and your tutor have the final word.",
        foot_links=(f'<a href="{AM2_SUPPORT}" rel="noopener">Support</a> · <a href="{AM2_PRIVACY}" rel="noopener">Privacy policy</a> · '
                    f'<a href="https://grantaintella.com/terms" rel="noopener">Terms of use</a> · {legal}<a href="mailto:info@grantaintella.com">info@grantaintella.com</a>'),
        foot_close=(f'This page sets no cookies. It counts visits, clicks and scrolling anonymously and keeps no IP address (<a href="{AM2_PRIVACY}#website" rel="noopener">how</a>). '
                    "© 2026 Granta Intella Ltd, registered in England and Wales, company number 17611385"))


def am2_ld(url, desc):
    """Structured data of the app: Granta Intella Ltd as the publisher; store and browser addresses only once they are live."""
    org = {"@type": "Organization", "@id": "https://grantaintella.com/#org", "name": "Granta Intella Ltd", "url": "https://grantaintella.com/",
           "email": "info@grantaintella.com"}
    live = AM2_WEB_LIVE or AM2_PLAY_LIVE
    systems = [n for n, on in (("Android", AM2_PLAY_LIVE), ("Web browser", AM2_WEB_LIVE)) if on]
    return {"@context": "https://schema.org", "@type": "SoftwareApplication", "@id": url + "#app", "name": "Sparkwise AM2", "description": desc,
            "applicationCategory": "EducationalApplication", "operatingSystem": ", ".join(systems) or "Android, Web browser", "url": url, "inLanguage": "en-GB",
            "image": url.replace("am2-practical/", "assets/am2/og.png"), "publisher": org, "author": {"@id": org["@id"]},
            "softwareHelp": {"@type": "CreativeWork", "url": AM2_SUPPORT},
            **({"installUrl": play(AM2_PKG), "sameAs": [play(AM2_PKG)]} if AM2_PLAY_LIVE else {}),
            **({"offers": [{"@type": "Offer", "name": "Free part", "price": "0", "priceCurrency": "GBP"}]
                          + ([{"@type": "Offer", "name": "One year of full access", "price": AM2_FACTS["price"].lstrip("£"), "priceCurrency": "GBP"}] if AM2_BUY else [])} if live else {}),
            "featureList": [f"{AM2_FACTS['tasks']} tasks in a 3D assessment bay", f"{AM2_FACTS['faults']} fault versions in fault diagnosis",
                            "Practice with hints", "Timed, marked mocks", f"A from-zero track of {AM2_FACTS['stages']} short stages"]}


def am2_guard(out):
    """The page never names the maker of Sparkwise, and never links a target whose switch is off."""
    f = os.path.join(out, "am2-practical", "index.html")
    doc = open(f, encoding="utf-8").read()
    bad = [w for w in ("kodfu",) if w in doc.lower()]
    bad += [n for n, on, u in (("AM2_WEB_LIVE", AM2_WEB_LIVE, AM2_WEB_URL), ("AM2_PLAY_LIVE", AM2_PLAY_LIVE, AM2_PKG)) if (u in doc) != on]
    if AM2_WEB_SALE and not AM2_WEB_LIVE:
        bad.append("AM2_WEB_SALE needs AM2_WEB_LIVE")
    text = strip_tags(re.sub(r"<script.*?</script>", "", doc, flags=re.S))
    said = "Full access cannot be bought yet." in text   # the one plain sentence, and none of the selling ones
    if said == AM2_BUY or (not AM2_BUY and re.search(r"from the day you buy|sold by|terms of sale", doc, re.I)):
        bad.append("the page must say today's truth about buying (AM2_BUY)")
    if bad:
        sys.exit(f"am2_guard: {os.path.relpath(f, ROOT)}: {bad} (docs/deployment.md, \"Sparkwise AM2\")")


def price(key):
    return {"pro": PRO_PRICE, "all": ALL_EXAMS_PRICE}.get(key) or PACKS[key]["price"]


def pack_key(pack):
    return "|".join(pack["exams"])


def pack_cfg(cfg, key):
    """Site config for a page that sells one exam pack."""
    p = PACKS[key]
    k = pack_key(p)
    one = len(p["exams"]) == 1
    scope = "this exam" if one else "these exams"
    each = "" if one else " in each exam"
    book = facts("sparkwise")["exams"][p["exams"][0]]["mock"].get("openBook")
    free_line = ("{{free:" + k + "}} questions (two full topics and three questions in every other topic" + each + "), "
                 + ("one full mock, one short mock and a Find it fast round" if book else "one full mock and one short mock")
                 + ("" if one else " for each exam"))
    pro_line = (f"The {p['unlock']} unlock is {p['price']} for 1 year of access: every question and every mock for {scope}. "
                f"Or get All exams, {ALL_EXAMS_PRICE} for 1 year: all {{{{count:exams}}}} exams in Sparkwise, and any exam added during your year. "
                f"One payment; it does not renew. Same price in your browser.")
    cta = f'''<section class="card cta" aria-labelledby="cta-h">
<div class="cta-head"><img src="~/favicon.svg" width="48" height="48" alt=""><h2 id="cta-h">Practise {p['what']} in the Sparkwise app</h2></div>
<p>{{{{count:{k}}}}} original questions for {p['what']}, each with an explanation and where to look, and {p['mocks']}. Spaced review brings back the questions you got wrong.</p>
<ul class="plain">
<li>Works offline. No ads, no account.</li>
<li>The same app has the 18th Edition, the ECS HS&amp;E and every other exam: <a href="~/exams/">see all {{{{count:exams}}}}</a>.</li>
</ul>
<!--shots-->
<p><strong>Free:</strong> {free_line}.<br><strong>{p['unlock']}, {p['price']} for 1 year:</strong> every question and every mock for {scope}.<br><strong>All exams, {ALL_EXAMS_PRICE} for 1 year:</strong> all {{{{count:exams}}}} exams in Sparkwise, and any exam added during your year.<br>{SW_TERMS}<br>{SW_WHERE}</p>
<p>''' + PLAY_BTN.format(pos="footer") + '''</p>
<p class="muted small"><!--ios:footer--> Sparkwise helps you prepare; it cannot promise a pass.</p>
</section>'''
    return dict(cfg, pack=key, cta=cta, pro_line=pro_line, shots=p["shots"],
                sticky_sub=f"Free to try · {p['short']}: {p['price']} for 1 year",
                appcta_sub=f"Free to try · {p['price']} for 1 year of {scope} · it does not renew")


# ---------- Sparkwise free pages (owner decision 05/12/2026: "honey pot" pages and a free guide) ----------
# Plan: docs/sparkwise-free-pages-plan-2026-12-05.md. A fragment with meta `offer: open` is a free page:
#  * open chrome: sticky bar, app boxes, after-sample line and closing card never name an app price or "pay once"
#    (owner decision 05/12/2026; other Sparkwise pages name the 1-year prices, see lint_sw_price). They say "free to try" and point
#    to Google Play for the current price. Meta `exam: <key>` (OPEN_SCOPES) scopes the closing card to one exam.
#  * lint_open() stops the build if the page says "pay once", "one-off", "lifetime", "no subscription", "£x once",
#    "official", uses {{price:}} or `pack:`, or contains an em or en dash.
#  * <!--minimock:<exam>[|<exam>][/<topic>] n=10 min=20 [kind=lookup] [ids=a,b] [title="..."]-->: a free timed mini mock
#    from the shipped bank that works with no script (the CSP forbids scripts): radio buttons, CSS :has() marking, CSS
#    counters for the score, an @property countdown, a reset button. Nothing is stored. kind=lookup draws the
#    findItFast items ("Find it in the book"). Questions already shown on the page are never repeated.
#  * <!--sources\nTitle | Publisher | URL | DD/MM/YYYY\n...--> "Where these facts come from" card with read dates.
#  * <!--byline--> who wrote it (independent study app maker) and the date it was checked (meta `updated`).
# App features not yet on Google Play production are gated: copy in <!--shortmock-->…<!--/shortmock--> shows only when
# SW_SHORT_MOCK_LIVE is True, and <!--noshortmock-->…<!--/noshortmock--> only before (off until 1.3.0 reached Play production on 05/12/2026).
SW_SHORT_MOCK_LIVE = os.environ.get("SW_SHORT_MOCK_LIVE", "1") == "1"   # on since 05/12/2026: 1.3.0 (short mock) live on Play
# The closing card and the end of a mini mock for one exam (meta `exam:` on an open page, or the mini mock's exams).
OPEN_SCOPES = {
    "bs7671": dict(what="the 18th Edition exam (C&amp;G 2382-26)", key="bs7671", exams=["bs7671"], label="18th Edition",
                   shots=["03-mock", "04-question", "05-worked"]),
    "ecs-hse": dict(what="the ECS HS&amp;E assessment", key="ecs-hse", exams=["ecs-hse"], label="ECS HS&amp;E",
                    shots=["03-mock", "02-exams", "04-question"]),
    **{k: dict(what=p["what"], key=pack_key(p), exams=p["exams"], label=p["label"], shots=p["shots"]) for k, p in PACKS.items()},
}
OPEN_SCOPES["cg2391-50"] = OPEN_SCOPES["cg2391-51"] = OPEN_SCOPES["cg2391"]
OPEN_SCOPES["cg2923"] = OPEN_SCOPES["cg2922"]
# Screens whose caption, alt text or picture names a price or "pay once": never on an open page. The two home screens
# (11, 20; retired 29/12/2026) carry a card "Pay once, keep it" that no caption tells.
PRICE_SHOTS = {"08-results", "11-exam-switch", "20-pat-home", "24-pat-paywall", "33-am2-paywall", "43-ewa-paywall", "50-2391-paywall"}
# Since 1.3.0 (05/12/2026) these images show wording the app no longer uses ("Pay once", "Lifetime", "One-off"): no Sparkwise
# page shows them (shots_strip and shot_img skip them). Replace with 1.3.0 paywall screens if wanted later.
SITES["sparkwise"]["retired_shots"] = PRICE_SHOTS
OPEN_PRICE_LINE = "The rest unlock in the app: see your store or the browser version for the current price."


def open_cfg(cfg, meta):
    """Site config for a free page (meta `offer: open`): no app price anywhere, Google Play names the price."""
    if meta.get("pack"):
        raise SystemExit("an `offer: open` page must not use `pack:` (its chrome names prices)")
    sc = OPEN_SCOPES.get(meta.get("exam", ""))
    if meta.get("exam") and not sc:
        raise SystemExit(f"unknown exam '{meta['exam']}' in meta `exam:` (OPEN_SCOPES)")
    if sc:
        k = sc["key"]
        first = facts("sparkwise")["exams"][sc["exams"][0]]
        mocks = f"timed {first['mock']['questionCount']}-question mock exams of {duration(first['mock']['minutes'])}"
        head = f"Practise {sc['what']} in the Sparkwise app"
        lead = (f"{{{{count:{k}}}}} original questions for {sc['what']}, each with an explanation and where to look it up, "
                f"and {mocks} in the real format. Spaced review brings back the questions you got wrong.")
        free = f"{{{{free:{k}}}}} questions, one full mock and one short mock are free"
        shots = [s for s in sc["shots"] if s not in PRICE_SHOTS]
    else:
        head = "Keep practising in the Sparkwise app"
        lead = ("{{count:all}} original questions for {{count:exams}} UK electrician exams, from the 18th Edition and the ECS HS&amp;E "
                "to 2391, AM2, EWA, PAT, EV charging and solar PV, each with an explanation and where to look it up, and timed mock exams in the real format.")
        free = "every exam has free questions, one full mock and one short mock"
        shots = ["03-mock", "04-question", "03-exams"]
    cta = f'''<section class="card cta" aria-labelledby="cta-h">
<div class="cta-head"><img src="~/favicon.svg" width="48" height="48" alt=""><h2 id="cta-h">{head}</h2></div>
<p>{lead}</p>
<ul class="plain">
<li>Works offline. No ads, no account.</li>
<li>One app for every exam on your route: <a href="~/exams/">see all {{{{count:exams}}}}</a>.</li>
</ul>
<!--shots-->
<p><strong>Free to try:</strong> {free}. {OPEN_PRICE_LINE}</p>
<p>''' + PLAY_BTN.format(pos="footer") + '''</p>
<p class="muted small"><!--ios:footer--> Sparkwise helps you prepare; it cannot promise a pass.</p>
</section>'''
    return dict(cfg, offer="open", cta=cta, pro_line=OPEN_PRICE_LINE, shots=shots, paid_name="an unlock in the app",
                sticky_sub="Free to try in your browser, on iPhone or Android", appcta_sub="Free to try · current price in the app")


OPEN_BANNED = re.compile(r"pay once|paid once|one-off|one off|lifetime|no subscription|no time limit|keep it forever|"
                         r"£\s?\d+(?:\.\d\d)?\s+once|\{\{price:|[–—]", re.I)


def lint_open(path, doc):
    """Hard rules for the free pages (owner decisions 05/12/2026, docs/seo-strategy.md): stop the build on a break."""
    m = OPEN_BANNED.search(doc)
    if m:
        raise SystemExit(f"sparkwise/{path}: banned wording on an open page: {doc[max(0, m.start() - 60):m.end() + 60]!r}")
    text = strip_tags(re.sub(r'<script type="application/ld\+json">.*?</script>', "", doc, flags=re.S))
    m = re.search(r"\bofficial", text, re.I)
    if m:
        raise SystemExit(f"sparkwise/{path}: never 'official' on an open page: {text[max(0, m.start() - 60):m.end() + 60]!r}")
    if 'href="https://play.google.com/' not in doc:
        raise SystemExit(f"sparkwise/{path}: no Google Play link")


# Every Sparkwise page (05/12/2026, 1.3.0 on Google Play): price wording is "1 year of access ... it does not renew". The old
# lifetime wording stops the build anywhere; "lifetime" and "for life" may appear only in the terms, which say what earlier
# lifetime buyers keep (SW_LIFETIME_OK; since 20/12/2026 the one FAQ answer on it says it without those words, and the home
# page, /exams/ and every selling page carry neither).
SW_OLD_PRICE = re.compile(r"pay once|paid once|one-off|subscription|no time limit|£\s?\d+(?:\.\d\d)?\s+once|"
                          r"\{\{price:[\w|-]+\}\}\s+once|any exam (?:we add|added) later|every exam we add", re.I)
SW_LIFETIME_OK = {"terms/"}


def lint_sw_price(path, doc):
    text = re.sub(r'<script type="application/ld\+json">.*?</script>', "", doc, flags=re.S)
    m = SW_OLD_PRICE.search(text) or (path not in SW_LIFETIME_OK and re.search(r"lifetime|for life(?![\w-])", text, re.I))
    if m:
        raise SystemExit(f"sparkwise/{path}: old price wording: {text[max(0, m.start() - 60):m.end() + 60]!r}")


def lint_sw_shots(files):
    """The same rule for the words inside the app pictures (29/12/2026: one showed "Pay once, keep it" on three pages)."""
    if not shutil.which("tesseract"):
        print("sparkwise: tesseract is not installed, so the words inside the app pictures were NOT checked for old price wording")
        return
    for f in files:
        text = subprocess.run(["tesseract", f, "-", "--psm", "11"], capture_output=True, text=True, check=True).stdout
        m = SW_OLD_PRICE.search(text) or re.search(r"lifetime|for life(?![\w-])", text, re.I)
        if m:
            raise SystemExit(f"{f}: old price wording inside the picture: {m.group(0)!r}; take it again or add it to PRICE_SHOTS")


def sw_gate(body):
    """Copy for app features that are not on Google Play production yet (SW_SHORT_MOCK_LIVE)."""
    on, off = ("shortmock", "noshortmock") if SW_SHORT_MOCK_LIVE else ("noshortmock", "shortmock")
    body = re.sub(rf"<!--{off}-->.*?<!--/{off}-->", "", body, flags=re.S)
    return body.replace(f"<!--{on}-->", "").replace(f"<!--/{on}-->", "")


def open_sources(block, fold=False):
    """<!--sources\nTitle | Publisher | URL | read DD/MM/YYYY\n--> as a dated sources card; on a short page (meta `layout:`) as a fold."""
    items = []
    for line in block.strip().splitlines():
        parts = [p.strip() for p in line.split("|")]
        if len(parts) != 4 or not parts[2].startswith("https://") or not re.fullmatch(r"\d\d/\d\d/\d{4}", parts[3]):
            raise SystemExit(f"<!--sources--> line needs 'Title | Publisher | https://… | DD/MM/YYYY': {line!r}")
        t, p, u, d = parts
        items.append(f'<li><a href="{E(u)}" rel="noopener">{t}</a> <span class="muted">({p}, read {d})</span></li>')
    if fold:
        return ('<details class="fold" id="sources"><summary><h2>Where these facts come from</h2></summary>\n<ul class="plain">\n' + "\n".join(items) +
                '\n</ul>\n<p class="muted small">Rules, fees and centre arrangements change: ask your centre before you book.</p>\n</details>')
    return (f'<section class="card" aria-labelledby="sources-h">\n<h2 id="sources-h">Where these facts come from</h2>\n'
            f'<p class="muted">Each fact on this page comes from one of these public pages, read on the date shown. Rules, fees and '
            f'centre arrangements change, so check them, or ask your centre, before you book.</p>\n<ul class="plain">\n' + "\n".join(items) +
            '\n</ul>\n<p class="muted small">Sparkwise is not linked to any awarding body, assessment body or card scheme.</p>\n</section>')


def byline(meta):
    return (f'<p class="byline">Written by the makers of Sparkwise, an independent study app for UK electrician exams (Kodfu Bilisim). '
            f'Not linked to City &amp; Guilds, EAL, NET, the ECS, the JIB, the IET or any exam body. Free to read, no sign-up. '
            f'Checked {ddmmyyyy(meta.get("updated", TODAY))}.</p>')


MM_KINDS = ("single", "truefalse", "scenario")
# What the mini mock says about books, per exam where the plain open/closed line would claim more than the exam body
# publishes (fact check 05/12/2026, docs/sparkwise-free-pages-factcheck-2026-12-05.md, "Needs a decision" 1 and 2).
MM_BOOK_RULE = {
    "open": "Have your copy of the book open, as you would in the exam.",
    "closed": "Closed book: no notes, as in the real test.",
    "ecs-esu": "No notes: the ECS bans reference material in remote sittings; for a centre sitting, ask your provider.",
    "am2": "Have BS 7671 and the On-Site Guide open: in the real test the centre supplies the books, and you bring none.",
    "ewa": "Have BS 7671 and the On-Site Guide open: NAPIT says its entry test is open book; ask your provider what yours allows.",
}


def mock_questions(brand, spec, n, ids=None, kind="mock", exclude=()):
    """Questions for a mini mock: one answer only, an explanation and a source; spread over the topics by mockWeight
    (topic order kept, like a book-order paper); kind=lookup takes only findItFast items, kind=mock never does."""
    files = load_bundle(brand)
    exams_part, _, topic = spec.partition("/")
    seen, topics, by_id = set(), [], {}
    for e in exams_part.split("|"):
        if f"manifest.{e}.json" not in files:
            raise SystemExit(f"{brand}: unknown exam '{e}' in <!--minimock:{spec}-->")
        for t in files[f"manifest.{e}.json"]["topics"]:
            if t["file"] in seen or (topic and t["id"] != topic):
                continue
            seen.add(t["file"])
            qs = files[t["file"]]["questions"]
            for q in qs:
                by_id[q["id"]] = q
            ok = [q for q in qs if q["type"] in MM_KINDS and len(q["correct"]) == 1 and q.get("source")
                  and len(q.get("explanation", "")) >= 40 and q["id"] not in exclude
                  and (("findItFast" in q.get("tags", [])) == (kind == "lookup"))]
            if ok:
                topics.append((t.get("mockWeight") or 1.0, ok))
    if ids:
        bad = [i for i in ids if i not in by_id or by_id[i]["type"] not in MM_KINDS or len(by_id[i]["correct"]) != 1]
        if bad:
            raise SystemExit(f"{brand}: minimock ids not shipped or not single-answer: {bad}")
        return [by_id[i] for i in ids]
    if not topics:
        raise SystemExit(f"{brand}: no {kind} questions for <!--minimock:{spec}-->")
    total = sum(w for w, _ in topics)
    share = [w * n / total for w, _ in topics]
    take = [min(int(s), len(ok)) for s, (_, ok) in zip(share, topics)]
    for i in sorted(range(len(topics)), key=lambda i: share[i] - int(share[i]), reverse=True):   # largest remainder
        if sum(take) >= n:
            break
        if take[i] < len(topics[i][1]):
            take[i] += 1
    while sum(take) < n and any(take[i] < len(topics[i][1]) for i in range(len(topics))):
        i = max(range(len(topics)), key=lambda i: len(topics[i][1]) - take[i])
        take[i] += 1
    out = []
    for (w, ok), k in zip(topics, take):
        mid = sorted(ok, key=lambda q: (q.get("difficulty") != 2, q["id"]))   # middle difficulty first, stable
        pool = sorted(mid[:k * 3], key=lambda q: q["id"])
        out += [pool[len(pool) // 2]] if k == 1 else (pick(pool, k) if k else [])
    return out[:n]


# The app's free numbered mock on a page (SEO pass 2, 20/12/2026). Free tier guard (coordinator, 20/12/2026): a long mock
# on the site shows only questions of the app's own free Mock 1 for that exam, never a new selection of paid questions.
# This is a port of the app's engine as committed (~/Code/sparkwise app/lib/engine/prng.dart, mock_assembler.dart
# `numbered`, mock_controller.dart `start`, providers.dart `mockPools`): FNV-1a 32 seed, Mulberry32, largest-remainder
# allocation by mockWeight, a seeded slice per topic, book order where the exam asks for it; since content v17/v18 also
# `mock.oneFromFour` (four options and one key only), `mockTopicId` (an item drawn under another topic) and at most one
# member of a linked set (`setId`) per mock. It reads the shipped bundle as the app does (held-back `verify` items
# included, as the app ships them); the page then leaves out what it cannot show (held-back, picture and "Select TWO"
# items) and says how many of the 60 are on the page. Checked against the app's own Dart code of commit 9c1d447 (content
# v18) on 22/12/2026 for all 12 exams (same ids, same order). If the app changes its mock engine, port it again
# (docs/deployment.md, "The app's Mock 1 on a page", says how to check).
_M32 = 0xFFFFFFFF


def _fnv1a32(s):
    """Dart's fnv1a32 over UTF-16 code units, low byte then high byte."""
    h = 0x811C9DC5
    data = s.encode("utf-16-le")
    for i in range(0, len(data), 2):
        for byte in (data[i], data[i + 1]):
            h ^= byte
            h = (h * 0x01000193) & _M32
    return h


def _imul(a, b):
    a_hi, a_lo, b_hi, b_lo = (a >> 16) & 0xFFFF, a & 0xFFFF, (b >> 16) & 0xFFFF, b & 0xFFFF
    return ((a_lo * b_lo) + ((((a_hi * b_lo) + (a_lo * b_hi)) << 16) & _M32)) & _M32


class _SeededRandom:
    def __init__(self, seed):
        self.state = (_fnv1a32(seed) if isinstance(seed, str) else seed) & _M32

    def next_uint32(self):
        self.state = (self.state + 0x6D2B79F5) & _M32
        t = self.state
        t = _imul(t ^ (t >> 15), t | 1)
        t ^= (t + _imul(t ^ (t >> 7), t | 61)) & _M32
        return (t ^ (t >> 14)) & _M32

    def shuffled(self, items):
        out = list(items)
        for i in range(len(out) - 1, 0, -1):
            j = self.next_uint32() % (i + 1)
            out[i], out[j] = out[j], out[i]
        return out


def _allocate(total, pools):
    """MockAssembler.allocate: pools are (topic_id, weight, ids)."""
    result = {p[0]: 0 for p in pools}
    if not pools or total <= 0:
        return result
    target = min(total, sum(len(p[2]) for p in pools))
    wsum = sum(p[1] for p in pools)
    weights = [1.0 / len(pools)] * len(pools) if wsum <= 0 else [p[1] / wsum for p in pools]
    rem, assigned = [], 0
    for i, p in enumerate(pools):
        exact = weights[i] * target
        base = min(math.floor(exact), len(p[2]))
        result[p[0]] = base
        assigned += base
        rem.append((i, exact - math.floor(exact)))
    rem.sort(key=lambda r: (-r[1], r[0]))

    def give(i):
        nonlocal assigned
        tid = pools[i][0]
        if result[tid] >= len(pools[i][2]):
            return False
        result[tid] += 1
        assigned += 1
        return True
    for i, _ in rem:
        if assigned >= target:
            break
        give(i)
    by_weight = sorted(range(len(pools)), key=lambda i: (-weights[i], i))
    progressed = True
    while assigned < target and progressed:
        progressed = False
        for i in by_weight:
            if assigned >= target:
                break
            if give(i):
                progressed = True
    return result


def _slice1(key, ids, k, set_of):
    """MockAssembler._slice for Mock 1: the first k of a topic's seeded order, at most one member of a linked set."""
    left = _SeededRandom(key).shuffled(ids)
    seen = set()
    for i in range(min(k, len(left))):   # _oneMemberPerSet: a second member swaps with a later question of no set in the mock
        s = set_of.get(left[i])
        if s is None or s not in seen:
            seen.add(s)
            continue
        for j in range(k, len(left)):
            t = set_of.get(left[j])
            if t is None or t not in seen:
                left[i], left[j] = left[j], left[i]
                seen.add(t)
                break
    mine, kept = [], set()
    for i in left[:k]:   # no swap left: the second member waits and the slice fills from the next round
        s = set_of.get(i)
        if s is None or s not in kept:
            kept.add(s)
            mine.append(i)
    if len(mine) < k:
        add, rest, extra = [], [], k - len(mine)
        for i in _SeededRandom(f"{key}/round/2").shuffled(ids):
            if i in mine:
                continue
            s = set_of.get(i)
            if len(add) < extra and (s is None or s not in kept):
                kept.add(s)
                add.append(i)
            else:
                rest.append(i)
        mine += add + rest[:extra - len(add)]
    return mine


def app_mock1_ids(exam_id):
    """The ids of the app's numbered Mock 1 for an exam, in the app's order (see the block comment above)."""
    raw = json.load(open(os.path.join(SPARKWISE, "app", "assets", "content", "sparkwise.json")))["files"]
    m = raw.get(f"manifest.{exam_id}.json")
    if not m:
        raise SystemExit(f"sparkwise: no manifest for '{exam_id}' (app Mock 1)")
    mock = m["mock"]
    topics = [t for t in m["topics"] if isinstance(raw.get(t["file"]), dict)]
    weight = {t["id"]: float(t.get("mockWeight") or 0) for t in topics}
    drawn, set_of, group_of = {t["id"]: [] for t in topics}, {}, {}
    for t in topics:
        f = raw[t["file"]]
        rich = [q for q in f.get("richQuestions", []) if isinstance(q, dict)
                and not (isinstance(q.get("minEngine"), (int, float)) and q["minEngine"] > 2)
                and q.get("type", "single") not in ("order", "numeric") and q.get("options") and q.get("correct")]
        for q in list(f.get("questions", [])) + rich:   # mockEligible
            if ("findItFast" in q.get("tags", []) or q.get("type") in ("order", "numeric") or not q.get("options")
                    or (mock.get("oneFromFour") and not (len(q["options"]) == 4 and len(q.get("correct", [])) == 1))):
                continue
            own = q.get("mockTopicId")   # mockTopicOf: only a topic of this exam with a mock share, else its own
            drawn[own if weight.get(own, 0) > 0 else t["id"]].append(q["id"])
            if q.get("setId"):
                set_of[q["id"]] = q["setId"]
        group_of[t["id"]] = t.get("group") or t.get("chapter") or t.get("area") or t.get("part") or f"#{t['id']}"
    pools = [(t["id"], weight[t["id"]], drawn[t["id"]]) for t in topics]
    key = f"sparkwise/{exam_id}/v1"
    counts = _allocate(mock["questionCount"], pools)
    picked = []
    for tid, _, ids in pools:
        k = counts.get(tid, 0)
        if k:
            picked += _slice1(f"{key}/{tid}", ids, k, set_of)
    rng = _SeededRandom(f"{key}/mock/1")
    if not mock.get("bookOrder"):
        return rng.shuffled(picked)
    chosen, out, block, current = set(picked), [], [], None
    for tid, _, ids in pools:
        g = group_of[tid]
        if g != current and block:
            out += rng.shuffled(block)
            block = []
        current = g
        for i in ids:
            if i in chosen:
                chosen.discard(i)
                block.append(i)
    if block:
        out += rng.shuffled(block)
    return out


MM_MAX_MIN = 120


# "Checked against" under a mock (26/12/2026): only documents that somebody of us opened. BS 7671, Guidance Note 3, the On-Site Guide and the
# IET Codes of Practice are sold and were not opened, only public guides on them: an exam without a line here gets no sentence. The texts are
# those of the app manifests since commit f125b6c of ~/Code/sparkwise; kept here because the site is built from the older content that is on sale.
SW_CHECKED = {k: {"date": "2026-12-04", "against": v} for k, v in {
    "cg2377": "HSG107 and public summaries of the IET Code",
    "cg2921": "the C&G 2921 handbook, UK law and IET guides",
    "cg2922": "the C&G 2922 handbook, MCS and network guides",
    "cg2923": "the C&G 2923 handbook and PAS 63100:2024",
    "ecs-esu": "HSE guidance and public guides to BS 7671",
    "ecs-hse": "UK safety law and HSE guidance",
}.items()}
SW_NOT_OPENED = r"(?:BS 7671|Guidance Note 3|GN3|(?:the )?(?:IET )?On-Site Guide|the IET (?:\w+ )?Code)"
SW_CLAIM = re.compile(rf"(?:Checked|[Vv]erified) against {SW_NOT_OPENED}|(?:[Qq]uestions?|[Aa]nswers?)\b[^.]*\b(?:written|taken|come|based|checked|verified) (?:from|on|against) {SW_NOT_OPENED}")


def claims_guard(out):
    """Stops a build that says our questions were checked against, or written from, a book that nobody of us has opened (26/12/2026)."""
    for f in glob.glob(os.path.join(out, "**", "*.html"), recursive=True):
        text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"<style.*?</style>|<(?:/p|/li|/h\d|/td|br|/summary)[^>]*>", ". ", open(f).read(), flags=re.S))))
        m = SW_CLAIM.search(text)
        if m:
            raise SystemExit(f"{os.path.relpath(f, out)}: '{m.group(0)}': that book was not opened, say \"public guidance on BS 7671\"")


def minimock(cfg, path, spec, args, used, seq):
    """A timed mini mock that works without scripts (see the block comment above OPEN_SCOPES). `appmock=1` shows the
    app's free Mock 1 for the exam (only what the page can render; `<!--mm-left-->` in the title says how many are left out)."""
    kind = args.get("kind", "mock")
    n = int(args.get("n", 10))
    ids = [i.strip() for i in args["ids"].split(",")] if args.get("ids") else None
    left_out = 0
    if args.get("appmock") == "1":
        exam_id = spec.partition("/")[0].split("|")[0]
        shown_ok = {q["id"] for f in load_bundle(cfg["bundle"]).values() if isinstance(f, dict)
                    for q in f.get("questions", []) if q["type"] in MM_KINDS and len(q.get("correct", [])) == 1}
        full = app_mock1_ids(exam_id)
        ids = [i for i in full if i in shown_ok]
        left_out = len(full) - len(ids)
    qs = mock_questions(cfg["bundle"], spec, n, ids, kind, used)
    used.update(q["id"] for q in qs)
    n = len(qs)
    exam0 = facts("sparkwise")["exams"][spec.partition("/")[0].split("|")[0]]["mock"]
    same_pace = max(1, round(n * exam0["minutes"] / exam0["questionCount"]))
    minutes = int(args.get("min", n * 2 if kind == "lookup" else same_pace))
    if not 1 <= minutes <= MM_MAX_MIN or (minutes > 60 and minutes % 5):
        raise SystemExit(f"<!--minimock:{spec}--> min must be 1 to 60, or a multiple of 5 up to {MM_MAX_MIN}")
    if "title" in args:
        args = dict(args, title=args["title"].replace("{n}", str(n)).replace("{min}", duration(minutes)).replace("{left}", str(left_out))
                    .replace("{of}", str(n + left_out)))
    mid = f"mm{seq}"   # ids are per page: the first mini mock on a page is #mm1
    exam_id = spec.partition("/")[0].split("|")[0]
    F = facts("sparkwise")
    ex = F["exams"][exam_id]
    sc = OPEN_SCOPES.get(exam_id, {"key": exam_id, "label": ex["short"]})
    k = sc["key"]
    count = fact("sparkwise", "count", k)
    files = load_bundle("sparkwise")
    checked = SW_CHECKED.get(exam_id) or {}
    lookup = kind == "lookup"
    title = args.get("title") or (f"Find it in the book: {n} look-up questions" if lookup else f"Free {ex['short']} mini mock: {n} questions in {minutes} minutes")
    letters = "ABCDEFGH"
    # `parts=60`: a real test that needs that percentage in each of its two parts (the EWA entry test): every question says
    # which part it is from and the end line gives a score for each part. The part comes from the exam's own topic list.
    part_of, part_n, part_pass = {}, [0, 0], int(args.get("parts", 0))
    if part_pass:
        for t in files[f"manifest.{exam_id}.json"]["topics"]:
            m = re.match(r"Part ([12])\b", t.get("part") or "")
            if not m:
                raise SystemExit(f"<!--minimock:{spec}--> parts=: topic {t['id']} has no Part 1 or Part 2")
            part_of.update((q["id"], int(m.group(1))) for q in files[t["file"]]["questions"])
        part_n = [sum(part_of[q["id"]] == x for q in qs) for x in (1, 2)]
    # `steps=1` (26/12/2026, short pages): one question on the screen at a time, still without a script. "Next question" is a link to the
    # next question and CSS :target shows that one (SW_SHORT_CSS), so Back is the question before; the answers stay in the form.
    steps = args.get("steps") == "1"
    items = []
    for i, q in enumerate(qs, 1):
        qid = f"{mid}-q{i}"
        nx = ""
        if steps:
            nx = (f'<p class="mm-nx"><a class="btn" href="#{mid}-q{i + 1}"><span class="a">Skip</span><span class="b">Next question</span></a> '
                  f'<a class="so" href="#{mid}-end">Stop and see my score</a></p>' if i < n else
                  f'<p class="mm-nx"><a class="btn" href="#{mid}-end">See my score</a></p>')
        part = part_of.get(q["id"])
        c = q["correct"][0]
        key_cls, req = ' class="k"', " required"
        opts = "".join(
            f'<input type="radio" name="{qid}" id="{qid}-{j}" value="{j}"{key_cls if j == c else ""}{req if j == 0 else ""}>'
            f'<label for="{qid}-{j}"><b>{letters[j]}</b><span>{E(o)}</span></label>' for j, o in enumerate(q["options"]))
        scen = f'<p class="scenario">{E(q["scenario"])}</p>' if q.get("scenario") else ""
        where = "Where to look" if ex["mock"].get("openBook") else "Source"
        items.append(
            f'<li class="mq{f" p{part}" if part else ""}" id="{qid}"><fieldset><legend>{"Find it" if lookup else "Question"} {i} of {n} · {f"Part {part} · " if part else ""}'
            f'{"True or false?" if q["type"] == "truefalse" else "Choose one answer"}</legend>{scen}<h3>{E(q["stem"])}</h3>'
            f'<div class="mo">{opts}</div>'
            f'<div class="mfb" aria-live="polite"><p class="m-ok">Correct.</p><p class="m-no">Not this one. The answer is {letters[c]}: {E(q["options"][c])}.</p>'
            f'<p>{E(q.get("explanation", ""))}</p><p class="src">{where}: {E(q["source"])}</p></div></fieldset>{nx}</li>')
    mock = ex["mock"]
    pm, qc = mock["passMark"], mock["questionCount"]
    need = -(-pm * n // qc)   # ceiling: the same rate on n questions
    pace = ("Open your copy of the book and aim for about 2 minutes a question, the pace of the real open-book exam."
            if lookup else
            (f"This is the full length and pace of the real test: {n} questions in {duration(minutes)}."
             if n == qc and minutes == mock["minutes"] else
             f"The real-format mock in the app is {qc} questions in {duration(mock['minutes'])}; this is the same pace on {n}."
             if minutes == same_pace else f"You have {minutes} minutes for {n} questions.")
            + " " + (args.get("books") or MM_BOOK_RULE.get(exam_id, MM_BOOK_RULE["open"] if mock.get("openBook") else MM_BOOK_RULE["closed"])))
    pos = "after-drill" if lookup else "after-mock"
    # Sparkwise: the browser button after the questions opens their exam when the page has no exam of its own (guide, chooser,
    # comparison) or this is a whole mock of another exam; a topic drill or look-up drill keeps the page's exam.
    at = ""
    if "app_exam" in cfg and "|" not in spec and (
            cfg["app_exam"] is None or (cfg["app_exam"] != exam_id and "/" not in spec and not lookup)):
        at = "@" + exam_id
    done = (f'<strong>All {n} answered: you got <span class="mm-okc"></span> right,</strong> <span class="mm-p1"></span> of {part_n[0]} in Part 1 and '
            f'<span class="mm-p2"></span> of {part_n[1]} in Part 2. The real test needs at least {part_pass}% in each part: here that is '
            f'{-(-part_pass * part_n[0] // 100)} of {part_n[0]} and {-(-part_pass * part_n[1] // 100)} of {part_n[1]}.' if part_pass else
            f'<strong>All {n} answered: you got <span class="mm-okc"></span> right.</strong> Sparkwise marks its full {E(ex["short"])} mocks against {pm} of {qc}'
            + ("" if n == qc else f"; at that rate you would need {need} of these {n}") + ".")
    if args.get("readiness"):   # /18th-edition-readiness-test/ (27/12/2026): the same questions one at a time, its own result
        return readiness.render(dict(mid=mid, minutes=minutes, title=E(title), items=items, files=files, free=ex["free_set"],
                                     play=PLAY_BTN.format(pos="after-result"), price=OPEN_PRICE_LINE))
    if steps:
        return minimock_steps(cfg, path, dict(mid=mid, minutes=minutes, title=title, n=n, items=items, done=done, part_pass=part_pass, part_n=part_n, args=args,
                                              left=count - n, label=sc["label"], k=k, qc=qc, mock=mock, play=PLAY_BTN.format(pos=pos + at), pos=pos))
    checked_line = f" Checked against {E(checked['against'])} on {ddmmyyyy(checked['date'])}." if checked.get("date") else ""
    return f"""<form class="mm mm-t{minutes}" id="{mid}" aria-labelledby="{mid}-h">
<div class="mm-head">
<h2 id="{mid}-h">{E(title)}</h2>
<p>{pace} Tap an answer to see straight away whether it is right, with the explanation and {"where to look" if mock.get("openBook") else "the source"}. {MM_SAVED_TRACKED if cfg.get('track') else MM_SAVED}</p>
<p><input type="checkbox" class="mm-go" id="{mid}-go"><label class="btn mm-start" for="{mid}-go">Start the {minutes}-minute timer</label> <span class="muted small">or just answer without it.</span></p>
</div>
<ol class="mm-list">
{chr(10).join(items)}
</ol>
<div class="mm-bar" aria-label="Timer and score"><span class="mm-clock" role="timer"></span><span class="mm-tally"><span class="mm-okc"></span> right · <span class="mm-donec"></span> of {n} answered</span><span class="mm-up">Time is up</span><span class="mm-prog"><i></i></span></div>
<section class="card aq mm-end" aria-labelledby="{mid}-e">
<p class="mm-done" role="status">{done}</p>
<h3 id="{mid}-e">There are {count - n:,} more {sc['label']} questions in the app</h3>
<p>The Sparkwise app has all {count:,}, each with an explanation and where to look it up, and timed {qc}-question mock exams of {duration(mock['minutes'])}<!--shortmock--> plus a short mock of a third of the length<!--/shortmock-->. Spaced review brings back the ones you got wrong.</p>
<p><strong>Free to try:</strong> {{{{free:{k}}}}} questions, one full mock and one short mock are free. {OPEN_PRICE_LINE}</p>
<p class="mm-actions">{PLAY_BTN.format(pos=pos + at)} <button type="reset" class="btn ghost">Start again</button></p>
<p class="muted small">Original practice questions written for Sparkwise, not the real paper.{checked_line} <!--ios:{pos}--></p>
</section>
</form>"""


def minimock_steps(cfg, path, m):
    """The same mock for a short page: a heading, one line, one question at a time, and one offer under it. What the long version says
    around it (which mock this is, what is saved) belongs in a fold on the page, <!--mm-saved--> gives the sentence on what is kept."""
    a, (p1, p2) = m["args"], m["part_n"]
    if not a.get("books"):
        raise SystemExit("<!--minimock … steps=1--> needs books=\"one short sentence on the books\"")
    parts = (f' Part 1: <span class="mm-p1"></span> of {p1}. Part 2: <span class="mm-p2"></span> of {p2}. The real test needs at least {m["part_pass"]}% in each part.'
             if m["part_pass"] else "")
    p = PACKS.get(cfg.get("pack"))
    price = f"All {{{{count:{m['k']}}}}}: {p['price']} for 1 year. One payment, it does not renew." if p else OPEN_PRICE_LINE
    return f"""<form class="mm mm-t{m['minutes']} mm-one" id="{m['mid']}" aria-labelledby="{m['mid']}-h">
<div class="mm-head">
<h2 id="{m['mid']}-h">{E(m['title'])}</h2>
<p>{m['n']} questions, one at a time. {E(a['books'])} <input type="checkbox" class="mm-go" id="{m['mid']}-go"><label class="mm-start" for="{m['mid']}-go">Start the {m['minutes']}-minute timer</label></p>
</div>
<ol class="mm-list">
{chr(10).join(m['items'])}
</ol>
<div class="mm-bar" aria-label="Timer and score"><span class="mm-clock" role="timer"></span><span class="mm-tally"><span class="mm-okc"></span> right · <span class="mm-donec"></span> of {m['n']} answered</span><span class="mm-up">Time is up</span><span class="mm-prog"><i></i></span></div>
<section class="card aq mm-end" id="{m['mid']}-end" aria-labelledby="{m['mid']}-e">
<p class="mm-done" role="status">{m['done']}</p>
<p class="mm-part"><strong>You got <span class="mm-okc"></span> right of the <span class="mm-donec"></span> you answered.</strong>{parts} <a href="#{m['mid']}-q1">Back to question 1</a> or <a href="~/{path}">start again</a>.</p>
<h3 id="{m['mid']}-e">{m['left']:,} more {m['label']} questions in the app</h3>
<p>Every answer explained, and timed mocks of {m['qc']} questions in {duration(m['mock']['minutes'])}. <strong>Free to try:</strong> {{{{free:{m['k']}}}}} questions, one full mock and one short mock. {price}</p>
<p class="mm-actions">{m['play']}</p>
</section>
</form>"""


SW_OPEN_CSS = (
    ":root{--bad:#B42318;--badbg:#FDECEA}\n@media (prefers-color-scheme:dark){:root{--bad:#FCA5A5;--badbg:#3A1616}}\n"
    ".answer{border:2px solid var(--accent);border-radius:14px;padding:12px 16px;margin:16px 0;background:var(--card)}\n"
    ".answer>:first-child{margin-top:0}.answer>:last-child{margin-bottom:0}\n"
    ".byline{font-size:.9375rem;color:var(--muted);border-top:1px solid var(--line);border-bottom:1px solid var(--line);padding:8px 0;margin:12px 0 20px;max-width:none}\n"
    "button.btn{border:0;font:inherit;font-weight:700;cursor:pointer}\nbutton.btn.ghost{border:1.5px solid var(--line)}\n"
    "@property --mm-s{syntax:'<integer>';inherits:false;initial-value:0}\n@property --mm-m{syntax:'<integer>';inherits:false;initial-value:0}\n"
    ".mm{display:flex;flex-direction:column;margin:28px 0;counter-reset:mmok mmdone mmp1 mmp2}\n"
    ".mm-head{order:0}.mm-bar{order:1}.mm-list{order:2}.mm-end{order:3}\n"
    ".mm-head h2{margin-top:0}\n"
    ".mm-go{position:absolute;opacity:0;width:1px;height:1px;margin:0}\n.mm-go:focus-visible+.mm-start{outline:3px solid var(--accent);outline-offset:2px}\n"
    ".mm-start{cursor:pointer}\n.mm:has(.mm-go:checked) .mm-start,.mm:has(.mm-go:checked) .mm-start+.muted{display:none}\n"
    ".mm-bar{position:sticky;top:0;z-index:5;display:flex;flex-wrap:wrap;align-items:center;gap:4px 14px;background:var(--band);color:var(--on-band);border-radius:12px;padding:8px 14px;margin:8px 0 0;font-size:.9375rem}\n"
    ".mm-clock{--mm-m:calc(var(--mm-s) / 60 - .5);counter-reset:mmm var(--mm-m) mmss calc(var(--mm-s) - var(--mm-m) * 60);font-weight:800;font-size:1.125rem;font-variant-numeric:tabular-nums;--mm-s:var(--mm-total)}\n"
    ".mm-clock::after{content:counter(mmm) \":\" counter(mmss,decimal-leading-zero)}\n"
    ".mm-okc::after{content:counter(mmok)}.mm-donec::after{content:counter(mmdone)}.mm-p1::after{content:counter(mmp1)}.mm-p2::after{content:counter(mmp2)}\n"
    ".mm-up{visibility:hidden;font-weight:700;color:var(--band-hl)}\n"
    ".mm-prog{flex:1 1 100%;height:4px;background:var(--band-line);border-radius:2px;overflow:hidden}\n"
    ".mm-prog i{display:block;height:100%;background:var(--band-hl);transform-origin:left}\n"
    "@keyframes mm-count{to{--mm-s:0}}@keyframes mm-shrink{to{transform:scaleX(0)}}@keyframes mm-show{to{visibility:visible}}\n"
    ".mm:has(.mm-go:checked) .mm-clock{animation:mm-count calc(var(--mm-total) * 1s) linear forwards}\n"
    ".mm:has(.mm-go:checked) .mm-prog i{animation:mm-shrink calc(var(--mm-total) * 1s) linear forwards}\n"
    ".mm:has(.mm-go:checked) .mm-up{animation:mm-show 1ms linear calc(var(--mm-total) * 1s) forwards}\n"
    + "".join(f".mm-t{m}{{--mm-total:{m * 60}}}" for m in [*range(1, 61), *range(65, MM_MAX_MIN + 1, 5)]) + "\n"
    ".mm-list{list-style:none;margin:12px 0 0;padding:0}\n"
    ".mq{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:16px 18px;margin:0 0 16px;max-width:none}\n"
    ".mq fieldset{border:0;margin:0;padding:0;min-width:0}\n"
    ".mq legend{padding:0;font-size:.875rem;font-weight:700;color:var(--accent);margin:0 0 4px}\n"
    ".mq h3{font-size:1.125rem;margin:0 0 10px}.mq .scenario{font-style:italic;margin:0 0 6px}\n"
    ".mo{position:relative;display:grid;gap:8px;margin:10px 0}\n"
    ".mo input{position:absolute;opacity:0;width:1px;height:1px;margin:0}\n"
    ".mo label{display:flex;gap:10px;align-items:flex-start;min-height:44px;padding:10px 12px;border:1.5px solid var(--line);border-radius:12px;background:var(--bg);cursor:pointer}\n"
    ".mo label b{flex:none;width:1.5em}.mo label span{flex:1}\n"
    ".mo label:hover{border-color:var(--accent)}.mo input:focus-visible+label{outline:3px solid var(--accent);outline-offset:2px}\n"
    ".mq:has(input:checked) .mo label{pointer-events:none;cursor:default}\n"
    ".mq:has(input:checked) .mo input.k+label{border:2px solid var(--ok);background:var(--okbg)}\n"
    ".mo input:not(.k):checked+label{border:2px solid var(--bad);background:var(--badbg)}\n"
    ".mo label::after{flex:none;font-size:.8125rem;font-weight:700;align-self:center}\n"
    ".mq:has(input:checked) .mo input.k+label::after{content:'Correct answer';color:var(--ok)}\n"
    ".mq:has(input.k:checked) .mo input.k+label::after{content:'Your answer: correct'}\n"
    ".mo input:not(.k):checked+label::after{content:'Your answer';color:var(--bad)}\n"
    ".mfb{display:none;border-top:1px solid var(--line);margin-top:10px;padding-top:8px}\n.mq:has(input:checked) .mfb{display:block}\n"
    ".mfb .m-ok{color:var(--ok);font-weight:700}.mfb .m-no{color:var(--bad);font-weight:700}\n"
    ".mq:has(input:not(.k):checked) .m-ok,.mq:has(input.k:checked) .m-no{display:none}\n"
    ".mfb .src{font-size:.875rem;color:var(--muted)}\n"
    ".mq input:checked{counter-increment:mmdone}.mq input.k:checked{counter-increment:mmdone mmok}.mq.p1 input.k:checked{counter-increment:mmdone mmok mmp1}.mq.p2 input.k:checked{counter-increment:mmdone mmok mmp2}\n"
    ".mm :invalid{box-shadow:none}\n.mm-done{display:none;background:var(--okbg);color:var(--fg);border-radius:10px;padding:8px 12px}\n.mm:valid .mm-done{display:block}\n"
    ".mm-actions{display:flex;flex-wrap:wrap;gap:10px}.mm-actions button.btn.ghost{color:var(--on-band);border-color:rgba(255,255,255,.5)}\n"
    # printable questions and answers (<!--qa:-->, owner 12/12/2026): printing a page that has a .qa-print section prints
    # only that section (plus the footer disclaimer), with no menu, buttons, screenshots or sticky bar
    ".qa-q,.qa-key{padding-left:28px}.qa-q>li{margin:0 0 16px}.qa-q .qa-stem{margin:0 0 4px;font-weight:600}\n"
    ".qa-q .opts{margin:0;padding-left:24px}.qa-q .opts li{margin:2px 0}.qa-q .scenario{font-style:italic;margin:0 0 4px}\n"
    ".qa-key li{margin:0 0 10px}.qa-key .src{font-size:.875rem;color:var(--muted)}\n"
    ".print-only{display:none}\n"
    "@media print{:root{color-scheme:light}body{background:#fff;color:#000;font-size:11pt}a{color:inherit;text-decoration:none}"
    "header.site,.sticky,.skip,.actions,.btn,.shot,.shots,.appcta,.cta,.mm-bar,.toc{display:none!important}"
    "main:has(.qa-print)>:not(.qa-print){display:none}.qa-print .print-only{display:block}.screen-only{display:none}"
    ".qa-q>li,.qa-key li{break-inside:avoid}.qa-print h3{break-after:avoid}.sheet #qa-answers{break-before:page}.sheet .qa-q>li{margin:0 0 9px}.sheet .qa-q .opts li{margin:0}.sheet .qa-key .src{font-size:inherit}footer.site{border:0;padding:8px 0 0}"
    "footer.site p:not(:first-child){display:none}}\n")
# Two routes (14/12/2026): the browser button and the Play button side by side, wrapping as a pair on phones.
SW_ROUTES_CSS = (
    ".get{display:inline-flex;flex-wrap:wrap;gap:10px;vertical-align:middle}\n"
    ".band .btn.web{background:var(--play);color:var(--on-play)}\n"
    ".pitch .get{flex:none}\n"
    ".sticky .get,.sticky .btn{flex:none}\n.sticky .btn{padding:0 12px}\n"
    "@media (max-width:480px){.sticky img{display:none}.sticky .wrap{gap:8px}.sticky .btn{padding:0 10px;font-size:.875rem}}\n"
)
# Conversion design (owner 14/12/2026: "siteyi de adam et conversiona odaklansın"; docs/seo-strategy.md, "Sparkwise page
# pattern"). One clear next step per screen: the browser button is the primary action (works for every visitor, nothing to
# install), Google Play the secondary one (outlined, a play mark); "ghost" buttons become plain links; the top of every page
# (crumb, h1, lead, buttons, price line) is one panel; the "after the questions" and closing cards are dark brand bands;
# the independence notice is a calm note after the first screen, not a yellow warning on top. Phone first (390 px).
SW_DESIGN_CSS = (
    "body{font-size:1.0625rem}\n"
    ".exam-go{list-style:none;margin:12px 0;padding:0;display:flex;flex-wrap:wrap;gap:8px}.exam-go a{display:inline-block;min-height:44px;padding:10px 14px;border:1.5px solid var(--line);border-radius:999px;text-decoration:none;font-weight:600;background:var(--bg)}.exam-go a:hover{border-color:var(--accent)}\n"
    ".diagram{margin:20px 0}.diagram svg{display:block;width:100%;max-width:640px;height:auto}\n"
    ".btn{min-height:50px;border-radius:12px;gap:8px}\n"
    ".btn.web{background:var(--play);color:var(--on-play);box-shadow:inset 0 -2px 0 rgba(0,0,0,.16);font-size:1.0625rem}\n"
    ".btn.web::after{content:'\\2192';font-weight:800}\n"
    ".btn.play{background:transparent;color:var(--fg);border:1.5px solid var(--muted);font-weight:700}\n"
    ".btn.play::before{content:'';width:0;height:0;border-left:10px solid currentColor;border-top:6px solid transparent;border-bottom:6px solid transparent}\n"
    ".band .btn.play,.sticky .btn.play,.aq .btn.play,.cta .btn.play{background:transparent;color:var(--on-band);border:1.5px solid rgba(255,255,255,.5)}\n"
    ".band .btn.web,.sticky .btn.web{background:var(--play);color:var(--on-play)}\n"
    ".btn.web:hover{filter:brightness(1.05)}.btn.play:hover{border-color:currentColor}\n"
    ".get{display:flex;flex-wrap:wrap;gap:10px;align-items:center}\n"
    ".actions{display:flex;flex-wrap:wrap;align-items:center;gap:4px 18px}\n"
    ".actions .get{flex:1 1 100%;margin-bottom:6px}\n"
    ".actions .btn.ghost{min-height:44px;padding:0;border:0;background:none;color:var(--accent);font-weight:600;text-decoration:underline;text-underline-offset:3px}\n"
    ".band .actions .btn.ghost{color:var(--on-band)}\n"
    ".intro{background:var(--chip);border:1px solid var(--line);border-radius:20px;padding:16px 18px 6px;margin:0 0 24px}\n"
    ".intro h1{margin-top:4px}.intro .crumb{margin-bottom:4px}\n"
    ".intro .lead{font-size:1.125rem}\n"
    ".intro .facts,.hero .micro{font-size:.9375rem;color:var(--muted);margin:6px 0 12px}\n"
    ".micro{font-size:.9375rem;font-weight:600;margin:4px 0 8px}\n"
    ".hero .micro{color:var(--band-muted)}\n"
    ".notice{background:transparent;border:1px solid var(--line);border-left:4px solid var(--muted);border-radius:10px;color:var(--muted);font-size:.875rem;line-height:1.5;padding:10px 14px;margin:20px 0}\n"
    ".notice strong{color:var(--fg)}\n"
    ".aq,.cta{background:linear-gradient(180deg,var(--band),var(--band2));color:var(--on-band);border:1px solid var(--band-line);border-radius:20px;padding:20px}\n"
    ".aq a,.cta a{color:var(--on-band)}.aq .muted,.cta .muted,.aq .ios,.cta .ios{color:var(--band-muted)}\n"
    ".aq h2,.cta h2{color:var(--on-band)}.cta .shot{border-color:var(--band-line)}\n"
    ".appcta{border-radius:16px}\n"
    ".nudge{display:flex;flex-wrap:wrap;align-items:center;gap:10px 16px;background:var(--chip);border:1px solid var(--line);border-radius:16px;padding:14px 16px;margin:0 0 16px}\n"
    ".nudge p{margin:0;flex:1 1 260px;font-weight:600}\n"
    # home: exam chooser, how it works, plans
    ".tiles{list-style:none;margin:14px 0 8px;padding:0;display:grid;grid-template-columns:1fr 1fr;gap:10px}\n"
    ".tiles li{margin:0;max-width:none}\n"
    ".tiles a{display:flex;flex-direction:column;justify-content:center;gap:2px;min-height:84px;height:100%;padding:12px 14px;border:1.5px solid var(--line);border-radius:14px;background:var(--card);color:var(--fg);text-decoration:none}\n"
    ".tiles a:hover{border-color:var(--accent)}\n"
    ".tiles strong{font-size:1.0625rem;line-height:1.25}.tiles span{font-size:.8125rem;line-height:1.35;color:var(--muted)}\n"
    ".tiles .main a{border-color:var(--accent)}\n"
    ".steps{list-style:none;counter-reset:st;margin:14px 0;padding:0;display:grid;gap:12px}\n"
    ".steps li{counter-increment:st;position:relative;margin:0;padding:2px 0 2px 52px;max-width:none}\n"
    ".steps li::before{content:counter(st);position:absolute;left:0;top:0;width:38px;height:38px;border-radius:50%;background:var(--play);color:var(--on-play);font-weight:800;display:flex;align-items:center;justify-content:center}\n"
    ".plans{gap:12px}\n"
    ".plan{position:relative;display:flex;flex-direction:column}\n"
    ".plan .price{font-size:1.75rem;line-height:1.1;margin:2px 0 10px}.plan .price small{font-size:.9375rem;font-weight:600;color:var(--muted)}\n"
    ".plan ul{flex:1}.go{margin:0}.go .btn{width:100%}.go .small{display:block;margin-top:6px;text-align:center}\n"
    ".nudge .go{flex:1 1 260px}\n"
    ".plan.pro{border:2px solid var(--play);box-shadow:0 6px 24px rgba(0,0,0,.08)}\n"
    ".plan.pro h3{margin-top:12px}\n"
    ".badge{position:absolute;top:-12px;left:16px;background:var(--play);color:var(--on-play);font-size:.8125rem;font-weight:800;padding:3px 10px;border-radius:999px}\n"
    ".terms-line{font-size:.9375rem}\n"
    ".hero .lead{font-size:1.1875rem;color:var(--on-band)}\n"
    ".hero .actions{margin:18px 0 4px}\n"
    ".hero .get .btn{min-height:54px}\n"
    # phones: a compact header, full-width buttons, the panel instead of the header pitch
    "@media (max-width:759px){header.site{margin-bottom:16px}.brand{margin:8px 0 6px;gap:10px}.brand svg,.brand .mark{width:36px;height:36px;border-radius:9px}"
    ".brand strong{font-size:1.125rem}.brand small{font-size:.8125rem}nav.main ul{padding-bottom:8px}nav.main a{min-height:40px;padding:0 12px;font-size:.875rem}"
    "body:has(.intro) .pitch{display:none}.get .btn{flex:1 1 100%}.sticky .get .btn{flex:none}"
    ".hero{padding:4px 0 24px;gap:12px}.hero h1{font-size:1.75rem;margin:6px 0 10px}.hero .lead{font-size:1.0625rem}.hero .shot{width:min(210px,56vw)}"
    ".intro{margin-left:-6px;margin-right:-6px;padding:14px 14px 4px}.intro h1{font-size:1.5rem}.intro .lead{font-size:1.0625rem}.intro .facts{font-size:.875rem}"
    ".btn.web{font-size:1rem;padding:0 16px}"
    ".sticky .s-txt{display:none}.sticky .btn{flex:1 1 auto;padding:0 10px;font-size:.9375rem}.sticky .btn.web{flex:1.4 1 auto}}\n"
    "@media (min-width:640px){.tiles{grid-template-columns:repeat(3,1fr)}.plans{grid-template-columns:1fr 1fr}}\n"
    "@media (min-width:900px){.home .tiles{grid-template-columns:repeat(5,1fr)}}\n"
    "@media (min-width:760px){.hero{grid-template-columns:1fr 280px}.hero .shot{width:280px}.hero h1{font-size:2.5rem;line-height:1.12}.actions .get{flex:0 1 auto}}\n"
    "@media (prefers-color-scheme:dark){.plan.pro{box-shadow:none}.btn.web{box-shadow:none}}\n"
)
# The App Store button (26/12/2026, sw_app_store()): the same outlined look as Google Play, a small phone shape as its mark (Apple's logo may
# only be used inside Apple's own badge). On phones the two stores share one row. On an iPhone or iPad (only WebKit on
# iOS knows -webkit-touch-callout) the App Store stands first, and in the bottom bar in the place of Google Play.
SW_IOS_CSS = (
    ".btn.apple{background:transparent;color:var(--fg);border:1.5px solid var(--muted);font-weight:700}\n"
    ".btn.apple::before{content:'';box-sizing:border-box;width:10px;height:16px;border:2px solid currentColor;border-radius:3px}\n"
    ".band .btn.apple,.sticky .btn.apple,.aq .btn.apple,.cta .btn.apple{background:transparent;color:var(--on-band);border:1.5px solid rgba(255,255,255,.5)}\n"
    ".btn.apple:hover{border-color:currentColor}\n"
    ".sticky .btn.apple{display:none}\n"
    "@media (max-width:759px){.get .btn.play,.get .btn.apple{flex:1 1 calc(50% - 5px);padding:0 10px}}\n"
    "@media (min-width:760px){.pitch .get{flex:0 0 290px}.pitch .get .btn{flex:1 1 calc(50% - 5px);padding:0 10px}.pitch .get .btn.web{flex:1 1 100%}}\n"
    "@supports (-webkit-touch-callout:none){.get .btn.apple{order:1}.get .btn.play{order:2}.sticky .btn.play{display:none}.sticky .btn.apple{display:inline-flex}}\n"
)
# Printable sheets (link earning, owner 22/12/2026; docs/deployment.md "Printable sheets"): one `<section class="qa-print sheet">`
# per page is the sheet. On screen it is a white page in both colour schemes; printed, it is the only thing on the paper
# (the .qa-print rules above) and must fit one A4 page. No script: the browser prints it, and the same sheet is offered as
# a PDF (tools/sheets_pdf.py). `.copy` is the text a centre can select and paste on its own page.
SW_SHEET_CSS = (
    ".sheet{--fg:#14171C;--muted:#4A5260;--line:#C4CAD4;--accent:#1D4ED8;color-scheme:light;background:#fff;color:#14171C;border:1px solid var(--line);border-radius:8px;"
    "box-shadow:0 6px 24px rgba(0,0,0,.12);padding:20px;margin:24px 0;font-size:.9375rem;line-height:1.45}\n"
    ".sheet p,.sheet li{max-width:none}.sheet p{margin:6px 0}.sheet h2{font-size:1.375rem;margin:4px 0 6px}.sheet h3{font-size:1rem;margin:14px 0 4px}\n"
    ".sheet-top{display:flex;align-items:center;gap:8px;font-size:.875rem;color:var(--muted);border-bottom:2px solid #FFC21A;padding-bottom:6px}.sheet-top img{width:22px;height:22px}.sheet-top strong{color:var(--fg)}\n"
    ".ticks{list-style:none;margin:4px 0;padding:0}.ticks li{position:relative;margin:5px 0;padding-left:24px}\n"
    ".ticks li::before{content:'';position:absolute;left:0;top:.14em;width:13px;height:13px;border:1.5px solid #14171C;border-radius:3px}\n"
    "ol.ticks{counter-reset:tk}ol.ticks li{counter-increment:tk;padding-left:48px}ol.ticks li::after{content:counter(tk) '.';position:absolute;left:22px;top:0;font-weight:700}\n"
    "ol.ticks.on{counter-reset:none}.sheet .box{border:1.5px solid var(--line);border-radius:6px;padding:6px 10px;margin:8px 0}\n"
    ".sheet table{font-size:.875rem}.sheet th,.sheet td{padding:4px 6px}.sheet-foot{border-top:1px solid var(--line);margin-top:12px;padding-top:6px;font-size:.8125rem;color:var(--muted)}\n"
    ".copy{border:1.5px dashed var(--muted);border-radius:10px;padding:10px 14px;background:var(--card);user-select:all;-webkit-user-select:all;overflow-wrap:anywhere}\n"
    "code.copy{display:block;font-size:.875rem;line-height:1.5}.tutors{border-top:1px solid var(--line);padding-top:12px;margin-top:20px}\n"
    "@media (min-width:640px){.sheet{padding:28px 32px}.sheet .cols{display:grid;grid-template-columns:1fr 1fr;gap:0 24px}}\n"
    "@media (max-width:639px){.sheet table.wide{min-width:600px}}\n"
    "@page sheet{size:A4 portrait;margin:11mm 13mm}\n"
    "@media print{.sheet{page:sheet;border:0;border-radius:0;box-shadow:none;padding:0;margin:0;font:400 10pt/1.36 Arial,Helvetica,sans-serif}.sheet.large{font-size:10.7pt}"
    ".sheet h2{font-size:15pt}.sheet h3{font-size:10.5pt;margin:8px 0 2px}.sheet p{margin:4px 0}.sheet .ticks li{margin:3px 0}.sheet table{font-size:8.8pt;margin:4px 0}.sheet.large table{font-size:10pt}.sheet th,.sheet td{padding:2.5px 5px}"
    ".sheet .table-wrap{margin:4px 0;overflow:visible}.sheet .cols{display:grid;grid-template-columns:1fr 1fr;gap:0 18px}.sheet-foot{font-size:8pt;margin-top:8px}.sheet-foot a{text-decoration:none}"
    "main:has(.sheet){max-width:none;padding:0;margin:0}body:has(.sheet) footer.site{display:none}}\n"
)
# /am2-practical/ (22/12/2026): the app's name row, the wide picture of the bay, the four sections, and the label before launch.
SW_AM2_CSS = (
    ".btn.soon{background:transparent;color:var(--muted);border:1.5px dashed var(--muted);cursor:default;padding:10px 18px;font-weight:600}\n"
    ".band .btn.soon,.cta .btn.soon{background:var(--band-chip);color:var(--on-band);border-color:var(--band-hl)}\n"
    # the film is a picture that links to YouTube: no player on the page, so no cookie and no request to anyone else
    ".film{position:relative;display:block}.film::after{content:'';position:absolute;left:51.5%;top:50%;width:76px;height:76px;margin:-38px 0 0 -38px;border-radius:50%;background:var(--play);box-shadow:0 6px 24px rgba(0,0,0,.35)}"
    ".film::before{content:'';position:absolute;z-index:1;left:51.5%;top:50%;margin:-15px 0 0 -8px;border-left:25px solid var(--on-play);border-top:15px solid transparent;border-bottom:15px solid transparent}.film:hover::after{filter:brightness(1.08)}\n"
    "@media (max-width:480px){.film::after{width:54px;height:54px;margin:-27px 0 0 -27px}.film::before{margin:-11px 0 0 -6px;border-left-width:18px;border-top-width:11px;border-bottom-width:11px}}\n"
    # the screens are cut from the app's store pictures, with a phone's own round corners
    ".shot[src*='am2p-']{border-radius:6.6%/3.4%;border:0}.duo .shot,.shots .shot[src*='am2p-']{box-shadow:0 0 0 1px var(--line)}\n"
    ".am2-id{display:flex;align-items:center;gap:12px;margin:0 0 10px;font-weight:700;color:var(--on-band)}.am2-id img{width:52px;height:52px;border-radius:12px;flex:none}"
    ".am2-id small{display:block;font-weight:600;font-size:.875rem;color:var(--band-hl)}\n"
    ".bay{margin:4px 0 28px}.bay img{display:block;width:100%;height:auto;border-radius:20px;border:1px solid var(--line)}.bay figcaption{font-size:.9375rem;color:var(--muted);margin-top:8px}\n"
    ".secs{list-style:none;margin:16px 0;padding:0;display:grid;gap:12px}\n"
    ".secs li{margin:0;max-width:none;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:16px 18px;display:grid;grid-template-columns:52px 1fr;grid-template-rows:auto 1fr;gap:4px 14px;align-items:start}\n"
    ".secs b{grid-row:span 2;display:flex;align-items:center;justify-content:center;width:52px;height:52px;border-radius:14px;background:var(--chip);color:var(--accent);font-size:1.375rem;font-weight:800}\n"
    ".secs h3{margin:0;font-size:1.125rem}.secs h3 small{display:block;font-size:.875rem;font-weight:600;color:var(--muted)}.secs p{margin:4px 0 0;font-size:1rem}\n"
    "@media (min-width:760px){.secs{grid-template-columns:1fr 1fr}.bay{margin:0 0 36px}}\n"
    "@media (min-width:900px){.features.duo{max-width:none;grid-template-columns:1fr 1fr;gap:28px 36px}.duo .feature{grid-template-columns:190px 1fr;gap:22px;align-items:start;margin:8px 0}.duo .feature .shot{width:190px}.duo .feature h3{margin-top:14px}}\n"
)
# Short pages (owner 26/12/2026: "her yerden bilgi fışkırıyor"; docs/seo-strategy.md, "Sparkwise page pattern"): meta `layout: tool` or
# `layout: info`. The tool or the answer is on the first phone screen, the rest is folded, and nothing here touches a page without the meta.
SW_SHORT_CSS = (
    ".short h1{margin:0 0 6px}.short .lead{font-size:1.0625rem;line-height:1.5;margin:0 0 10px}.short h2{margin:28px 0 6px}\n"
    ".short .notice{margin:16px 0}\n"
    ".before{border-left:4px solid var(--accent);padding:2px 0 2px 14px;margin:18px 0;line-height:1.55}\n"
    ".fold .mm-head h2{display:none}.short .answer{margin:10px 0}\n"
    ".prices td:first-child{width:38%;font-size:1.0625rem}\n"
    ".at{scroll-margin-top:96px}\n"
    ".folds{margin:28px 0;border-bottom:1px solid var(--line)}.fold{margin:0;border-top:1px solid var(--line)}\n"
    ".fold>summary{list-style:none;justify-content:space-between;gap:16px;min-height:52px;padding:8px 2px}.fold>summary::-webkit-details-marker{display:none}\n"
    ".fold>summary::after{content:'';flex:none;width:9px;height:9px;margin-right:6px;border-right:2px solid var(--accent);border-bottom:2px solid var(--accent);transform:rotate(45deg)}.fold[open]>summary::after{transform:rotate(225deg)}\n"
    ".fold>summary :is(h2,h3){font-size:1.0625rem;margin:0}.fold>summary:hover :is(h2,h3),.fold[open]>summary :is(h2,h3){color:var(--accent)}.fold[open]{padding-bottom:12px}.fq{margin-top:8px}\n"
    "@media screen{.fold.next:not([open])+*,.fold.next+.qa-print:not(.sheet)>h2{display:none}}\n"
    "@media print{main>.folds:has(.qa-print){display:block;margin:0;border:0}.folds:has(.qa-print)>:not(.qa-print){display:none}}\n"
    "@media (max-width:759px){.short header.site{margin-bottom:12px}.short .pitch,.short .crumb{display:none}.short h1{font-size:1.5rem}.short.home .hero .shot{display:none}.short .table-wrap table{font-size:.9375rem;line-height:1.45}.short .table-wrap th,.short .table-wrap td{padding:8px 6px}.short .table-wrap th:first-child,.short .table-wrap td:first-child{padding-left:0}.short.home .hero{padding-bottom:16px}}\n"
    # one question at a time; a browser without :has() shows them all, as the long version does
    ".mm-one{margin:14px 0 24px}.mm-one .mm-head h2{font-size:1.1875rem;margin:0}.mm-one .mm-head p{margin:2px 0 0}.mm-one .mm-start{color:var(--accent);font-weight:600;text-decoration:underline;text-underline-offset:3px;display:inline-block;padding:4px 0}\n"
    ".mm-one .mm-end{margin-top:4px}.mm-one .mm-end h3{margin-top:0}.mm-part{display:none}.mm-one .mq{margin-bottom:12px;scroll-margin-top:64px}.mm-one .mm-end{scroll-margin-top:64px}\n"
    ".mm-nx{display:flex;flex-wrap:wrap;align-items:center;gap:6px 18px;margin:14px 0 0}.mm-nx .so{padding:10px 0}\n"
    "@supports not selector(:has(*)){.mm-nx{display:none}}\n"
    "@supports selector(:has(*)){.mm-one .mm-list{position:relative}"
    # hidden, not display:none: the counters of the score only count what is in the layout
    ".mm-one:has(.mq:target,.mm-end:target) .mq:not(:target),.mm-one .mq:not(:first-child):not(:target){position:absolute;visibility:hidden;height:0;overflow:hidden;padding:0;margin:0;border:0}"
    ".mm-one .mm-nx .b,.mm-one .mm-nx .so{display:none}.mm-one .mq:has(.mo input:checked) .mm-nx .b{display:inline}.mm-one .mq:has(.mo input:checked) .mm-nx .a{display:none}"
    ".mm-one:has(.mo input:checked) .mm-nx .so{display:inline}.mm-one .mq:not(:has(.mo input:checked)) .mm-nx .btn:has(.a){background:transparent;color:var(--accent);border:1.5px solid var(--line)}"
    ".mm-one:not(:has(.mm-go:checked)) .mm-clock,.mm-one:not(:has(.mm-go:checked)) .mm-prog{display:none}.mm-one:has(.mm-end:target):not(:valid) .mm-part{display:block}"
    # the score bar from the first answer on; the offer only with the score; the sticky bar steps aside while somebody answers
    ".mm-one:not(:has(:checked)) .mm-bar,.mm-one:not(:valid) .mm-end:not(:target){display:none}"
    "body:has(.mm-one .mo input:checked):not(:has(.mm-one:valid,.mm-end:target)) .sticky{display:none}}\n"
)
SITES["sparkwise"]["css_extra"] = SW_OPEN_CSS + SW_ROUTES_CSS + SW_DESIGN_CSS + SW_SHEET_CSS + SW_AM2_CSS + SW_SHORT_CSS + SW_IOS_CSS


def top_nodes(body):
    """[(tag, attributes, start, end)] of the elements at the top level of a fragment, to split it into its sections."""
    lines, pos = [0], 0
    for ln in body.split("\n"):
        pos += len(ln) + 1
        lines.append(pos)
    out, stack = [], []

    class P(HTMLParser):
        def at(self):
            row, col = self.getpos()
            return lines[row - 1] + col

        def handle_starttag(self, tag, attrs):
            if tag in page_words.VOID:
                return
            if not stack:
                out.append([tag, dict(attrs), self.at(), None])
            stack.append(tag)

        def handle_endtag(self, tag):
            while stack:
                if stack.pop() == tag:
                    break
            if not stack and out and out[-1][3] is None:
                out[-1][3] = body.index(">", self.at()) + 1
    P().feed(body)
    return out


def sw_short_src(body, meta, path):
    """A long fragment as a short page (meta `layout:` with `open:`, owner 26/12/2026), before its placeholders are filled. The sections named in
    `open:` (h2 ids, in this order; may be empty) stay visible; every other h2 section becomes a closed fold with its own heading, id and words, so nothing a
    search finds is lost. The first button row, the price line, the contents box, the closing card and the offers in the text go: one
    offer (the first <!--appcta) stands after the open sections, a page with a mock or with sample questions has its offer after the last question. The first mock is shown one
    question at a time (tool: under the h1; info: after the open sections), a second one becomes a fold."""
    where = path or "home"
    body = re.sub(r'<div class="toc">.*?</div>\n?', "", body, flags=re.S).replace("<!--cta-->", "")
    body = re.sub(r"<!--after-sample:[^>]*-->\n?", "", body)
    offers = re.findall(r"<!--appcta\n.*?-->", body, re.S)
    body = re.sub(r"<!--appcta\n.*?-->\n?", "", body, flags=re.S)
    src = re.findall(r"<!--sources(?:\n.*?)?-->", body, re.S)
    body = re.sub(r"<!--sources(?:\n.*?)?-->\n?", "", body, flags=re.S)
    foot = [t for t in ("<!--byline-->", "<!--tutors-->") if t in body]
    body = re.sub(r"<!--(?:byline|tutors)-->\n?", "", body)

    def nxt(m):   # "Next step: ... Get it on Google Play": the shop link goes, the paragraph too unless it leads to a page of the site
        t = re.sub(r'\s*<a href="~play:[^>]*>.*?</a>', "", m.group(0), flags=re.S)
        return m.group(0) if "~play:" not in m.group(0) else t if 'href="~/' in t else ""
    body = re.sub(r'<p class="next">.*?</p>\n?', nxt, body, flags=re.S)
    papers = []   # questions and answers to print, not a sheet: a fold that shows the section after it, so that printing still finds it (SW_SHORT_CSS)

    def paper(m):
        papers.append(f'<details class="fold next" id="{m.group(1)}"><summary><h2>{re.search(r"<h2[^>]*>(.*?)</h2>", m.group(0), re.S).group(1)}</h2></summary></details>\n'
                      + m.group(0).replace(f' id="{m.group(1)}"', "", 1))
        return ""
    body = re.sub(r'<section class="qa-print" id="([\w-]+)".*?</section>\n?', paper, body, flags=re.S)
    mocks = re.findall(r"<!--minimock:.*?-->", body, re.S)
    body = re.sub(r"<!--minimock:.*?-->\n?", "", body, flags=re.S)
    heads = [n for n in top_nodes(body) if n[0] == "h2"]
    head = body[:heads[0][2]] if heads else body
    if "<!--hero-->" not in head:   # the home page keeps its two buttons
        pdf = re.findall(r'<a class="btn[^"]*" href="[^"]*\.pdf(?:\?[^"]*)?">.*?</a>', head)   # a printable sheet keeps its PDF button
        head = re.sub(r'<p class="actions">.*?</p>\n?', f'<p class="actions">{" ".join(pdf)}</p>\n' if pdf else "", head, flags=re.S)
        head = re.sub(r'<p class="facts">.*?</p>\n?', "", head, flags=re.S)
    limits = re.findall(r'<p class="muted">.*?</p>', head, re.S)   # "our own explanation, check your own copy": stands with the notice
    head = re.sub(r'<p class="muted">.*?</p>\n?', "", head, flags=re.S)
    secs = {}
    for i, (_, attrs, a, b) in enumerate(heads):
        end = heads[i + 1][2] if i + 1 < len(heads) else len(body)
        if not attrs.get("id"):
            raise SystemExit(f"sparkwise/{where}: an h2 without an id: {body[a:b]}")
        secs[attrs["id"]] = (body[a:b], body[b:end].strip())
    tried = ""
    if not mocks and meta["layout"] == "tool" and "<!--sample:" in secs.get("sample", ("", ""))[1]:
        h, t = secs.pop("sample")
        tried = re.sub(r"(<!--sample:[^>]*?)-->", r"\1 steps=1-->", f"{h}\n{t}", count=1)
    opened = [x.strip() for x in meta["open"].split(",") if x.strip()]
    for x in opened:
        if x not in secs:
            raise SystemExit(f"sparkwise/{where}: `open:` names a section that is not there: {x} (there are: {', '.join(secs)})")
    shown = [f"{secs[x][0]}\n{faq_folds(secs[x][1])}" for x in opened]
    folds = [f'<details class="fold" id="{k}"><summary><h2>{strip_h2(h)}</h2></summary>\n{t}\n</details>' for k, (h, t) in secs.items() if k not in opened]
    for m in reversed(mocks[1:]):   # a second mock is a tool too: first in the row of folds
        title = re.search(r'title="([^"{]+)"', m)
        folds.insert(0, f'<details class="fold"><summary><h2>{E(title.group(1) if title else "More free practice questions")}</h2></summary>\n{short_mock(m)}\n</details>')
    out = [head.strip()]
    if mocks and meta["layout"] == "tool":
        out.append(short_mock(mocks[0]))
    elif meta["layout"] == "tool" and tried:   # no mock: the page's sample questions are the tool, one at a time
        out.append(tried)
    placed = "<!--notice" in body   # the fragment says where the notice stands
    note = limits + ([] if placed else ["<!--notice-->"])
    early = meta["layout"] == "tool" or not shown or 'class="answer"' in head
    if early:
        out += note
    for i, x in enumerate(shown):
        out.append(x)
        if i == 0 and not early:
            out += note
    if mocks and meta["layout"] == "info":
        out.append(short_mock(mocks[0]))
    if offers and not mocks and not tried:   # a mock and the sample questions end with the offer
        out.append(offers[0])
    if papers + folds + src:
        out.append('<div class="folds">\n' + "\n\n".join(papers + folds + src) + "\n</div>")
    return "\n\n".join(x for x in out + foot if x) + "\n"


def faq_folds(t):
    """An open section of questions and answers on a short page: the questions stay in sight, each answer is a fold (`/faq/`, 26/12/2026)."""
    t, n = re.subn(r'<h3 class="faq-q" id="([\w-]+)">(.*?)</h3>\s*(<div class="faq-a">.*?</div>)',
                   r'<details class="fold" id="\1"><summary><h3 class="faq-q">\2</h3></summary>\n\3\n</details>', t, flags=re.S)
    return re.sub(r'(?:<details class="fold" id=.*?</details>\s*)+', lambda m: f'<div class="folds fq">\n{m.group(0).rstrip()}\n</div>\n\n', t, flags=re.S) if n else t


FOLD_ID = re.compile(r'<details class="(fold[^"]*)" id="([\w-]+)">(<summary>.*?</summary>)', re.S)
FOLD_AT = re.compile(r'<details class="(fold[^"]*)">(<summary>.*?</summary>)<div class="at" id="([\w-]+)"></div>', re.S)


def fold_targets(body):
    """A link to a fold opens it (coordinator 26/12/2026). A page is written with the id on the fold; here it moves to an empty element at the
    start of the fold's content, because a browser opens a closed <details> by itself when the target of the link stands inside it (Chromium
    and Safari 26, scripts on or off, tested 26/12/2026); `.at` keeps the label in sight. Older Safari: tools/vantage-site.js, unfold()."""
    return FOLD_ID.sub(r'<details class="\1">\3<div class="at" id="\2"></div>', body)


def short_mock(tag):
    """A <!--minimock:…--> as a short page shows it: steps=1, with one sentence on the books if the fragment has none."""
    if "steps=" not in tag:
        exam = re.match(r"<!--minimock:([\w-]+)", tag).group(1)
        books = "" if "books=" in tag else (' books="Have your books open, as in the real test."' if facts("sparkwise")["exams"][exam]["mock"].get("openBook")
                                            else ' books="Closed book, as in the real test."')
        tag = tag[:-3] + " steps=1" + books + "-->"
    return tag


def strip_h2(h):
    return re.sub(r"^<h2[^>]*>|</h2>$", "", h.strip())


def sw_short(body, cfg):
    """A short page (meta `layout:`): no panel; the short notice where the fragment puts it, after the tool or the answer."""
    m = re.search(r"<!--notice(?::([^>]+?))?-->", body)
    if not m:
        raise SystemExit("a page with meta `layout:` needs <!--notice--> after its tool or answer")
    more = f" {m.group(1).strip()}" if m.group(1) else ""
    return body.replace(m.group(0), f'<p class="notice">{cfg["notice_short"]}{more}</p>', 1)


def sw_layout(body, notice):
    """Sparkwise page layout (conversion design 14/12/2026). The top of a page, from the start up to the first button row
    (`<p class="actions">`) and the price line after it (`<p class="facts">`), becomes one panel (`.intro`) if it comes before
    the first section; the independence notice follows the panel (or sits where the page puts `<!--notice-->`), so the first
    thing a visitor sees is the offer for this exam, and the notice is still on every page."""
    if "<!--notice-->" in body:
        return body.replace("<!--notice-->", notice), ""
    m = re.match(r'(\s*.*?<p class="actions">.*?</p>(?:\s*<p class="facts">.*?</p>)*)', body, re.S)
    if m and not re.search(r'<h2|<div class="toc"|<ol class="qs"', m.group(1)):
        return f'<div class="intro">\n{m.group(1).strip()}\n</div>\n{notice}' + body[m.end():], ""
    h = re.search(r'<h2|<div class="toc"|<section', body)
    if h and h.start() > 0 and not body[:h.start()].strip().startswith("<h2"):
        return body[:h.start()] + notice + body[h.start():], ""
    return body.rstrip() + "\n" + notice, ""


CSS = """:root{color-scheme:light dark;%(light)s;%(band)s}
@media (prefers-color-scheme:dark){:root{%(dark)s}}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%%}
body{margin:0;background:var(--bg);color:var(--fg);font:400 1.0625rem/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,system-ui,sans-serif;overflow-wrap:break-word}
.wrap{max-width:760px;margin:0 auto;padding:0 max(16px,env(safe-area-inset-right)) 0 max(16px,env(safe-area-inset-left))}
.home .wrap{max-width:960px}
a{color:var(--accent);text-underline-offset:2px}
a:focus-visible,summary:focus-visible{outline:3px solid var(--accent);outline-offset:2px;border-radius:4px}
.band a:focus-visible,.sticky a:focus-visible{outline-color:var(--band-hl)}
.skip{position:absolute;left:-9999px;top:0}
.skip:focus{left:16px;top:8px;background:var(--bg);color:var(--fg);padding:8px 12px;z-index:20}
header.site{background:linear-gradient(180deg,var(--band),var(--band2));color:var(--on-band);border-bottom:%(band_edge)s;margin-bottom:20px}
.band a{color:var(--on-band)}
.brand{display:inline-flex;align-items:center;gap:12px;text-decoration:none;margin:12px 0 10px}
.brand svg,.mark{width:44px;height:44px;border-radius:11px;flex:none}
.mark{background:var(--play);color:var(--on-play);display:flex;align-items:center;justify-content:center;font-weight:800;font-size:20px}
.brand strong{display:block;font-size:1.25rem;line-height:1.2}
.brand small{display:block;color:var(--band-muted);font-size:.9375rem}
nav.main ul{display:flex;gap:6px;list-style:none;margin:0;padding:0 0 12px;overflow-x:auto;scrollbar-width:thin}
nav.main li{flex:none}
nav.main a{display:inline-flex;align-items:center;min-height:44px;padding:0 14px;border-radius:12px;background:var(--band-chip);text-decoration:none;font-weight:600;font-size:.9375rem;white-space:nowrap}
nav.main a[aria-current=page]{box-shadow:inset 0 -3px 0 var(--band-hl)}
.pitch{display:flex;align-items:center;justify-content:space-between;gap:16px;border-top:1px solid var(--band-line);padding:10px 0 12px}
.pitch p{margin:0;font-size:.9375rem;line-height:1.45;max-width:none}
.pitch .btn{display:none;flex:none}
.btn{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:0 20px;border-radius:12px;background:var(--accent);color:var(--on-accent);font-weight:700;text-decoration:none;text-align:center;line-height:1.2}
.btn.ghost{background:transparent;color:var(--accent);border:1.5px solid var(--line)}
.band .btn.play,.sticky .btn{background:var(--play);color:var(--on-play)}
.band .btn.ghost{color:var(--on-band);border-color:var(--band-line);background:var(--band-chip)}
.hero{display:grid;gap:20px;align-items:center;padding:8px 0 28px}
.hero h1{font-size:2rem;margin:4px 0 12px}
.hero .lead{max-width:38em}
.hero .kicker{margin:0;font-weight:700;color:var(--band-hl);font-size:.9375rem;letter-spacing:.02em}
.hero .actions{display:flex;flex-wrap:wrap;gap:10px;margin:18px 0 10px}
.hero .facts{color:var(--band-muted);font-size:.9375rem;margin:6px 0}
.hero .shot{justify-self:center;width:min(240px,62vw);border:0;box-shadow:0 12px 40px rgba(0,0,0,.35)}
main{padding-bottom:40px}
h1{font-size:1.875rem;line-height:1.2;letter-spacing:-.01em;margin:8px 0 12px}
h2{font-size:1.3125rem;line-height:1.3;margin:36px 0 8px}
h3{font-size:1.125rem;line-height:1.35;margin:24px 0 6px}
p,li,dd{max-width:70ch}
li{margin:4px 0}
.lead{font-size:1.1875rem;line-height:1.55}
.muted{color:var(--muted)}
.small{font-size:.9375rem}
.crumb{font-size:.9375rem;margin:0 0 8px}
.notice{background:var(--warnbg);border-radius:12px;padding:12px 14px;font-size:.9375rem;margin:0 0 20px}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:16px 18px;margin:20px 0}
.card>:first-child{margin-top:0}
.card>:last-child{margin-bottom:0}
.cta{border:2px solid var(--accent)}
.cta-head{display:flex;align-items:center;gap:12px;margin-bottom:8px}
.cta-head img{width:48px;height:48px;border-radius:12px;flex:none}
.cta-head h2{margin:0}
.callout{border-left:4px solid var(--accent);background:var(--chip);border-radius:0 12px 12px 0;padding:12px 16px;margin:16px 0}
.callout>:first-child{margin-top:0}.callout>:last-child{margin-bottom:0}
.appcta{display:grid;grid-template-columns:44px 1fr;gap:14px;align-items:start;background:var(--chip);border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:14px;padding:14px 16px;margin:24px 0}
.appcta img{width:44px;height:44px;border-radius:11px}
.appcta p{margin:0 0 8px}
.appcta p:last-child{margin:0}
.appcta .sub{font-size:.875rem;color:var(--muted)}
.aq{border:2px solid var(--accent)}
.aq h2{margin-top:0}
.shots{display:flex;gap:12px;overflow-x:auto;margin:14px 0;padding:2px 2px 8px;list-style:none}
.shots li{flex:0 0 140px;margin:0}
.shot{display:block;width:100%%;height:auto;border-radius:14px;border:1px solid var(--line)}
.features{display:grid;gap:8px;max-width:760px}
.feature{display:grid;gap:16px;align-items:center;margin:16px 0}
.feature .shot{width:min(200px,56vw);justify-self:center}
.feature h3{margin-top:0}
.plans{display:grid;gap:14px;margin:16px 0}
.plan{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:16px 18px}
.plan.pro{border:2px solid var(--accent)}
.plan h3{margin:0 0 4px}
.plan .price{font-size:1.5rem;font-weight:800;margin:0 0 8px}
.plan ul{padding-left:20px;margin:0 0 12px}
.ios{font-size:.875rem}
ul.plain{padding-left:20px}
ul.links{list-style:none;margin:12px 0;padding:0;display:grid;gap:8px}
ul.links a{display:block;min-height:44px;padding:10px 14px;border:1.5px solid var(--line);border-radius:12px;text-decoration:none;font-weight:600;background:var(--bg)}
ul.links a:hover{border-color:var(--accent)}
ul.links a span{display:block;font-weight:400;font-size:.9375rem;color:var(--muted)}
.toc{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 16px 12px 34px;font-size:.9375rem}
.table-wrap{overflow-x:auto;margin:12px 0}
table{width:100%%;border-collapse:collapse;font-size:1rem}
th,td{text-align:left;vertical-align:top;padding:10px 8px;border-bottom:1px solid var(--line)}
th{font-weight:700}
dt{font-weight:700;margin-top:12px}
dd{margin:2px 0 0}
details{margin:8px 0}
summary{cursor:pointer;font-weight:600;min-height:44px;display:flex;align-items:center}
kbd{font:inherit;font-size:.9em;border:1px solid var(--line);border-radius:4px;padding:0 4px}
.faq-a>:first-child{margin-top:0}
ol.qs{list-style:none;margin:16px 0;padding:0;counter-reset:q}
li.q{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:16px 18px;margin:0 0 16px;max-width:none}
.q .hint{font-size:.875rem;font-weight:700;color:var(--accent);margin:0 0 4px}
.q .scenario{font-style:italic;margin:0 0 6px}
.q h3{font-size:1.125rem;margin:0 0 10px}
.q ol.opts{margin:0 0 6px;padding-left:28px}
.q ol.opts li{margin:6px 0}
.q details{border-top:1px solid var(--line);margin-top:10px;padding-top:4px}
.q .ans{background:var(--okbg);border-radius:10px;padding:8px 12px;margin:6px 0}
.q .ans strong{color:var(--ok)}
.q .src{font-size:.875rem;color:var(--muted)}
.q .worked{font-size:.9375rem}
.notes h3{margin-top:16px}
footer.site{border-top:1px solid var(--line);color:var(--muted);font-size:.9375rem;padding:16px 0 32px}
footer.site p{margin:8px 0;max-width:none}
footer.site a{color:inherit}
.sticky{position:sticky;bottom:0;z-index:10;background:var(--band);color:var(--on-band);border-top:1px solid var(--band-line);box-shadow:0 -4px 16px rgba(0,0,0,.18)}
.sticky .wrap{display:flex;align-items:center;gap:10px;padding-top:8px;padding-bottom:calc(8px + env(safe-area-inset-bottom))}
.sticky img{width:36px;height:36px;border-radius:9px;flex:none}
.sticky .s-txt{flex:1;min-width:0;line-height:1.25}
.sticky strong{display:block;font-size:.9375rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.sticky small{display:block;font-size:.8125rem;color:var(--band-muted)}
.sticky .btn{min-height:44px;padding:0 14px;font-size:.9375rem;flex:none}
@media (max-width:480px){h1{font-size:1.625rem}.hero h1{font-size:1.75rem}.lead{font-size:1.0625rem}.pitch p{font-size:.875rem}}
@media (max-width:359px){.sticky small{display:none}}
@media (min-width:640px){.plans{grid-template-columns:1fr 1fr}.feature{grid-template-columns:200px 1fr;gap:28px}.feature.flip{grid-template-columns:1fr 200px}.feature.flip .shot{order:2}.feature .shot{width:200px}}
@media (min-width:760px){.hero{grid-template-columns:1fr 260px;padding:16px 0 40px}.hero .shot{width:260px}.hero h1{font-size:2.375rem}.pitch .btn{display:inline-flex}.sticky{display:none}}
@media (prefers-color-scheme:dark){.hero .shot{box-shadow:0 12px 40px rgba(0,0,0,.6)}}
"""


def strip_tags(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def parse_fragment(path):
    s = sw_live.tags(open(path, encoding="utf-8").read())
    m = re.match(r"<!--meta\n(.*?)\n-->\n?", s, re.S)
    if not m:
        raise SystemExit(f"{path}: missing <!--meta ... --> header")
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    return meta, s[m.end():]


def url_path(rel_file):
    """'index.html' -> '', 'guide.html' -> 'guide/', 'practice/x.html' -> 'practice/x/'."""
    p = rel_file[:-5]
    return "" if p == "index" else p + "/"


def rel_prefix(path):
    depth = path.count("/")
    return "../" * depth if depth else "./"


def relink(body, path):
    pre = rel_prefix(path)

    def sub(m):
        target = m.group(2)
        out = pre + target if target else pre
        if out.startswith("./") and len(out) > 2 and not out.startswith("./#"):
            out = out[2:]
        return f'{m.group(1)}="{out}"'
    return re.sub(r'(href|src)="~/([^"]*)"', sub, body)


def relink_href(target, path):
    return re.search(r'href="([^"]*)"', relink(f'href="~/{target}"', path)).group(1)


def sources_card(app, pack=None, fold=False):
    if fold:   # the same card as a fold of a short page
        card = sources_card(app, pack)
        head = re.search(r"<h2[^>]*>(.*?)</h2>", card).group(1)
        return (f'<details class="fold" id="sources"><summary><h2>{head}</h2></summary>'
                + re.sub(r"^<section[^>]*>\s*<h2.*?</h2>|</section>$", "", card.strip(), flags=re.S) + "</details>")
    items = "\n".join(f'<li><a href="{E(u)}" rel="noopener">{E(t)}</a> <span class="muted">({E(p)})</span></li>'
                      for t, p, u in (PACKS[pack]["sources"] if pack else SOURCES[app]))
    if pack:  # exam pages: never the word "official" (owner copy rule for the 1.2.0 exam pages)
        return (f'<section class="card" aria-labelledby="sources-h">\n<h2 id="sources-h">Where the exam facts come from</h2>\n'
                f'<p class="muted">The format, time and pass mark above come from these public pages. Check them, or ask your centre, before you book.</p>\n<ul class="plain">\n{items}\n</ul>\n'
                f'<p class="muted small">Exam details can change. Sparkwise is not linked to any awarding or assessment body.</p>\n</section>')
    note = {"bluebell": "Bluebell&#8217;s guides are general information, not immigration advice.",
            "sparkwise": "Exam details can change. Check with the awarding body or your exam centre before you book, and always check real installations against your own copy of BS 7671.",
            "hivis": "Test details can change. Check with CITB before you book.",
            "tickover": "Check your vehicle&#8217;s own record on GOV.UK. Tickover only shows the dates you enter.",
            "fareback": "Each train company sets its own claim rules and makes the final decision.",
            "burnerwise": "Regulations, standards and guidance change. Always work to the current versions and the manufacturer&#8217;s instructions."}[app]
    # pages added after 28/11/2026 never use the word "official" (owner copy rule); older sites keep their heading
    head = {"fareback": "Where these facts come from", "burnerwise": "Where the questions come from"}.get(app, "Official sources")
    lead = {"burnerwise": "Burnerwise&#8217;s questions are written from these free public sources."}.get(app, "Check these public pages before you book, apply or claim.")
    return (f'<section class="card" aria-labelledby="sources-h">\n<h2 id="sources-h">{head}</h2>\n'
            f'<p class="muted">{lead}</p>\n<ul class="plain">\n{items}\n</ul>\n'
            f'<p class="muted small">{note}</p>\n</section>')


def faq_items(body):
    out = []
    for q, a in re.findall(r'<h3 class="faq-q"[^>]*>(.*?)</h3>(?:</summary>)?\s*(?:<div class="at"[^>]*></div>)?\s*<div class="faq-a">(.*?)</div>', body, re.S):
        out.append({"@type": "Question", "name": strip_tags(q),
                    "acceptedAnswer": {"@type": "Answer", "text": strip_tags(a)}})
    return out


def mark_html(app, cfg):
    svg = os.path.join(ROOT, "src", app, "mark.svg")
    if os.path.exists(svg):
        return open(svg).read().strip()
    return f'<span class="mark" aria-hidden="true">{cfg["name"][0]}</span>'


def favicon(app, cfg):
    svg = os.path.join(ROOT, "src", app, "mark.svg")
    if os.path.exists(svg):
        s = open(svg).read().strip()
        return s.replace(' aria-hidden="true" focusable="false"', "")
    col = re.search(r"--accent:(#[0-9A-Fa-f]{6})", cfg["light"]).group(1)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="{col}"/>'
            f'<text x="32" y="44" font-family="Arial,Helvetica,sans-serif" font-size="36" font-weight="700" fill="#fff" text-anchor="middle">{cfg["name"][0]}</text></svg>')


# Raster icons (Search Console pass 20/12/2026: Googlebot asked for /favicon.ico and got 404; search results on phones show a
# site icon). Optional files in src/<app>/: favicon.ico (16/32/48), icon-48.png, apple-touch-icon.png (180).
ICON_FILES = ("favicon.ico", "icon-48.png", "apple-touch-icon.png")


def icon_tags(app, pre):
    src = os.path.join(ROOT, "src", app)
    tags = ""
    if os.path.exists(os.path.join(src, "icon-48.png")):
        tags += f'<link rel="icon" href="{pre}icon-48.png" sizes="48x48" type="image/png">\n'
    if os.path.exists(os.path.join(src, "apple-touch-icon.png")):
        tags += f'<link rel="apple-touch-icon" href="{pre}apple-touch-icon.png">\n'
    return tags


def ddmmyyyy(iso):
    y, m, d = iso.split("-")
    return f"{d}/{m}/{y}"


# ---------- shipped bundle facts (every number on the sites comes from here) ----------

def unverified_ids(brand):
    ids = set()
    for f in glob.glob(os.path.join(app_repo(brand), "content", brand, "**", "*.json"), recursive=True):
        try:
            d = json.load(open(f))
        except Exception:
            continue
        if isinstance(d, dict) and isinstance(d.get("questions"), list):
            for q in d["questions"]:
                if isinstance(q, dict) and q.get("verify"):
                    ids.add(q.get("id"))
    return ids


_BUNDLES = {}


def load_bundle(brand):
    if brand not in _BUNDLES:
        d = json.load(open(os.path.join(app_repo(brand), "app", "assets", "content", f"{brand}.json")))
        bad = unverified_ids(brand)
        files = d["files"]
        if brand == "sparkwise" and not sw_live.WEB:   # the app repo may have the 2366 before anybody can open it: it counts nowhere
            files = {k: v for k, v in files.items() if not any(k == f"manifest.{e}.json" or k.startswith(e + "/") for e in sw_live.EXAMS)}
        for f in files.values():
            if isinstance(f, dict) and isinstance(f.get("questions"), list):
                f["questions"] = [q for q in f["questions"] if q.get("id") not in bad and q.get("correct") and q.get("options")]
            # Sparkwise content v16+: ORDER, NUMERIC and picture items live in `richQuestions` (the app appends them to the
            # topic). They count in every total the site shows (the app has them) but are never rendered here: samples,
            # mini mocks and practice pages read `questions` only (no scripts, no images of the new kinds).
            if isinstance(f, dict) and isinstance(f.get("richQuestions"), list):
                f["richQuestions"] = [q for q in f["richQuestions"] if isinstance(q, dict) and q.get("id") not in bad]
        _BUNDLES[brand] = files
    return _BUNDLES[brand]


_FACTS = {}


def facts(brand):
    """Counts per exam and topic: n (shipped questions), free (questions free in the app), worked."""
    if brand in _FACTS:
        return _FACTS[brand]
    files = load_bundle(brand)
    exams = {}
    for k, m in files.items():
        if not (k.startswith("manifest.") and k != "manifest.json"):
            continue
        free_ids, per = m.get("freeTopicIds", []), m.get("freeQuestionsPerTopic", 0)
        topics = {}
        for t in m["topics"]:
            qs = files[t["file"]]["questions"] + files[t["file"]].get("richQuestions", [])   # counted as the app shows them
            n = len(qs)
            free_q = qs if t["id"] in free_ids else qs[:per]   # free = free topics in full + first N of the rest
            topics[t["id"]] = dict(n=n, free=len(free_q), free_topic=t["id"] in free_ids,
                                   worked=sum(1 for q in qs if q.get("worked")), title=t["title"],
                                   group=t.get("group", ""), part=t.get("part") or t.get("area") or "",
                                   ids={q["id"] for q in qs}, free_set={q["id"] for q in free_q},
                                   worked_set={q["id"] for q in qs if q.get("worked")})
        ids = set().union(*(t["ids"] for t in topics.values()))
        free_set = set().union(*(t["free_set"] for t in topics.values()))
        worked_set = set().union(*(t["worked_set"] for t in topics.values()))
        exams[m["id"]] = dict(title=m["title"], short=m.get("shortTitle", m["title"]), mock=m["mock"], topics=topics,
                              free_ids=free_ids, per=per, n=len(ids), ids=ids, free_set=free_set, worked_set=worked_set,
                              free=len(free_set), worked=len(worked_set), description=m.get("description", ""),
                              order=m.get("order", 99))
    total = sum(len(f["questions"]) + len(f.get("richQuestions", [])) for f in files.values()
                if isinstance(f, dict) and isinstance(f.get("questions"), list))
    _FACTS[brand] = dict(exams=exams, total=total)
    return _FACTS[brand]


def fact(brand, kind, key):
    F = facts(brand)
    if "|" in key:  # {{count:cg2391|cg2391-50|cg2391-51}}: unique questions over exams that share topic files
        keys = [k.strip() for k in key.split("|")]
        for k in keys:
            if k not in F["exams"]:
                raise SystemExit(f"{brand}: unknown exam '{k}' in {{{{{kind}:{key}}}}}")
        if kind == "topics":
            return len({t for k in keys for t in F["exams"][k]["topics"]})
        field = {"count": "ids", "free": "free_set", "worked": "worked_set"}[kind]
        return len(set().union(*(F["exams"][k][field] for k in keys)))
    if "+" in key:  # {{count:bs7671+ecs-hse}}: the sum over several exams (Sparkwise Pro covers two)
        return sum(fact(brand, kind, k.strip()) for k in key.split("+"))
    if key == "exams":
        return len(F["exams"])
    if key == "all":
        if kind == "count":
            return F["total"]
        raise SystemExit(f"{{{{{kind}:all}}}} is not defined")
    exam, _, sub = key.partition("/")
    if exam not in F["exams"]:
        raise SystemExit(f"{brand}: unknown exam '{exam}' in {{{{{kind}:{key}}}}}")
    ex = F["exams"][exam]
    if kind == "topics":
        return len(ex["topics"])
    field = {"count": "n", "free": "free", "worked": "worked"}[kind]
    if not sub:
        return ex[field]
    if sub.startswith("group:"):
        g = sub[6:]
        ts = [t for t in ex["topics"].values() if t["group"].split(" ")[0] == g]
        if not ts:
            raise SystemExit(f"{brand}: no topics in group {g}")
        return sum(t[field] for t in ts)
    if sub not in ex["topics"]:
        raise SystemExit(f"{brand}: unknown topic '{sub}' in {{{{{kind}:{key}}}}}")
    return ex["topics"][sub][field]


def fill_counts(s, brand):
    s = re.sub(r"\{\{price:([\w-]+)\}\}", lambda m: price(m.group(1)), s)
    if not brand:
        return s
    return re.sub(r"\{\{(count|free|worked|topics):([^}]+)\}\}", lambda m: f"{fact(brand, m.group(1), m.group(2).strip()):,}", s)


def duration(minutes):
    if minutes % 60 == 0:
        h = minutes // 60
        return f"{h} hour" + ("s" if h > 1 else "")
    return f"{minutes} minutes"


def after_questions(app, cfg, shown, exam_id, sub=None, label=None):
    """The 'You've seen 10 of N' card after the questions on a practice page."""
    F = facts(cfg["bundle"])
    ex = F["exams"][exam_id]
    key = exam_id + (f"/{sub}" if sub else "")
    n, free = fact(cfg["bundle"], "count", key), fact(cfg["bundle"], "free", key)
    worked = fact(cfg["bundle"], "worked", key)
    name, mock = cfg["name"], ex["mock"]
    scope = label or ("this topic" if sub and not sub.startswith("group:") else ex["short"])
    worked_txt = f", and {worked} with a step-by-step worked solution" if worked else ""
    mock_txt = cfg.get("mocks_line") or f"timed {mock['questionCount']}-question mock {'exams' if app == 'sparkwise' else 'tests'} of {duration(mock['minutes'])}"
    if sub:
        whole = f" Across the whole {ex['short']} there are {ex['n']:,} questions in {len(ex['topics'])} topics, plus {mock_txt}."
    else:
        whole = f" It also has {mock_txt}."
    if free == n:
        free_txt = f"<strong>All {n:,} are free</strong> in the app."
    else:
        free_txt = f"<strong>{free:,} of them are free</strong> in the app, the rest come with {cfg.get('paid_name', 'Pro')}."
    return f"""<section class="card aq" aria-labelledby="aq-h">
<h2 id="aq-h">You&#8217;ve seen {shown} of {n:,} questions {'in ' + E(scope) if scope else ''}</h2>
<p>The {E(name)} app has all {n:,}, each with an explanation{worked_txt}.{whole}</p>
<p>{free_txt} {cfg['pro_line']}</p>
<p>{PLAY_BTN.format(pos='after-questions')}</p>
<p class="muted ios"><!--ios:after-questions--></p>
</section>"""


def sample_questions(brand, exams, n, ids=None):
    """A free sample for an exam page: one question from each topic file of the exams (shared files
    once), spread evenly, single-answer or 'Select TWO' items of middle difficulty first. `ids` picks them by hand."""
    files = load_bundle(brand)
    seen, per_topic, by_id = set(), [], {}
    for e in exams:
        for t in files[f"manifest.{e}.json"]["topics"]:
            if t["file"] in seen:
                continue
            seen.add(t["file"])
            qs = files[t["file"]]["questions"]
            for q in qs:
                by_id[q["id"]] = q
            good = [q for q in qs if q.get("difficulty") == 2 and q["type"] in ("single", "multi")
                    and len(q.get("explanation", "")) >= 60 and not q.get("scenario")] or qs
            per_topic.append(good[len(good) // 2])
    if ids:
        missing = [i for i in ids if i not in by_id]
        if missing:
            raise SystemExit(f"{brand}: sample ids not shipped: {missing}")
        return [by_id[i] for i in ids]
    return pick(per_topic, n)


def after_sample(cfg, shown, key):
    """'You've seen 8 of N' card after the sample on an exam page (the page's pack sets pro_line)."""
    exams = key.split("|")
    F = facts(cfg["bundle"])
    n, free, worked = (fact(cfg["bundle"], k, key) for k in ("count", "free", "worked"))
    p = PACKS.get(cfg.get("pack"), {})
    label = p.get("label") or F["exams"][exams[0]]["short"]
    topics = fact(cfg["bundle"], "topics", key)
    worked_txt = f", and {worked} calculations have a step-by-step worked solution" if worked else ""
    return f"""<section class="card aq" aria-labelledby="aq-h">
<h2 id="aq-h">You&#8217;ve seen {shown} of {n:,} questions for the {E(label)}</h2>
<p>The {E(cfg['name'])} app has all {n:,} across {topics} topics, each with an explanation and where to look{worked_txt}. It also has {p.get('mocks') or cfg.get('mocks_line', 'timed mock exams')}.</p>
<p><strong>{free:,} of them are free</strong> in the app. {cfg['pro_line']}</p>
<p>{PLAY_BTN.format(pos='after-questions')}</p>
<p class="muted ios"><!--ios:after-questions--></p>
</section>"""


# ---------- screenshots ----------

SHOT_W, SHOT_H = 480, 853


def ensure_screens(app, cfg, out):
    names = [n for n in cfg.get("screens", {}) if n not in cfg.get("retired_shots", ())]
    if not names:
        return
    src = os.path.join(ROOT, "src", app, "screens")
    dst = os.path.join(out, "assets", "screens")
    os.makedirs(dst, exist_ok=True)
    for n in names:
        f = os.path.join(src, f"{n}.webp")
        if not os.path.exists(f):
            from PIL import Image   # only needed when a new screenshot is added
            png = os.path.join(app_repo(app), "store", app, "screenshots", "android", f"{n}.png")
            os.makedirs(src, exist_ok=True)
            Image.open(png).convert("RGB").resize((SHOT_W, SHOT_H), Image.LANCZOS).save(f, "WEBP", quality=78, method=6)
        shutil.copy(f, os.path.join(dst, f"{n}.webp"))
    if app == "sparkwise":
        lint_sw_shots([os.path.join(src, f"{n}.webp") for n in names])


def shot_img(cfg, name, eager=False):
    if name in cfg.get("retired_shots", ()):
        return ""
    cap, alt, *size = cfg["screens"][name]
    cap = fill_counts(cap, cfg.get("bundle"))
    w, h = size[0] if size else (SHOT_W, SHOT_H)   # emulator shots (1.2.0) are 480x1067
    lazy = "" if eager else ' loading="lazy"'
    return (f'<img class="shot" src="~/assets/screens/{name}.webp" width="{w}" height="{h}"'
            f' alt="{E(cap)}: {E(alt)}"{lazy} decoding="async">')


def shots_strip(cfg, names):
    names = [n for n in names if n in cfg.get("screens", {}) and n not in cfg.get("retired_shots", ())]
    if not names:
        return ""
    items = "".join(f"<li>{shot_img(cfg, n)}</li>" for n in names)
    return f'<ul class="shots" aria-label="{E(cfg["name"])} app screens">{items}</ul>'


def appcta(cfg, block):
    kv = {}
    for line in block.strip().splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            kv[k.strip()] = v.strip()
    pos = kv.get("pos", "inline")
    btn_pos = pos + ("@" + kv["exam"] if kv.get("exam") else "")
    return (f'<aside class="appcta" aria-label="{E(cfg["name"])} app"><img src="~/favicon.svg" width="44" height="44" alt="">'
            f'<div><p><strong>{kv["title"]}</strong></p><p>{kv["text"]}</p>'
            f'<p>{PLAY_BTN.format(pos=btn_pos)}</p><p class="sub">{cfg.get("appcta_sub", "")} · <!--ios:{pos}--></p></div></aside>')


# <!--tutors-->: one quiet line for tutors on the pages they land on (link earning, owner 22/12/2026).
SW_TUTORS = ('<p class="muted small tutors">Teaching this, or running a training centre? See the <a href="~/for-training-centres/">free revision '
             'resources for training centres</a>: what your learners can use, sheets to print and a line to link from your own page.</p>')
SHEET_RE = re.compile(r'<section class="[^"]*\bsheet\b[^"]*".*?</section>', re.S)
SHEETS_SRC = os.path.join(ROOT, "src", "sparkwise", "sheets")


def sheet_key(doc):
    """What a printable sheet's PDF was made from: the sheet's own HTML and the sheet stylesheet."""
    m = SHEET_RE.search(doc)
    return hashlib.sha1((m.group(0) + SW_SHEET_CSS).encode()).hexdigest()[:16] if m else None


def sw_sheets(out):
    """Every page with a `.sheet` section offers the same sheet as a PDF: src/sparkwise/sheets/<page>.pdf, made by
    tools/sheets_pdf.py (headless Chromium), copied to assets/sheets/. sheets.json keeps what each PDF was made from; a sheet that
    changed without a new PDF stops the build, so the paper and the page never disagree. SHEETS_PDF=making skips the check
    (only tools/sheets_pdf.py sets it)."""
    made = json.load(open(os.path.join(SHEETS_SRC, "sheets.json"))) if os.path.exists(os.path.join(SHEETS_SRC, "sheets.json")) else {}
    dest = os.path.join(out, "assets", "sheets")
    shutil.rmtree(dest, ignore_errors=True)
    pages = {}
    for f in glob.glob(os.path.join(out, "*", "index.html")):
        key = sheet_key(open(f, encoding="utf-8").read())
        if key:
            pages[os.path.basename(os.path.dirname(f))] = key
    if os.environ.get("SHEETS_PDF") != "making":
        stale = [p for p, k in sorted(pages.items()) if made.get(p) != k or not os.path.exists(os.path.join(SHEETS_SRC, p + ".pdf"))]
        if stale:
            raise SystemExit(f"sparkwise: the PDF of {', '.join(stale)} is missing or older than the sheet: run python3 tools/sheets_pdf.py")
    for p in pages:
        if os.path.exists(os.path.join(SHEETS_SRC, p + ".pdf")):
            os.makedirs(dest, exist_ok=True)
            shutil.copy(os.path.join(SHEETS_SRC, p + ".pdf"), os.path.join(dest, p + ".pdf"))


def expand(app, cfg, path, body, meta):
    """All conversion placeholders -> HTML (before relinking)."""
    body = body.replace("<!--tutors-->", SW_TUTORS if app == "sparkwise" else "")
    is_home = path == ""
    shots = meta.get("shots")
    names = [s.strip() for s in shots.split(",")] if shots else cfg.get("shots", [])
    body = body.replace("<!--cta-->", cfg["cta"])
    body = body.replace("<!--shots-->", "" if is_home else shots_strip(cfg, names))
    body = re.sub(r"<!--appcta\n(.*?)-->", lambda m: appcta(cfg, m.group(1)), body, flags=re.S)
    body = re.sub(r"<!--shots:([^>]*?)-->", lambda m: shots_strip(cfg, [s.strip() for s in m.group(1).split(",")]), body)
    body = re.sub(r"<!--shot:([\w-]+)(:eager)?-->", lambda m: shot_img(cfg, m.group(1), bool(m.group(2))), body)

    def aq(m):
        exam, _, sub = m.group(1).partition("/")
        shown = int(m.group(2) or 10)
        return after_questions(app, cfg, shown, exam, sub or None, m.group(3))
    body = re.sub(r"<!--after-questions:([^\s>]+?)(?: shown=(\d+))?(?: label=([^>]*?))?-->", aq, body)
    shown = {}
    used = set()   # question ids already on this page (a mini mock never repeats them)

    def sample(m):
        ids = [i.strip() for i in m.group(3).split(",")] if m.group(3) else None
        qs = sample_questions(cfg["bundle"], m.group(1).split("|"), int(m.group(2) or 8), ids)
        shown[m.group(1)] = len(qs)
        used.update(q["id"] for q in qs)
        if app != "sparkwise":
            return render_questions(qs)
        if m.group(4):
            books = "Open book, as in the real exam." if facts("sparkwise")["exams"][m.group(1).split("|")[0]]["mock"].get("openBook") else "Closed book, as in the real test."
            return pick_one(qs, f"{len(qs)} questions, one at a time, no sign-up. {books}", pick_end(cfg, len(qs), m.group(1)), "Where to look")
        if len(qs) <= NUDGE_AT or nudged:   # Sparkwise page pattern: the slim nudge after question 4, once a page
            return render_questions(qs, pick=True)
        nudged.append(1)
        return (render_questions(qs[:NUDGE_AT], pick=True) + "\n" + sw_nudge(sw_sample_nudge(m.group(1)), "mid-questions")
                + "\n" + render_questions(qs[NUDGE_AT:], start=NUDGE_AT + 1, pick=True))
    nudged = [1] if 'class="nudge"' in body or meta.get("layout") else []   # a short page has one offer, not one in the questions too
    body = re.sub(r"<!--sample:([\w|-]+)(?: n=(\d+))?(?: ids=([\w,-]+))?( steps=1)?-->", sample, body)
    body = re.sub(r"<!--after-sample:([\w|-]+)-->", lambda m: after_sample(cfg, shown.get(m.group(1), 8), m.group(1)), body)
    body = re.sub(r"<!--qa:(.*?)-->", lambda m: qa_block(cfg["bundle"], m.group(1), used), body, flags=re.S)
    if app == "sparkwise":   # free pages (docs/sparkwise-free-pages-plan-2026-12-05.md)
        seq = [0]

        def mm(m):
            args = {k: (v[1:-1] if v.startswith('"') else v) for k, v in re.findall(r'(\w+)=("[^"]*"|[^\s"]+)', m.group(2))}
            seq[0] += 1
            return minimock(cfg, path, m.group(1), args, used, seq[0])
        body = re.sub(r"<!--minimock:([\w|/-]+)(.*?)-->", mm, body, flags=re.S)
        body = re.sub(r"<!--sources\n(.*?)-->", lambda m: open_sources(m.group(1), bool(meta.get("layout"))), body, flags=re.S)
        body = body.replace("<!--mm-saved-->", MM_SAVED_TRACKED if cfg.get("track") else MM_SAVED)
        body = body.replace("<!--byline-->", byline(meta))
        body = sw_gate(body)
        body = am2_expand(body)
        if "<!--am2fault" in body:   # /am2-fault-finding/ (26/12/2026): cases, readings and cable table come from one circuit model
            am2_fault.check(say=lambda *a: None)   # stops the build if a case and its text disagree
            body = body.replace("<!--am2fault-->", am2_fault.render()).replace("<!--am2fault:cables-->", am2_fault.table())
        body = body.replace("{{am2fault:cases}}", str(len(am2_fault.CASES)))   # on any page: the tools page names the number too
    if app == "fareback":
        body = fb_version_gate(body)
        body = body.replace("<!--operator-list-->", fb_operator_links())
        body = body.replace("<!--route-list-->", fb_route_list())
        body = body.replace("<!--appeal-list-->", fb_appeal_list())
        body = body.replace("<!--appeal-list-commuter-->", fb_appeal_list(commuter=True))
        body = body.replace("{{routes}}", str(len(fb_routes()["routes"])))
        body = body.replace("<!--rights-sections-->", fb_rights_sections())
        body = body.replace("<!--airline-list-->", fb_airline_list())
        body = body.replace("<!--flight-amounts-->", FB_AMOUNTS)
        body = body.replace("<!--london-operators-->", fb_london_ops())
        body = body.replace("{{airlines}}", str(len(fb_airlines()["airlines"])))
        # 08/12/2026 guides: lookup tables and per-company tables from operators.json
        body = body.replace("<!--pick-->", fb_pick_any())
        body = re.sub(r"<!--calc:(\w+)-->", lambda m: FB_CALC[m.group(1)](), body)
        body = body.replace("<!--threshold-table-->", fb_threshold_table())
        body = body.replace("<!--reply-table-->", fb_reply_table())
        body = body.replace("<!--season-table-->", fb_season_table())
        for sch in ("DR15", "DR30"):
            body = body.replace("{{names:" + sch + "}}", fb_threshold_names(sch))
            body = body.replace("{{count:" + sch + "}}", str(sum(o["scheme"] == sch for o in fb_ops()["operators"])))
        body = body.replace("{{orr:gb-within20}}", str(fb_orr_gb()[0]["within20"]))
        body = body.replace("{{orr:gb-approved}}", str(fb_orr_gb()[1]))
        body = body.replace("{{orr:gb-closed}}", fb_num(fb_orr_gb()[0]["closed"]))
        # a Play button right under the lead on every content page that has none of its own near the top
        if path and "inline-top" not in body and "after-calc" not in body and "<!--hero-->" not in body and path not in ("privacy/", "terms/", "404.html", "support/") and (not fb_wider(path) or meta.get("chrome") == "train"):
            body = re.sub(r'(<p class="lead">.*?</p>)', r'\1\n<p><a class="btn" href="~play:inline-top">Check my train in FareBack</a></p>', body, count=1, flags=re.S)
        body = body.replace("{{operators}}", str(len(fb_ops()["operators"])))
    if cfg.get("web_url"):   # Sparkwise: the browser route beside every Play route (owner decision 14/12/2026)
        body = sw_two_routes(body)
    body = re.sub(r"<!--ios(?::([\w-]+))?-->", lambda m: (cfg["ios_line"](cfg.get("app_exam")) if callable(cfg.get("ios_line")) else cfg.get("ios_line", IOS_LINE)).replace("{pos}", m.group(1) or "top"), body)
    if cfg.get("web_url"):   # Sparkwise in the browser; rel as on Play links (play_rel): tracked URLs are not for crawlers
        # `~web:<position>@<exam id>` names the exam for that one link (the /exams/ chooser and pages about two exams)
        body = re.sub(r'href="~web:([\w-]+)(?:@([\w-]+))?"', lambda m: f'href="{E(web_link(dict(cfg, app_exam=m.group(2)) if m.group(2) else cfg, path, m.group(1)))}" rel="nofollow noopener"', body)
    body = fill_counts(body, cfg.get("bundle"))
    # old hard-coded store links get a referrer too
    plain = re.escape(play(cfg["pkg"]))
    body = re.sub(rf'href="{plain}"', 'href="~play:inline"', body)
    if not cfg.get("on_play", True):   # not on Google Play yet: never link to a listing that does not exist
        body = re.sub(r'<a class="btn[^"]*" href="~play:[\w-]+"[^>]*>.*?</a>', cfg.get("soon", SOON), body, flags=re.S)
        body = re.sub(r'<a [^>]*href="~play:[\w-]+"[^>]*>(.*?)</a>', r"\1", body, flags=re.S)
    body = re.sub(r'href="~play:([\w-]+)"', lambda m: f'href="{E(play_link(cfg, path, m.group(1)))}"', body)
    if cfg.get("web_url"):   # Sparkwise in the App Store: `~ios:<position>` like `~play:`, and what the iPhone version has (SW_IOS)
        body = re.sub(r'href="~ios:([\w-]+)"', lambda m: f'href="{E(ios_link(cfg, path, m.group(1)))}" rel="nofollow noopener"', body)
        for k, v in (("version", SW_IOS["version"]), ("released", SW_IOS["released"])):
            body = body.replace("{{ios:%s}}" % k, v)
        body = sw_2366_where(body)
    return body


TOO_LONG = []   # short pages with too much on them: all of them are named, then the build stops


def page(app, cfg, path, meta, body, crumbs=None):
    """Wrap a body in the layout. `path` is the URL path below the host ('' or 'x/y/')."""
    host = cfg["host"]
    url = f"https://{host}/{path}"
    pre = rel_prefix(path)
    nav_key = meta.get("nav", "home" if path == "" else "")
    legal = path in ("privacy/", "terms/")
    promote = cfg.get("promote")
    live = cfg.get("on_play", True)   # False: the app is not on Google Play yet (Burnerwise before launch)
    if app == "fareback" and FAREBACK_YEARLY_PRICE_LIVE:   # yearly-only price in the meta lines (sticky bar, description)
        meta = dict(meta, **{k[:-len("-yearly")]: v for k, v in meta.items() if k.endswith("-yearly")})
    if app == "fareback" and fb_wider(path):   # flights (and later TfL, parking): their own pitch, notice and closing card
        cfg = dict(cfg, **fb_wider_chrome(path, meta))
    if meta.get("offer") == "open":   # Sparkwise free page: no app price anywhere (open_cfg, lint_open)
        cfg = open_cfg(cfg, meta)
        LASTMOD[url] = meta.get("updated", TODAY)
    elif meta.get("pack"):
        cfg = pack_cfg(cfg, meta["pack"])
        crumbs = crumbs or [("All exams", f"https://{host}/exams/")]
    if app == "sparkwise":   # exam= on every browser link of a page about one exam (owner 20/12/2026)
        cfg = dict(cfg, app_exam=sw_page_exam(path, meta))
        if meta.get("chrome") == "am2":   # Sparkwise AM2, another company's app (am2_chrome)
            cfg = dict(cfg, **am2_chrome(cfg))
        meta = dict(meta, description=am2_expand(meta.get("description", "")).replace("{{am2fault:cases}}", str(len(am2_fault.CASES))))
    if app == "sparkwise" and "<!--route:form-->" in body:   # /which-electrician-route/ (26/12/2026): questions, answers and sources from one file
        route_checker.check(say=lambda *a: None)   # stops the build on a dead end or a contradiction
        for k, v in (("<!--route:form-->", route_checker.render_form()), ("<!--route:tables-->", route_checker.render_tables()),
                     ("<!--route:cards-->", route_checker.render_cards()), ("{{route:sources}}", route_checker.sources_block()),
                     ("{{route:read}}", route_checker.READ)):
            body = body.replace(k, v)
    if app == "sparkwise":
        body = body.replace("<!--readiness-->", readiness.tag())
    if meta.get("layout") and "open" in meta:
        body = sw_short_src(body, meta, path)
    if meta.get("before"):   # what somebody must know before they book or pay never stands in a fold only (coordinator 26/12/2026)
        if not meta.get("layout") or "<!--notice" not in body:
            raise SystemExit(f"sparkwise/{path}: `before:` needs a page with `layout:` and a notice")
        body = body.replace("<!--notice", f'<p class="before">{meta["before"]}</p>\n<!--notice', 1)
    body = expand(app, cfg, path, body, meta)
    body = body.replace("<!--sources-->", sources_card(app, cfg.get("pack"), bool(meta.get("layout"))))
    hero = ""
    m = re.search(r"<!--hero-->(.*?)<!--/hero-->", body, re.S)
    if m:
        hero, body = m.group(1).strip(), body[:m.start()] + body[m.end():]
    body = relink(body, path)
    hero = relink(hero, path)
    body = re.sub(r'\s+style="[^"]*"', "", body)   # CSP: style-src 'self' (no inline styles)
    title = fill_counts(meta["title"], cfg.get("bundle"))
    if app == "sparkwise" and title.endswith(" | Sparkwise") and len(title) > 60:
        # Search Console pass 20/12/2026: Google cuts titles at about 60 characters, so the brand suffix goes only where it fits
        # (Google shows the site name above the result anyway).
        title = title[:-len(" | Sparkwise")]
    desc = fill_counts(meta.get("description", ""), cfg.get("bundle"))
    if app == "fareback":   # the same counts the body gets (the /routes/ description showed a raw {{routes}})
        for k, v in (("{{routes}}", len(fb_routes()["routes"])), ("{{operators}}", len(fb_ops()["operators"]))):
            title, desc = title.replace(k, str(v)), desc.replace(k, str(v))
        LASTMOD[url] = meta.get("updated", cfg.get("today", TODAY))
    og_img = ""
    if cfg.get("og_image"):   # share card: the Play feature graphic (1024x500)
        img = f"https://{host}/{cfg['og_image']}"
        alt = E(cfg["og_alt"]) if cfg.get("og_alt") else f"{E(cfg['name'])}: {E(cfg['tagline'])}"
        og_img = (f'<meta property="og:image" content="{img}">\n'
                  f'<meta property="og:image:width" content="1024">\n<meta property="og:image:height" content="500">\n'
                  f'<meta property="og:image:alt" content="{alt}">\n'
                  f'<meta name="twitter:image" content="{img}">\n<meta name="twitter:image:alt" content="{alt}">\n')
    robots = ""
    if meta.get("robots"):   # meta `robots: noindex` keeps a page out of search and out of the sitemap
        robots = f'<meta name="robots" content="{E(meta["robots"])}">\n'
        if "noindex" in meta["robots"]:
            NOINDEX.add(url)
    updated = meta.get("updated", TODAY)
    lds = []
    if path == "":
        # Brand signals (SEO audit 04/12/2026): the app, the site and the maker tied together, and sameAs to the Play
        # listing while it is public. No ratings or reviews.
        on_store = live and app != "tickover"
        same = ([play(cfg["pkg"])] + ([SW_IOS_URL] if app == "sparkwise" else [])) if on_store else []
        stores = same if len(same) > 1 else play(cfg["pkg"])   # Sparkwise: Google Play and the App Store
        org = {"@type": "Organization", "@id": url + "#org", "name": "Kodfu Bilisim", "email": EMAIL}
        lds.append({"@context": "https://schema.org", "@type": "SoftwareApplication", "@id": url + "#app", "name": cfg["name"],
                    **({"alternateName": cfg["alt_names"]} if cfg.get("alt_names") else {}),
                    "description": desc, "operatingSystem": "Android, iOS, Web browser" if cfg.get("web_url") else "Android",
                    "applicationCategory": cfg["category"],
                    "url": url, **({"downloadUrl": stores, "installUrl": stores, "sameAs": same} if on_store else {}),
                    "inLanguage": "en-GB", **({"image": f"https://{host}/{cfg['og_image']}"} if cfg.get("og_image") else {}),
                    **({"offers": {"@type": "Offer", "price": "0", "priceCurrency": "GBP"}} if app != "tickover" else {}),
                    "publisher": org, "author": {"@id": url + "#org"},
                    **({"featureList": cfg["feature_list"]} if cfg.get("feature_list") else {})})
        if cfg.get("web_url"):   # Sparkwise in the browser (14/12/2026): the same app as a web application, free to try
            lds.append({"@context": "https://schema.org", "@type": "WebApplication", "@id": url + "#web-app",
                        "name": f"{cfg['name']} in your browser", "url": cfg["web_url"], "browserRequirements": "A recent web browser",
                        "operatingSystem": "Any (web browser)", "applicationCategory": cfg["category"], "inLanguage": "en-GB",
                        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "GBP"},
                        "publisher": {"@id": url + "#org"}})
        lds.append({"@context": "https://schema.org", "@type": "WebSite", "@id": url + "#site", "name": cfg["name"],
                    **({"alternateName": cfg["alt_names"]} if cfg.get("alt_names") else {}),
                    "url": url, "inLanguage": "en-GB", "publisher": {"@id": url + "#org"}, "about": {"@id": url + "#app"}})
        lds.append({"@context": "https://schema.org", **org, "url": url, "logo": url + "favicon.svg",
                    "brand": {"@type": "Brand", "name": cfg["name"]}, **({"sameAs": same} if same else {})})
    if sw_plain(app, meta):   # opened inside the iPhone app: home, support, the two legal texts and the address, nothing to buy
        promote = False
        cfg = dict(cfg, nav=[("home", "Home", ""), ("support", "Support", "support/"), ("privacy", "Privacy policy", "privacy/"), ("terms", "Terms of use", "terms/")],
                   foot_links=(f'<a href="{pre}support/">Support</a> · <a href="{pre}privacy/">Privacy policy</a> · <a href="{pre}terms/">Terms of use</a> · '
                               f'<a href="mailto:{EMAIL}">{EMAIL}</a>'))
        nav_key = path.strip("/")
    if meta.get("schema") == "AboutPage":   # SEO pass 2 (20/12/2026): the brand's About page names the app and its maker
        home_url = f"https://{host}/"
        lds.append({"@context": "https://schema.org", "@type": "AboutPage", "@id": url + "#about", "url": url, "name": meta["title"],
                    "inLanguage": "en-GB", "about": {"@id": home_url + "#app"}, "publisher": {"@id": home_url + "#org"},
                    "isPartOf": {"@id": home_url + "#site"}})
    if meta.get("chrome") == "am2":
        lds.append(am2_ld(url, desc))
    if app == "sparkwise":
        body = fold_targets(body)
    faqs = faq_items(body)
    if faqs:
        lds.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": faqs})
    if path and not legal:
        trail = [(cfg["name"], f"https://{host}/")] + (crumbs or []) + [(strip_tags(re.search(r"<h1[^>]*>(.*?)</h1>", body, re.S).group(1)) if "<h1" in body else title, url)]
        lds.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(trail)]})
    ld = "\n".join('<script type="application/ld+json">%s</script>' % json.dumps(x, ensure_ascii=False).replace("</", "<\\/") for x in lds)
    cur = ' aria-current="page"'
    nav = "".join(
        f'<li><a href="{relink_href(href, path)}"{cur if key == nav_key else ""}>{E(fill_counts(label, cfg.get("bundle")))}</a></li>'
        for key, label, href in cfg["nav"])
    notice = f'<p class="notice">{cfg["notice"]}</p>\n'
    if app == "fareback" and "<!--notice-->" in body:   # company pages with the fare picker: the tool first, then the notice
        body, notice = body.replace("<!--notice-->", notice, 1), ""
    if app == "sparkwise":   # conversion design (owner 14/12/2026): see sw_layout()
        if meta.get("layout"):   # short pages (owner 26/12/2026)
            body, notice = sw_short(body, cfg), ""
        else:
            body, notice = sw_layout(body, notice)
    footer_date = "" if "Last updated" in body else f" · Last updated {ddmmyyyy(updated)}"
    home = pre
    top = ""
    if hero:
        top = f'<div class="hero">{hero}</div>'
    elif promote and meta.get("quiet") != "yes":
        pitch = fill_counts(meta.get("pitch") or cfg["pitch"], cfg.get("bundle"))
        if live and cfg.get("web_url"):   # Sparkwise: both routes, the browser first (owner decision 14/12/2026)
            top = (f'<div class="pitch"><p>{pitch}</p><span class="get">'
                   f'<a class="btn web" href="{E(web_link(cfg, path, "hero"))}" rel="nofollow noopener">{WEB_BTN}</a> '
                   f'<a class="btn play" href="{E(play_link(cfg, path, "hero"))}">Get it on Google Play</a></span></div>')
        elif live:
            top = (f'<div class="pitch"><p>{pitch}</p>'
                   f'<a class="btn play" href="{E(play_link(cfg, path, "hero"))}">Get it on Google Play</a></div>')
        else:   # before launch the header offers the free questions on the site instead of a dead store link
            top = (f'<div class="pitch"><p>{pitch} <strong>Android app coming soon to Google Play.</strong></p>'
                   f'<a class="btn play" href="{relink_href("practice/", path)}">Try free questions</a></div>')
    page_css = ""   # one page's own stylesheet, next to site.css (which stays as it is for all the others)
    if app == "sparkwise" and path in calculators.JS:
        page_css = f'<link rel="stylesheet" href="{pre}assets/calculators.css?v={hashlib.sha1(calculators.css().encode()).hexdigest()[:8]}">\n'
    if app == "sparkwise" and path == am2_fault.PATH:
        page_css = f'<link rel="stylesheet" href="{pre}assets/am2-fault.css?v={hashlib.sha1(am2_fault.css().encode()).hexdigest()[:8]}">\n'
    if app == "sparkwise" and path == route_checker.PATH:
        page_css = f'<link rel="stylesheet" href="{pre}assets/route-checker.css?v={hashlib.sha1(route_checker.css().encode()).hexdigest()[:8]}">\n'
    if app == "sparkwise" and path == readiness.PATH:
        page_css = f'<link rel="stylesheet" href="{pre}assets/readiness.css?v={hashlib.sha1(readiness.css(load_bundle("sparkwise")).encode()).hexdigest()[:8]}">\n'
    if app == "fareback" and 'class="card pick"' in body:
        page_css = f'<link rel="stylesheet" href="{pre}assets/pick.css?v={hashlib.sha1(fb_pick_css().encode()).hexdigest()[:8]}">\n'
        if "pk-none" in body:   # /delay-repay-calculator/: its extra rules stand in their own file, so the company pages stay as they are
            page_css += f'<link rel="stylesheet" href="{pre}assets/pick-any.css?v={hashlib.sha1(fb_pick_any_css().encode()).hexdigest()[:8]}">\n'
    page_css += tool_js_tag(app, path, pre)
    sticky = ""
    if promote and live and cfg.get("promote") and meta.get("quiet") != "yes":   # (Sparkwise AM2's page has its own bar, am2_chrome)
        sticky = (f'<div class="sticky" role="complementary" aria-label="Get {E(cfg["name"])}"><div class="wrap">'
                  f'<img src="{pre}favicon.svg" width="36" height="36" alt="">'
                  f'<span class="s-txt"><strong>{E(cfg["name"])}</strong><small>{meta.get("sticky") or cfg["sticky_sub"]}</small></span>'
                  + (f'<a class="btn web" href="{E(web_link(cfg, path, "sticky"))}" rel="nofollow noopener">Start in browser</a>'
                     if cfg.get("web_url") else "")
                  + f'<a class="btn play" href="{E(play_link(cfg, path, "sticky"))}">'
                  + ('Google Play' if cfg.get("web_url") else 'Get it on Google Play') + '</a></div></div>\n')
    if cfg.get("own_sticky"):
        sticky = cfg["own_sticky"].replace("{pre}", pre)
    foot_links = cfg.get("foot_links") or (f'{relink(cfg.get("footer_links", ""), path)}<a href="{pre}privacy/">Privacy policy</a> · <a href="{pre}terms/">Terms of use</a> · '
                                           f'{cfg.get("footer_legal", "")}<a href="mailto:{EMAIL}">{EMAIL}</a>')
    foot_close = cfg.get("foot_close") or f"{track_footer(cfg, pre)} © 2026 Kodfu Bilisim"
    kinds = (["home"] if hero else []) + (["short", E(meta["layout"])] if meta.get("layout") else [])
    body_class = f' class="{" ".join(kinds)}"' if kinds else ""
    doc = play_rel(f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="color-scheme" content="light dark">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
{robots}<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{E(cfg['name'])}">
<meta property="og:locale" content="en_GB">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
{og_img}<meta name="twitter:card" content="{'summary_large_image' if og_img else 'summary'}">
<meta name="twitter:title" content="{E(title)}">
<meta name="twitter:description" content="{E(desc)}">
{sw_app_banner(app, path, meta, body)}<link rel="icon" href="{pre}favicon.svg" type="image/svg+xml">
{icon_tags(app, pre)}<link rel="stylesheet" href="{pre}assets/site.css?v={CSS_VERSION}">
{page_css}{track_tag(cfg, pre)}{ld}
</head>
<body{body_class}>
<!--email_off-->
<a class="skip" href="#main">Skip to content</a>
<header class="site band"><div class="wrap">
<a class="brand" href="{home}">{mark_html(app, cfg)}<span><strong>{E(cfg['name'])}</strong><small>{E(cfg['tagline'])}</small></span></a>
<nav class="main" aria-label="{E(cfg['name'])} pages"><ul>{nav}</ul></nav>
{top}
</div></header>
<main id="main" class="wrap">
{notice}{body.strip()}
</main>
<footer class="site"><div class="wrap">
<p{' id="independent"' if meta.get("layout") else ''}>{cfg['disclaimer']}</p>
<p><a href="{home}">{'Home' if cfg['nav'][0][1] == 'Home' else 'Support'}</a> · {foot_links}</p>
<p>{foot_close}{footer_date}</p>
</div></footer>
{sticky}<!--/email_off-->
</body>
</html>
""")
    if app == "sparkwise" and meta.get("chrome") != "am2":
        doc = sw_app_store(doc, cfg, path)
    if cfg.get("offer") == "open":
        lint_open(path, doc)
    if app == "sparkwise":
        lint_sw_price(path, doc)
    if sw_plain(app, meta):
        lint_plain(path, doc)
    if app == "sparkwise" and (cfg.get("app_exam") in sw_live.EXAMS or "2366-exam-350-351/" in doc):
        lint_2366(path, doc, cfg.get("app_exam") in sw_live.EXAMS)
    if meta.get("layout"):
        over = page_words.problems(meta["layout"], doc)
        if over:
            TOO_LONG.append(f"{app}/{path}:\n  " + "\n  ".join(over))
    return doc


def play_rel(doc):
    """Every Play link carries the install referrer (recorded rule); rel="nofollow" stops search engines from following
    it and indexing the tracked listing URL next to the clean one (SEO audit 04/12/2026)."""
    def fix(m):
        tag = m.group(0)
        if "play.google.com/" not in tag:
            return tag
        tag = re.sub(r'\s+rel="[^"]*"', "", tag)
        return tag[:-1] + ' rel="nofollow noopener">'
    return re.sub(r"<a\s[^>]*>", fix, doc)


# ---------- questions ----------

def hint(q):
    n = len(q.get("correct", []))
    if q["type"] == "multi":
        return {2: "Select TWO answers", 3: "Select THREE answers"}.get(n, "Select all that apply")
    if q["type"] == "truefalse":
        return "True or false?"
    return "Choose one answer"


def render_questions(qs, source_label="Source", start=1, pick=False):
    if pick:
        return render_pick_questions(qs, source_label, start)
    out = ['<ol class="qs">']
    for i, q in enumerate(qs, start):
        letters = "ABCDEFGH"
        opts = "".join(f"<li>{E(o)}</li>" for o in q["options"])
        correct = sorted(q["correct"])
        ans = ", ".join(f"{letters[c]}: {E(q['options'][c])}" for c in correct)
        scen = f'<p class="scenario">{E(q["scenario"])}</p>' if q.get("scenario") else ""
        worked = ""
        w = q.get("worked")
        if w:
            steps = "".join(f"<li><strong>{E(s.get('title', ''))}:</strong> {E(s.get('body', ''))}</li>" for s in w.get("steps", []))
            worked = (f'<div class="worked"><p><strong>Worked solution.</strong> Formula: {E(w.get("formula", ""))}</p>'
                      f'<ol>{steps}</ol>' + (f'<p>Common mistake: {E(w["mistake"])}</p>' if w.get("mistake") else "") + "</div>")
        src = f'<p class="src">{source_label}: {E(q["source"])}</p>' if q.get("source") else ""
        out.append(
            f'<li class="q" id="q{i}"><p class="hint">Question {i} · {hint(q)}</p>{scen}<h3>{E(q["stem"])}</h3>'
            f'<ol class="opts" type="A">{opts}</ol>'
            f'<details><summary>Show the answer</summary><p class="ans"><strong>Answer</strong> {ans}</p>'
            f'<p>{E(q.get("explanation", ""))}</p>{worked}{src}</details></li>')
    out.append("</ol>")
    return "\n".join(out)


def render_pick_questions(qs, source_label="Source", start=1, one=False):
    """Sparkwise sample questions that react (owner 20/12/2026, "Smooth web"): the options are real radio buttons (check
    boxes for "Select TWO"), so a visitor can choose one with a tap or the keyboard and see at once whether it is right,
    with the answer, the explanation and where to look. "Show the answer" (a check box) opens the same part without
    choosing. No script: CSS :has() shows it (SW_PICK_CSS); a browser without :has() shows the answer open, as before.
    `one`: one question on the screen at a time (pick_one()). Right and wrong are said in words, never by colour alone. The counter sends `question_reveal` once per question when
    its answer is shown either way (tools/vantage-site.js)."""
    letters = "ABCDEFGH"
    out = ['<ol class="qs">']
    for i, q in enumerate(qs, start):
        correct = sorted(q["correct"])
        n = len(correct)
        multi = q["type"] == "multi" and n > 1
        name = f"q{i}-{re.sub(r'[^A-Za-z0-9-]', '', q['id'])}"
        typ = "checkbox" if multi else "radio"
        key = ' class="k"'
        opts = "".join(
            f'<input type="{typ}" name="{name}" id="{name}-{j}"{key if j in correct else ""}>'
            f'<label for="{name}-{j}"><b>{letters[j]}</b><span>{E(o)}</span></label>' for j, o in enumerate(q["options"]))
        ans = ", ".join(f"{letters[c]}: {E(q['options'][c])}" for c in correct)
        scen = f'<p class="scenario">{E(q["scenario"])}</p>' if q.get("scenario") else ""
        worked = ""
        w = q.get("worked")
        if w:
            steps = "".join(f"<li><strong>{E(s.get('title', ''))}:</strong> {E(s.get('body', ''))}</li>" for s in w.get("steps", []))
            worked = (f'<div class="worked"><p><strong>Worked solution.</strong> Formula: {E(w.get("formula", ""))}</p>'
                      f'<ol>{steps}</ol>' + (f'<p>Common mistake: {E(w["mistake"])}</p>' if w.get("mistake") else "") + "</div>")
        src = f'<p class="src">{source_label}: {E(q["source"])}</p>' if q.get("source") else ""
        out.append(
            f'<li class="q pick n{n if multi else 1}" id="q{i}"><fieldset><legend class="hint">Question {i} · {hint(q)}</legend>'
            f'{scen}<h3>{E(q["stem"])}</h3><div class="mo">{opts}</div>'
            f'<p class="show"><input type="checkbox" id="{name}-show"><label for="{name}-show">'
            f'<span class="s-on">Show the answer</span><span class="s-off">Hide the answer</span></label></p>'
            f'<div class="reveal" aria-live="polite"><p class="m-ok">Correct.</p><p class="m-no">Not this one.</p>'
            f'<p class="ans"><strong>Answer</strong> {ans}</p><p>{E(q.get("explanation", ""))}</p>{worked}{src}</div>'
            f'</fieldset>' + (f'<p class="q-nx"><a class="btn" href="#q{i + 1}"><span class="a">Skip</span><span class="b">Next question</span></a></p>'
                              if one and i < start + len(qs) - 1 else '<p class="q-nx"><a class="btn" href="#q-end">Finish</a></p>' if one else "") + '</li>')
    out.append("</ol>")
    return "\n".join(out)


def pick_end(cfg, shown, key, sub=None):
    """The one offer of a short page after its last sample question: how many more there are, what is free, what a year costs."""
    F, p = facts(cfg["bundle"]), PACKS.get(cfg.get("pack"))
    whole, k = fact(cfg["bundle"], "count", key), f"{key}/{sub}" if sub else key
    n, free, worked = (fact(cfg["bundle"], x, k) for x in ("count", "free", "worked"))
    ex = F["exams"][key.split("|")[0]]
    worked_txt = f", {worked} with a worked solution" if worked else ""
    price = (f"All {whole:,} questions for the {E(p['label'])}: {p['price']}" if p else f"18th Edition + ECS HS&amp;E, all {fact(cfg['bundle'], 'count', 'bs7671+ecs-hse'):,} questions: {PRO_PRICE}")
    label = E((p or {}).get("label") or ex["short"])
    if not p and set(key.split("|")) == {"bs7671", "cg2391"}:  # questions of two exams: both are named, and so are both unlocks
        label = "18th Edition and the 2391-52"
        price = f"18th Edition + ECS HS&amp;E: {PRO_PRICE}, 2391: {E(PACKS['cg2391']['price'])}, each"
    elif not p and "|" in key:
        raise SystemExit(f"pick_end: {key} mixes exams, name them and their prices")
    return f"""<section class="card aq" aria-labelledby="aq-h">
<h2 id="aq-h">You&#8217;ve seen {shown} of {n:,} questions {'in this topic' if sub else 'for the ' + label}</h2>
<p>The app has all {n:,}, each explained{worked_txt}, and timed mocks of {ex['mock']['questionCount']} questions in {duration(ex['mock']['minutes'])}.</p>
<p><strong>Free: {free:,} of them.</strong> {price} for 1 year. One payment, it does not renew.</p>
<p>{PLAY_BTN.format(pos='after-questions')}</p>
</section>"""


def pick_one(qs, line, end, source_label="Source"):
    """Sample questions as the tool of a short page (26/12/2026): one line, one question at a time without a script (a link to the next one and
    CSS :target, as in a mock), then `end`, the one offer, which shows after the last question. Without :has() all of it is one list."""
    end = end.replace('<section class="card aq"', '<section class="card aq qs-end" id="q-end"').replace(
        "</section>", '<p><a href="#q1">Back to question 1</a></p>\n</section>')
    return f'<div class="qs-one">\n<p class="q-line">{line}</p>\n{render_pick_questions(qs, source_label, one=True)}\n{end}\n</div>'


def _pick_done(n):
    """CSS selector part: n options chosen in one question (a radio question is answered by 1, "Select TWO" by 2)."""
    return " ~ ".join(["input:checked"] * n)


SW_PICK_CSS = (
    "li.q.pick fieldset{border:0;margin:0;padding:0;min-width:0}\n"
    "li.q.pick legend{padding:0;float:none}\n"
    ".q.pick .show{margin:4px 0 0}\n"
    ".q.pick .show input{position:absolute;opacity:0;width:1px;height:1px;margin:0}\n"
    ".q.pick .show label{display:inline-flex;align-items:center;min-height:44px;font-weight:600;color:var(--accent);"
    "text-decoration:underline;text-underline-offset:3px;cursor:pointer}\n"
    ".q.pick .show input:focus-visible+label{outline:3px solid var(--accent);outline-offset:2px;border-radius:6px}\n"
    ".q.pick .s-off,.q.pick .show input:checked+label .s-on{display:none}.q.pick .show input:checked+label .s-off{display:inline}\n"
    ".q.pick .reveal{display:none;border-top:1px solid var(--line);margin-top:8px;padding-top:6px}\n"
    ".q.pick .m-ok,.q.pick .m-no{display:none;font-weight:700;margin:4px 0}.q.pick .m-ok{color:var(--ok)}.q.pick .m-no{color:var(--bad)}\n"
    ".q.pick:has(.show input:checked) .reveal{display:block}\n"
    + "".join(
        f".q.pick.n{n}:has(.mo {_pick_done(n)}) .reveal{{display:block}}"
        f".q.pick.n{n}:has(.mo {_pick_done(n)}) .show{{display:none}}"
        f".q.pick.n{n}:has(.mo {_pick_done(n)}):not(:has(.mo input:not(.k):checked)) .m-ok{{display:block}}"
        f".q.pick.n{n}:has(.mo {_pick_done(n)}):has(.mo input:not(.k):checked) .m-no{{display:block}}"
        f".q.pick.n{n}:has(.mo {_pick_done(n)}) .mo input.k+label{{border:2px solid var(--ok);background:var(--okbg)}}"
        f".q.pick.n{n}:has(.mo {_pick_done(n)}) .mo input.k+label::after{{content:'Correct answer';color:var(--ok)}}"
        f".q.pick.n{n}:has(.mo {_pick_done(n)}) .mo input.k:checked+label::after{{content:'Your answer: correct'}}"
        f".q.pick.n{n}:has(.mo {_pick_done(n)}) .mo input:not(.k):checked+label{{border:2px solid var(--bad);background:var(--badbg)}}"
        f".q.pick.n{n}:has(.mo {_pick_done(n)}) .mo input:not(.k):checked+label::after{{content:'Your answer: not right';color:var(--bad)}}\n"
        for n in (1, 2, 3))
    + ".q.pick .mo input:checked+label{border-color:var(--accent)}\n"
    # one question at a time (pick_one(), short pages 26/12/2026): the same :target steps as a mock
    ".q-line{margin:0 0 8px}.qs-one ol.qs{margin:0;position:relative}.qs-one li.q{margin:0 0 12px;scroll-margin-top:64px}.qs-end{scroll-margin-top:64px;margin:4px 0 0}\n"
    ".q-nx{margin:12px 0 0}\n@supports not selector(:has(a)){.q-nx{display:none}}\n"
    "@supports selector(:has(a)){.qs-one:has(li.q:target,.qs-end:target) li.q:not(:target),.qs-one li.q:not(:first-child):not(:target)"
    "{position:absolute;visibility:hidden;height:0;overflow:hidden;padding:0;margin:0;border:0}"
    ".q-nx .b{display:none}.qs-one .q-nx .btn:has(.a){background:transparent;color:var(--accent);border:1.5px solid var(--line)}"
    + "".join(f".q.pick.n{n}:has(.mo {_pick_done(n)}) .q-nx .a{{display:none}}.q.pick.n{n}:has(.mo {_pick_done(n)}) .q-nx .b{{display:inline}}"
              f".qs-one .q.pick.n{n}:has(.mo {_pick_done(n)}) .q-nx .btn:has(.a){{background:var(--accent);color:var(--on-accent);border-color:var(--accent)}}"
              for n in (1, 2, 3))
    + ".q.pick:has(.show input:checked) .q-nx .a{display:none}.q.pick:has(.show input:checked) .q-nx .b{display:inline}"
    ".qs-one .q.pick:has(.show input:checked) .q-nx .btn:has(.a){background:var(--accent);color:var(--on-accent);border-color:var(--accent)}"
    ".qs-one:not(:has(.qs-end:target)) .qs-end{display:none}"
    "body:has(.qs-one input:checked):not(:has(.qs-end:target)) .sticky{display:none}}\n"
    # an old browser without :has(): the answer stays open, as it was before the options could be chosen
    + "@supports not selector(:has(a)){.q.pick .reveal{display:block}.q.pick .show{display:none}}\n"
    # phones (smoothness pass 20/12/2026): the verdict under the option, not squeezing it; nav pills 44 px high; a focused
    # option or button is never scrolled under the sticky bar
    "@media (max-width:759px){.mo label{flex-wrap:wrap}.mo input+label::after{flex:0 0 100%;padding-left:calc(1.5em + 10px);align-self:auto}"
    "nav.main a{min-height:44px}html{scroll-padding-bottom:84px}}\n"
)
SITES["sparkwise"]["css_extra"] += SW_PICK_CSS


def qa_block(brand, spec, used):
    """<!--qa:<exam>\\nGroup heading | id,id,...\\n...--> (owner 12/12/2026): a printable questions-and-answers sheet. The
    questions, grouped under headings, show their options with no answer; one answer key follows with the answer, the
    explanation and where to look. Ids are pinned by hand from the shipped bundle (unverified ids are already dropped by
    load_bundle) and may not repeat a question shown elsewhere on the same page."""
    exam, _, rest = spec.partition("\n")
    exam = exam.strip()
    files = load_bundle(brand)
    if f"manifest.{exam}.json" not in files:
        raise SystemExit(f"{brand}: unknown exam '{exam}' in <!--qa:-->")
    by_id = {q["id"]: q for t in files[f"manifest.{exam}.json"]["topics"] for q in files[t["file"]]["questions"]}
    letters = "ABCDEFGH"
    where = "Where to look" if files[f"manifest.{exam}.json"].get("mock", {}).get("openBook") else "Source"
    out, key, n = [], [], 0
    for line in [l for l in rest.strip().split("\n") if l.strip()]:
        head, _, ids = line.rpartition("|")
        ids = [i.strip() for i in ids.split(",") if i.strip()]
        bad = [i for i in ids if i not in by_id or i in used]
        if bad:
            raise SystemExit(f"{brand}: qa ids not shipped, unverified or already on the page: {bad}")
        items = []
        for i in ids:
            q = by_id[i]
            used.add(i)
            n += 1
            scen = f'<p class="scenario">{E(q["scenario"])}</p>' if q.get("scenario") else ""
            opts = "".join(f"<li>{E(o)}</li>" for o in q["options"])
            note = f' <span class="muted small">({hint(q)})</span>' if q["type"] in ("multi", "truefalse") else ""
            items.append(f'<li id="qa{n}">{scen}<p class="qa-stem">{E(q["stem"])}{note}</p>'
                         f'<ol class="opts" type="A">{opts}</ol></li>')
            ans = "; ".join(f"{letters[c]}: {E(q['options'][c])}" for c in sorted(q["correct"]))
            src = f' <span class="src">{where}: {E(q["source"])}.</span>' if q.get("source") else ""
            key.append(f'<li><strong>{ans}.</strong> {E(q.get("explanation", ""))}{src}</li>')
        out.append(f'<h3>{E(head.strip())}</h3>\n<ol class="qa-q" start="{n - len(ids) + 1}">\n' + "\n".join(items) + "\n</ol>")
    out.append(f'<h3 id="qa-answers">Answers and explanations</h3>\n<ol class="qa-key">\n' + "\n".join(key) + "\n</ol>")
    return "\n".join(out)


def short_title(topic, kind, brand):
    for t in (f"{topic}: {kind} Practice Questions | {brand}", f"{topic}: {kind} Practice | {brand}",
              f"{topic}: {kind} Practice", f"{topic} | {kind}"):
        if len(t) <= 60:
            return t
    return f"{topic} | {kind}"


def pick(qs, k):
    if len(qs) <= k:
        return qs
    idx = sorted({round(i * (len(qs) - 1) / (k - 1)) for i in range(k)})
    return [qs[i] for i in idx]


def notes_html(notes):
    if not notes:
        return ""
    parts = "".join(f'<h3>{E(n["heading"])}</h3><p>{E(n["body"])}</p>' for n in notes)
    return f'<section class="card notes" aria-labelledby="notes-h"><h2 id="notes-h">Revision notes</h2>{parts}</section>'


def topic_links(base, exam, files, per_page, short=False):   # short: the names only, what each topic holds is said on its own page
    groups, order = {}, []
    for t in exam["topics"]:
        g = t.get("part") or t.get("area") or ""
        if g not in groups:
            groups[g] = []
            order.append(g)
        n = min(per_page, len(files[t["file"]]["questions"]))
        more = "" if short else f'<span>{E(t["summary"])} · {n} questions</span>'
        groups[g].append(f'<li><a href="~/{base}{t["id"]}/">{E(t["title"])}{more}</a></li>')
    return "\n".join((f"<h3>{E(g)}</h3>" if g else "") + '<ul class="links">' + "".join(groups[g]) + "</ul>" for g in order)


def topic_pitch(cfg, bundle, exam_id, topic_id, short):
    t = facts(bundle)["exams"][exam_id]["topics"][topic_id]
    free = "all free" if t["free"] == t["n"] else f"{t['free']} free, the rest with {cfg.get('paid_name', 'Pro')}"
    return f"The {cfg['name']} app has all {t['n']} {E(short)} questions in this topic, with explanations: {free}."


def more_exams_links():
    """Links from /practice/ to the per-exam pages of the Sparkwise 1.2.0 packs."""
    F = facts("sparkwise")
    items = []
    for key, p in PACKS.items():
        k = pack_key(p)
        names = " and ".join(F["exams"][e]["title"] for e in p["exams"]) if len(p["exams"]) < 3 else \
            "2391-52, 2391-50 and 2391-51 inspection and testing"
        items.append(f'<li><a href="~/{p["page"]}">{E(p["label"][0].upper() + p["label"][1:])}: free exam questions'
                     f'<span>{names} · {fact("sparkwise", "count", k):,} questions in the app · {p["price"]} for 1 year{"{{2366:where}}" if key == "cg2366" else ""}</span></a></li>')
    return '<ul class="links">' + "".join(items) + "</ul>"


# CTR fix (owner 12/12/2026): topic pages on Google's first page with impressions but no clicks get a title, description and
# H1 that promise the free questions with their count. Counts are filled from the shipped bundle at build time.
SW_PRACTICE_SEO = {
    ("ecs-hse", "work-at-height"): dict(
        title="Work at Height Questions and Answers: 10 Free (ECS HS&E) | Sparkwise",
        description="10 free work at height questions with answers and explanations: the Work at Height Regulations, ladders, "
                    "towers, scaffolds and MEWPs. All {{count:ecs-hse/work-at-height}} in Sparkwise.",
        h1="Work at height questions and answers: 10 free ECS HS&amp;E practice questions"),
    ("ecs-hse", "manual-handling"): dict(
        title="Manual Handling Questions and Answers: 10 Free (ECS HS&E) | Sparkwise",
        description="10 free manual handling questions with answers and explanations: avoiding and assessing lifting risks, "
                    "safe lifting and handling aids. All {{count:ecs-hse/manual-handling}} in Sparkwise.",
        h1="Manual handling questions and answers: 10 free ECS HS&amp;E practice questions"),
}


# Search Console pass 20/12/2026: the 18th Edition topic pages sat on Google's first page (positions 5 to 9) with no clicks and
# a title that promised nothing ("<Topic> | 18th Edition"). Same idea as SW_PRACTICE_SEO: the searcher's topic words first,
# then the free questions. Short names keep the title near 60 characters.
SW_18TH_TOPIC_NAMES = {
    "amendment-4": "Amendment 4 (A4:2026)", "definitions": "BS 7671 Definitions", "design-calcs": "Cable and Zs Calculations",
    "devices-earthing": "Earthing and Bonding", "disturbances-isolation": "Isolation and Switching",
    "general-characteristics": "General Characteristics", "inspection-testing": "Inspection and Testing",
    "other-equipment": "Batteries and Safety Services", "part8-appendices": "Part 8 and Appendices",
    "scope-principles": "Scope and Principles", "shock-protection": "Electric Shock Protection",
    "special-energy": "Solar PV, PoE and EV Charging", "special-sites": "Farms, Caravans and Marinas",
    "special-wet-heat": "Bathrooms, Pools and Saunas", "thermal-overcurrent": "Overcurrent Protection",
    "wiring-systems": "Wiring Systems",
}


def sw_18th_topic_seo(t, n):
    name = SW_18TH_TOPIC_NAMES.get(t["id"])
    if not name:
        return {}
    return dict(title=f"{name}: {n} Free 18th Edition Questions",
                description=f"{n} free 18th Edition questions on {sw_lower_name(name)}, with answers explained (2382-26, BS 7671 A4:2026). "
                            f"Then all {{{{count:bs7671/{t['id']}}}}} in your browser or on Android.")


def sw_lower_name(name):
    """'Isolation and Switching' -> 'isolation and switching'; keeps BS, PV, PoE, EV, Zs, Part 8, Amendment 4 (A4:2026)."""
    keep = lambda w: w in ("Zs", "Part", "Amendment", "BS") or any(c.isdigit() for c in w) or any(c.isupper() for c in w[1:])
    return " ".join(w if keep(w) else w.lower() for w in name.split())


# SEO pass 2 (20/12/2026): each 18th Edition topic page links to the guides on its subject, with the searcher's words.
SW_TOPIC_GUIDES = {
    "shock-protection": [("rcd-protection", "30mA RCD rules", "Which circuits need a 30 mA RCD, Type A or AC, and RCD test times"),
                         ("max-zs", "Max Zs table", "Maximum Zs for Type B and C breakers and the 80% rule")],
    "devices-earthing": [("pme-vs-pnb", "PME vs PNB", "The two forms of TN-C-S earthing and how to tell them apart"),
                         ("rcd-protection", "RCD protection", "RCD types, BS numbers and where 30 mA protection is required")],
    "general-characteristics": [("earthing-systems", "TN-S, TN-C-S and TT earthing systems", "How to tell which earthing system you have")],
    "special-wet-heat": [("bathroom-zones", "Bathroom zones", "Zones 0, 1 and 2, sockets, IP ratings and RCDs")],
    "amendment-4": [("amendment-4", "BS 7671 Amendment 4 changes", "What A4:2026 changed, at a glance")],
    "design-calcs": [("cable-sizing-voltage-drop", "Voltage drop calculator and cable sizing", "Worked cable sizing and volt drop sums"),
                     ("max-zs", "Max Zs calculator", "Maximum Zs values and the 0.8 rule"),
                     ("r1-r2-zs-calculation", "How to calculate Zs and R1+R2", "Radial, ring or from the cable length, step by step"),
                     ("18th-edition-calculations", "Calculation practice with new numbers", "Type the answer to a fresh sum, then see the working"),
                     ("ohms-law-calculator", "Ohm's law calculator", "Volts, amps, ohms and watts, with the working")],
    "inspection-testing": [("r1-r2-zs-calculation", "How to calculate Zs and R1+R2", "Radial, ring or from the cable length, step by step"),
                           ("eicr-codes", "EICR codes C1, C2, C3 and FI", "What each code means, with examples")],
    "disturbances-isolation": [("surge-protection-spd", "Surge protection (SPDs)", "When an SPD is needed and which type")],
}


def sw_topic_guides(slug, topic_id):
    if slug != "18th-edition":
        return ""
    return "".join(f'<li><a href="~/{u}/">{E(a)}<span>{E(d)}</span></a></li>' for u, a, d in SW_TOPIC_GUIDES.get(topic_id, []))


NUDGE_AT = 4   # practice pages: a slim browser-first nudge after the 4th question (conversion design 14/12/2026)


def sw_nudge(text, pos):
    """A slim call to action between questions: the browser button with a Google Play text link beside it."""
    return (f'<div class="nudge"><p>{text}</p><p class="go"><a class="btn web" href="~web:{pos}">Keep practising in your browser</a>'
            f' <span class="small">or <a href="~play:{pos}">get it on Google Play</a></span></p></div>')


def sw_sample_nudge(spec):
    """The nudge line after question 4 of a sample (<!--sample:...-->) on an exam page."""
    exams = spec.split("|")
    label = OPEN_SCOPES[exams[0]]["label"] if len(exams) > 1 else E(facts("sparkwise")["exams"][exams[0]]["short"])
    return f"Getting the hang of it? Sparkwise has all {{{{count:{spec}}}}} {label} questions, plus timed mock exams."


def sparkwise_practice(cfg, out):
    files = load_bundle("sparkwise")
    PER = 10
    exams = [("18th-edition", "bs7671", files["manifest.bs7671.json"], "18th Edition", "Where to look"),
             ("ecs-hse", "ecs-hse", files["manifest.ecs-hse.json"], "ECS HS&E", "Source")]
    total = 0
    for slug, exam_id, ex, short, label in exams:
        topics = ex["topics"]
        for i, t in enumerate(topics):
            tf = files[t["file"]]
            qs = pick(tf["questions"], PER)
            total += len(qs)
            path = f"practice/{slug}/{t['id']}/"
            nxt = topics[(i + 1) % len(topics)]
            prv = topics[i - 1]
            seo = SW_PRACTICE_SEO.get((slug, t["id"])) or (sw_18th_topic_seo(t, len(qs)) if slug == "18th-edition" else {})
            exam_line = ("Open book: have your BS 7671:2018+A4:2026 ready."
                         if slug == "18th-edition" else
                         "Closed book, like the real test.")
            # Short since 26/12/2026: the questions one at a time under the h1, then where to go next; the notes are a fold. The topic pages
            # are children of the questions hub (SEO pass 2, 20/12/2026): its link stays in sight.
            line = f"{len(qs)} questions, one at a time, no sign-up. {exam_line}"
            notes = "".join(f'<h3>{E(n["heading"])}</h3><p>{E(n["body"])}</p>' for n in tf.get("notes") or [])
            fold = f'<div class="folds">\n<details class="fold" id="notes"><summary><h2>Revision notes</h2></summary>\n{notes}\n</details>\n</div>' if notes else ""
            hub = ('<li><a href="~/18th-edition-exam-questions/">18th Edition exam questions and answers<span>From every Part of the book</span></a></li>'
                   '<li><a href="~/18th-edition-mock-test/">18th Edition mock exam<span>A free paper at the real pace</span></a></li>'
                   if slug == "18th-edition" else
                   '<li><a href="~/ecs-hse-mock-test/">ECS mock test<span>A free paper at the real pace</span></a></li>')
            guide = ('<li><a href="~/18th-edition-exam/">18th Edition exam guide<span>Format, open-book rules and booking</span></a></li>' if slug == "18th-edition" else
                     '<li><a href="~/ecs-hse-assessment/">ECS HS&amp;E assessment guide<span>Format, booking and renewal</span></a></li>')
            body = f"""<p class="crumb"><a href="~/practice/">Free practice</a> › <a href="~/practice/#{slug}">{E(short)}</a></p>
<h1>{seo.get('h1') or E(t['title']) + ': free ' + E(short) + ' practice questions'}</h1>
<p class="lead">{E(t['summary'])}</p>
{pick_one(qs, line, pick_end(cfg, len(qs), exam_id, t["id"]), label)}
<!--notice{': The ECS prints its own bank, with answers, in its free revision guide.' if slug == 'ecs-hse' else ''}-->
<h2 id="more">More {E(short)} topics</h2>
<ul class="links"><li><a href="~/practice/{slug}/{nxt['id']}/">Next: {E(nxt['title'])}<span>{len(pick(files[nxt['file']]['questions'], PER))} free questions</span></a></li>
{sw_topic_guides(slug, t['id'])}{hub}{guide}
<li><a href="~/practice/{slug}/{prv['id']}/">Previous: {E(prv['title'])}</a></li></ul>
{fold}"""
            meta = {"title": seo.get("title") or short_title(t['title'], short, "Sparkwise"),
                    "description": seo.get("description") or f"Free {short} practice questions on {t['title'].lower()}, with answers and explanations. "
                                   + ("BS 7671:2018+A4:2026, C&G 2382-26." if slug == "18th-edition" else "ECS Health, Safety & Environmental assessment."),
                    "nav": "practice", "updated": max(files["manifest.json"].get("updated", TODAY), "2026-12-26"), "app-exam": exam_id,
                    "layout": "tool", "pitch": topic_pitch(cfg, "sparkwise", exam_id, t["id"], short)}
            if not seo:
                meta["description"] = meta["description"][:158]
            write(out, path, page("sparkwise", cfg, path, meta, body, [("Free practice", f"https://{cfg['host']}/practice/")]))
    bs, ecs = files["manifest.bs7671.json"], files["manifest.ecs-hse.json"]
    body = f"""<h1>Free 18th Edition and ECS HS&amp;E practice questions</h1>
<p class="lead">{total} free questions by topic, no sign-up, each with the answer and an explanation: pick a topic and start.</p>
<h2 id="18th-edition">18th Edition practice (BS 7671:2018+A4:2026)</h2>
{topic_links('practice/18th-edition/', bs, files, PER, short=True)}
<!--notice-->
<h2 id="ecs-hse">ECS HS&amp;E practice</h2>
<p>For the ECS card. The CITB HS&amp;E test used for CSCS cards does not count for ECS.</p>
{topic_links('practice/ecs-hse/', ecs, files, PER, short=True)}
<!--appcta
title: All {{{{count:bs7671+ecs-hse}}}} questions, and full mock exams, in the app
text: Every answer explained, worked solutions for calculations and timed mocks at the real length. {{{{free:bs7671}}}} of the 18th Edition questions are free in the app.
pos: inline-18th
-->
<div class="folds">
<details class="fold" id="more-exams"><summary><h2>Free questions for the other exams in Sparkwise</h2></summary>
<p>Each page has free questions with answers and explanations, the real exam format and what it covers.</p>
{more_exams_links()}
</details>
<details class="fold" id="about-tests"><summary><h2>The two tests, and how to use these questions</h2></summary>
<p><strong>18th Edition (City &amp; Guilds 2382-26):</strong> an online multiple-choice exam of {bs['mock']['questionCount']} questions in {bs['mock']['minutes']} minutes, open book, so practise with your own copy of BS 7671 to hand. Each answer points to a regulation, table or appendix to look up. Read the <a href="~/18th-edition-exam/">18th Edition exam guide</a> and <a href="~/amendment-4/">what changed in Amendment 4</a>, or try <a href="~/18th-edition-exam-questions/">18th Edition exam questions and answers</a> from every Part of the book. Looking for an 18th Edition course online for free? See <a href="~/18th-edition-course-online/">what is free and what you pay for</a>.</p>
<p>The ECS Health, Safety and Environmental assessment is the test most electrotechnical workers pass to get or renew an ECS card. It has {ecs['mock']['questionCount']} multiple-choice questions in {ecs['mock']['minutes']} minutes and is closed book. Read the <a href="~/ecs-hse-assessment/">ECS HS&amp;E assessment guide</a> or go to the <a href="~/ecs-hse-mock-test/">ECS mock test</a>.</p>
<p>Every question is original and comes from the Sparkwise app; only questions we have checked are published. No app or website can show you the real exam questions.</p>
</details>
<!--sources-->
</div>"""
    meta = {"title": "Free 18th Edition, ECS, 2391 & AM2 Practice Questions | Sparkwise",
            "description": f"{total} free practice questions by topic for the 18th Edition (C&G 2382-26, BS 7671 A4:2026) and the ECS HS&E assessment, with answers and explanations.",
            "nav": "practice", "updated": max(files["manifest.json"].get("updated", TODAY), "2026-12-26"),
            "layout": "info", "pitch": "Try free questions here, then practise all {{count:bs7671+ecs-hse}} in the Sparkwise app, with timed mock exams in the real format."}
    write(out, "practice/", page("sparkwise", cfg, "practice/", meta, body))
    return total


def hivis_practice(cfg, out):
    files = load_bundle("hivis")
    PER = 6
    ex = files["manifest.operatives.json"]
    topics = ex["topics"]
    total = 0
    for i, t in enumerate(topics):
        tf = files[t["file"]]
        qs = pick(tf["questions"], PER)
        total += len(qs)
        path = f"practice/{t['id']}/"
        nxt, prv = topics[(i + 1) % len(topics)], topics[i - 1]
        body = f"""<p class="crumb"><a href="~/practice/">Free practice</a> › {E(t.get('area', ''))}</p>
<h1>{E(t['title'])} questions: free CITB HS&amp;E test practice</h1>
<p class="lead">{E(t['summary'])}</p>
<p class="muted">{len(qs)} original questions from the HiVis app for the CITB HS&amp;E Operatives test, each with the answer and an explanation. No sign-up, nothing saved. These are not the real test questions: no app or website can show you those.</p>
{render_questions(qs)}
<!--after-questions:operatives/{t['id']} shown={len(qs)}-->
{notes_html(tf.get('notes'))}
<h2 id="more">More topics</h2>
<ul class="links"><li><a href="~/practice/{prv['id']}/">Previous: {E(prv['title'])}<span>{E(prv['summary'])}</span></a></li>
<li><a href="~/practice/{nxt['id']}/">Next: {E(nxt['title'])}<span>{E(nxt['summary'])}</span></a></li>
<li><a href="~/citb-mock-test/">CITB mock test<span>50 questions in 45 minutes, a timing plan and 10 free questions</span></a></li>
<li><a href="~/guide/">HS&amp;E test guide<span>Format, pass mark, booking, ID and how to prepare</span></a></li></ul>
<!--cta-->"""
        tt = t['title']   # search wording: "<topic> questions" + CITB test (never CSCS in a title, owner policy)
        title = next((x for x in (f"{tt} Questions and Answers: CITB Test | HiVis", f"{tt} Questions: CITB HS&E Test | HiVis",
                                  f"{tt} Questions: CITB Test | HiVis", f"{tt} Questions: CITB Test") if len(x) <= 60), f"{tt} | CITB Test")
        meta = {"title": title,
                "description": f"Free {tt.lower()} questions with answers for the CITB health and safety (CSCS card) test: {len(qs)} original Operatives questions, explained. No sign-up."[:158],
                "nav": "practice", "pitch": topic_pitch(cfg, "hivis", "operatives", t["id"], "Operatives")}
        write(out, path, page("hivis", cfg, path, meta, body, [("Free practice", f"https://{cfg['host']}/practice/")]))
    m = ex["mock"]
    body = f"""<h1>Free CITB test practice questions: HS&amp;E Operatives, by topic</h1>
<p class="lead">{total} free practice questions for the CITB Health, Safety and Environment Operatives test, by topic, each with the answer and an explanation.</p>
<p class="muted">Free, with no sign-up and nothing saved. Every question is original and comes from the HiVis app, which has {{{{count:operatives}}}} Operatives questions and {{{{count:all}}}} across all seven tests. No app or website can show you the real test questions.</p>
<p>{E(ex['description'])} The real test has {m['questionCount']} questions in {m['minutes']} minutes. Read the <a href="~/guide/">HS&amp;E test guide</a> for the format, booking and what to bring, take the <a href="~/citb-mock-test/">CITB mock test</a> for a timing plan, or try 12 mixed <a href="~/citb-test-questions-and-answers/">CITB test questions and answers</a> from every area.</p>
<!--appcta
title: Practise all {{{{count:operatives}}}} Operatives questions in HiVis
text: Every topic, simple explanations with read aloud, and full 50-question mock tests timed at 45 minutes with 45 to pass. {{{{free:operatives}}}} of the Operatives questions are free in the app.
pos: inline-top
-->
<h2 id="topics">Topics</h2>
{topic_links('practice/', ex, files, PER)}
<!--cta-->
<!--sources-->"""
    meta = {"title": "Free CITB Test Practice Questions 2026, by Topic | HiVis",
            "description": f"{total} free CITB health and safety (CSCS card) test practice questions in {len(topics)} topics, with answers and explanations. 50 questions, 45 to pass. No sign-up.",
            "nav": "practice",
            "pitch": "Try free questions here, then practise all {{count:operatives}} Operatives questions in the HiVis app, with timed 50-question mocks."}
    write(out, "practice/", page("hivis", cfg, "practice/", meta, body))
    return total


# ---------- Burnerwise: free practice by topic (shipped CCN1 pack) ----------

BW_TITLES = {   # search wording per topic (docs/seo-strategy.md, Burnerwise keyword targets)
    "legislation": "Gas Safety Regulations Questions (GSIUR): CCN1 Practice",
    "landlords": "Landlord Gas Safety Check Questions: CCN1 Practice",
    "emergency": "Gas Escape and Emergency Questions: CCN1 Practice",
    "combustion-co": "Combustion and Carbon Monoxide Questions: CCN1",
    "unsafe-situations": "Unsafe Situations Questions: CCN1 Gas Practice",
    "ventilation": "Gas Ventilation Questions: CCN1 Practice with Answers",
    "pipework": "Gas Pipework Questions: CCN1 Practice with Answers",
    "tightness-purging": "Tightness Testing and Purging Questions: CCN1 Practice",
    "meters-controls": "Gas Meter and Emergency Control Questions: CCN1",
    "appliances": "Gas Appliance Questions: CCN1 Practice with Answers",
    "chimneys-flues": "Chimney and Flue Questions: CCN1 Practice with Answers",
}
BW_NOTES_SHOWN = 4   # notes printed in full on a paid topic's page; the free topics print all of theirs


def bw_low(t):
    """'Landlords, safety checks and CO alarms' -> 'landlords, safety checks and CO alarms' (keeps CO, GSIUR)."""
    return t[0].lower() + t[1:]


def bw_notes(tf, t, free_topic):
    notes = tf.get("notes") or []
    if not notes:
        return ""
    shown = notes if free_topic else notes[:BW_NOTES_SHOWN]
    parts = "".join(f'<h3>{E(n["heading"])}</h3><p>{E(n["body"])}</p>' for n in shown)
    rest = notes[len(shown):]
    more = ""
    if rest:
        more = (f'<p class="more-notes"><strong>{len(rest)} more notes on this topic are in the app:</strong> '
                + "; ".join(E(bw_low(n["heading"])) for n in rest) + ".</p>")
    return (f'<section class="card notes" aria-labelledby="notes-h"><h2 id="notes-h">Revision notes: {E(bw_low(t["title"]))}</h2>'
            f'{parts}{more}</section>')


def burnerwise_practice(cfg, out):
    files = load_bundle("burnerwise")
    PER = 10
    ex = files["manifest.ccn1.json"]
    F = facts("burnerwise")["exams"]["ccn1"]
    topics = ex["topics"]
    host = cfg["host"]
    total = 0
    for i, t in enumerate(topics):
        tf = files[t["file"]]
        qs = pick(tf["questions"], PER)
        total += len(qs)
        info = F["topics"][t["id"]]
        path = f"practice/{t['id']}/"
        nxt, prv = topics[(i + 1) % len(topics)], topics[i - 1]
        low = bw_low(t["title"])
        free = ("this whole topic is free in the app" if info["free_topic"] else
                f"{info['free']} are free in the app and the rest come with Burnerwise Pro, £9.99 for 1 year")
        body = f"""<p class="crumb"><a href="~/practice/">Free practice</a> › {E(t.get('part', ''))}</p>
<h1>{E(t['title'])}: free CCN1 practice questions</h1>
<p class="lead">{E(t['summary'])}</p>
<p class="muted">{len(qs)} original questions from the Burnerwise app, each with the answer, an explanation and the source it rests on. Try to find each answer in the document it names before you open it: knowing where a rule is matters more than memorising it. No sign-up, nothing saved. These are not the real assessment questions: no app or website can show you those.</p>
<p>{PLAY_BTN.format(pos='top-topic')} <a class="btn ghost" href="~/ccn1-mock-exam/">How the practice mock works</a></p>
{render_questions(qs)}
<!--after-questions:ccn1/{t['id']} shown={len(qs)}-->
{bw_notes(tf, t, info['free_topic'])}
<h2 id="more">More CCN1 topics</h2>
<ul class="links"><li><a href="~/practice/{prv['id']}/">Previous: {E(prv['title'])}<span>{E(prv['summary'])}</span></a></li>
<li><a href="~/practice/{nxt['id']}/">Next: {E(nxt['title'])}<span>{E(nxt['summary'])}</span></a></li>
<li><a href="~/ccn1-exam/">CCN1 guide<span>What the assessment covers, who sets it and how to prepare</span></a></li>
<li><a href="~/ccn1-questions-and-answers/">CCN1 questions and answers<span>Ten more free questions across every topic</span></a></li></ul>
<!--cta-->"""
        title = BW_TITLES[t["id"]]
        if len(title) + 13 <= 60:
            title += " | Burnerwise"
        desc = next(d for d in (
            f"Free CCN1 practice questions on {low}, with answers, explanations and the source of each rule. Original questions, no sign-up.",
            f"Free CCN1 practice questions on {low}, with answers, explanations and sources. No sign-up.",
            f"Free CCN1 practice questions on {low}, with answers and sources.") if len(d) <= 158)
        meta = {"title": title, "description": desc, "nav": "practice", "updated": files["manifest.json"].get("updated", TODAY),
                "pitch": f"The Burnerwise app has all {info['n']} CCN1 questions on {E(low)}, each with its source: {free}."}
        write(out, path, page("burnerwise", cfg, path, meta, body, [("Free practice", f"https://{host}/practice/")]))
    m = ex["mock"]
    body = f"""<h1>Free CCN1 practice questions by topic</h1>
<p class="lead">{total} free practice questions for the theory side of the ACS core domestic natural gas safety assessment (CCN1), in {len(topics)} topics, each with the answer, an explanation and the source of the rule.</p>
<p>{PLAY_BTN.format(pos='top-practice')} <a class="btn ghost" href="~/ccn1-questions-and-answers/">Ten mixed questions</a></p>
<p class="muted">Free, with no sign-up and nothing saved. Every question is original and comes from the Burnerwise app, which has all {{{{count:ccn1}}}}; only questions we have checked against a free public source are published. They are not the real assessment questions: no app or website can show you those.</p>
<h2 id="topics">Choose a topic</h2>
<p>The topics follow the areas of the CCN1 assessment criteria that can be revised from free public sources: the Gas Safety (Installation and Use) Regulations 1998, HSE&#8217;s Approved Code of Practice L56 and Approved Document J. Each page has {PER} questions and revision notes. Read the <a href="~/ccn1-exam/">CCN1 guide</a> for what the assessment covers, or the <a href="~/gas-safety-regulations-1998/">regulation finder</a> to see which regulation covers what.</p>
{topic_links('practice/', ex, files, PER)}
<!--appcta
title: All {{{{count:ccn1}}}} CCN1 questions and timed mock tests in the app
text: Every topic with explanations that name the regulation or paragraph, study notes, the Find it fast look-up drill and {m['questionCount']}-question practice mocks timed at {m['minutes']} minutes. {{{{free:ccn1}}}} of the questions and one full mock are free.
pos: inline-practice
-->
<h2 id="mock">Ready for a timed test?</h2>
<ul class="links"><li><a href="~/ccn1-mock-exam/">CCN1 mock exam<span>How the {m['questionCount']}-question practice mock works, a timing plan and ten free questions</span></a></li>
<li><a href="~/acs-reassessment/">ACS re-assessment guide<span>The five-year renewal, when to book and how to revise for it</span></a></li></ul>
<!--cta-->
<!--sources-->"""
    meta = {"title": "Free CCN1 Practice Questions by Topic (ACS Gas) | Burnerwise",
            "description": f"{total} free CCN1 practice questions in {len(topics)} topics for the ACS core gas safety assessment, with answers, explanations and sources. No sign-up.",
            "nav": "practice", "updated": files["manifest.json"].get("updated", TODAY),
            "pitch": "Try free questions here, then revise all {{count:ccn1}} in the Burnerwise app, with timed practice mocks and every answer sourced."}
    write(out, "practice/", page("burnerwise", cfg, "practice/", meta, body))
    return total


# ---------- FareBack: one page per train company (src/fareback/operators.json) ----------

_FB_OPS = None


def fb_ops():
    global _FB_OPS
    if _FB_OPS is None:
        _FB_OPS = json.load(open(os.path.join(ROOT, "src", "fareback", "operators.json"), encoding="utf-8"))
    return _FB_OPS


def fb_scheme(o):
    """('DR15', 'pays from 15 minutes late') etc."""
    if o["scheme"] == "own":
        return o.get("scheme_name", "Own scheme"), f"its own scheme, for delays of {o['start']}"
    mins = o["scheme"][2:]
    return o["scheme"], f"Delay Repay from {mins} minutes late"


def fb_money(x):
    return f"£{x:,.0f}" if x >= 1000 and x == int(x) else f"£{x:,.2f}"


def fb_example(o):
    """A worked example from the company's own bands (no invented rules)."""
    if o["scheme"] in ("DR15", "DR30"):
        single, ret = 24.60, 48.00
        return (f"<p><strong>Example.</strong> You paid {fb_money(single)} for a single and your {E(o['short'])} train reached your "
                f"destination 34 minutes late: 50% of the fare, <strong>{fb_money(single / 2)}</strong>. With a {fb_money(ret)} return and "
                f"only the way home 34 minutes late: 25% of the return fare, <strong>{fb_money(ret / 4)}</strong>. "
                f"An hour late on a single: the whole {fb_money(single)} back.</p>")
    if o["code"] == "GC":
        return "<p><strong>Example.</strong> A £60.00 single that arrives 75 minutes late pays 50%, <strong>£30.00</strong>; 2 hours 10 minutes late pays 75%, <strong>£45.00</strong>.</p>"
    if o["code"] == "HX":
        return "<p><strong>Example.</strong> A £25.00 ticket that arrives 40 minutes late pays 25%, <strong>£6.25</strong>; 65 minutes late pays 50%, <strong>£12.50</strong>.</p>"
    if o["code"] == "ME":
        return "<p><strong>Example.</strong> A £4.00 single on a Merseyrail train that arrives 35 minutes late: the full <strong>£4.00</strong> back.</p>"
    return ""


def fb_season_example(o):
    d = o.get("season_divisor")
    if not d:
        return ""
    price = 4640.0
    per = price / d
    first = "20 minutes late pays 25% of that, <strong>{}</strong>; ".format(fb_money(per / 4)) if o["scheme"] == "DR15" else ""
    return (f"<p><strong>Example.</strong> An annual season costing {fb_money(price)} gives a journey value of {fb_money(price)} ÷ {d} = "
            f"{fb_money(per)}. Arriving {first}34 minutes late pays 50%, <strong>{fb_money(per / 2)}</strong>. Small amounts, but a commuter "
            f"delayed twice a week has around 90 claims a year.</p>")


GENERIC_REJECT = [
    "You gave the train you actually caught instead of the one you planned to catch. The National Rail Conditions of Travel (33.1) ask for the train you intended to use.",
    "The claim arrived after the deadline.",
    "The delay at your destination was under the threshold. It is measured against the timetable in force that day, so a published engineering-works timetable is the baseline, not the normal one (Conditions of Travel 32.1).",
    "The ticket image does not show what the company needs, such as the ticket number, journey and price.",
    "The journey was already claimed, including by an automatic claim.",
]


def fb_operator_page(cfg, o, prev, nxt):
    scheme, scheme_txt = fb_scheme(o)
    name, short = E(o["name"]), E(o["short"])
    rows = "".join(f"<tr><td>{E(a)}</td><td>{E(b)}</td><td>{E(c)}</td></tr>" for a, b, c in o["bands"])
    head_ret = "Return ticket (one way delayed)"
    bands_note = f'<p class="muted small">{E(o["bands_note"])}</p>' if o.get("bands_note") else ""
    # CTR fix 04/12/2026: the lead answers the query on the first screen (threshold, amount, deadline, claim link)
    lead_name = E(fb_lead_name(o))
    lead_form = f'<a href="{E(o["claim_url"])}" rel="noopener">{short}&#8217;s online claim form</a>'
    if o.get("claim_url2"):
        lead_form += f' (London Northwestern Railway has <a href="{E(o["claim_url2"][1])}" rel="noopener">its own form</a>)'
    lead_end = "" if fb_pick_bands(o) else f"Below: how much you get, each step and what to do if {short} {'say' if ' and ' in o['short'] else 'says'} no."
    if o["scheme"] == "own":
        lead = (f"{lead_name} runs its own compensation scheme ({E(o['scheme_name'])}) instead of the standard Delay Repay bands: "
                f"{E(fb_pay_range(o))}, for delays of {E(o['start'])}. Claim on {lead_form} {E(o['window'])}. {lead_end}".rstrip())
    else:
        lead = (f"{lead_name} {'pay' if ' and ' in o['name'] else 'pays'} Delay Repay when your train arrives at least {o['scheme'][2:]} minutes late ({scheme}): "
                f"{E(fb_pay_range(o))}, depending on the delay. Claim on {lead_form} {E(o['window'])}. {lead_end}".rstrip())
    auto = o.get("auto")
    auto_html = (f"<h2 id=\"automatic\">Does {short} pay automatically?</h2>\n<p><strong>{E(auto[0])}.</strong> {E(auto[1])}</p>\n"
                 f"<p>Anything it does not cover, you claim yourself. <a href=\"~/automatic-delay-repay/\">How every train company&#8217;s automatic scheme compares</a>.</p>") if auto else (
        f"<h2 id=\"automatic\">Does {short} pay automatically?</h2>\n<p>No. {name} has no automatic or one-click scheme on the pages we read, so you claim every delayed journey yourself. "
        f"<a href=\"~/automatic-delay-repay/\">Which train companies do pay automatically</a>.</p>")
    claim2 = ""
    if o.get("claim_url2"):
        claim2 = f' (for London Northwestern Railway, use its <a href="{E(o["claim_url2"][1])}" rel="noopener">own claim form</a>)'
    ev = "".join(f"<li>{E(x)}</li>" for x in o["evidence"])
    rej = "".join(f"<li>{E(x)}</li>" for x in o.get("reject", []) + GENERIC_REJECT)
    notes = "".join(f"<li>{E(x)}</li>" for x in o.get("notes", []))
    notes_html = f"<h2 id=\"good-to-know\">Good to know about {short}</h2>\n<ul>{notes}</ul>" if notes else ""
    srcs = "".join(f'<li><a href="{E(u)}" rel="noopener">{E(t)}</a> <span class="muted">({name})</span></li>' for t, u in o["sources"])
    complaints_label = E(o.get("complaints_label") or f"{o['short']} complaints and contact")
    commuter = ""
    if o.get("commuter"):
        commuter = f"""<!--appcta
title: Commute on {short}? Let FareBack Pro check every train
text: Save your commute once. FareBack Pro checks it every travel day against National Rail data, does the season ticket maths and looks back 28 days for delays you can still claim. One 20-minute delay on a £10 season journey pays £2.50{FB_PRO_PAYS}
pos: inline-commuter
-->"""
    else:
        commuter = f"""<!--appcta
title: Know straight away when a {short} delay pays
text: Save a journey and FareBack checks the real arrival time after the train is due, tells you if {short}'s rules say you can claim, and gets every detail ready to copy into the claim form.
pos: inline-operator
-->"""
    window_short = "28 days" if "28 days" in o["window"] else "the deadline"
    # 06/12/2026: answers for the searches these pages get ("<company> claim form", "complaints", "refunds", "how long")
    orr_fy = o.get("appeal", {}).get("orr_fy")
    speed = (f"{E(orr_fy['name'])} closed {orr_fy['within20']}% of its delay compensation claims within 20 working days "
             f"(Office of Rail and Road, April 2025 to March 2026)") if orr_fy else ""
    speed_dt = f"<dt>How long it takes</dt><dd>{speed}</dd>" if speed else ""
    has_appeal = o.get("appeal", {}).get("page")
    appeal_dd = f' · <a href="{fb_appeal_url(o)}">{short} claim rejected? Appeal guide</a>' if has_appeal else ""
    form_more = f' London Northwestern Railway has <a href="{E(o["claim_url2"][1])}" rel="noopener">its own form</a>.' if o.get("claim_url2") else ""
    faq_more = f"""<h3 class="faq-q">Where is the {short} Delay Repay claim form?</h3>
<div class="faq-a"><p>On {short}&#8217;s own website: <a href="{E(o['claim_url'])}" rel="noopener">{short} claim form</a>.{form_more} Account needed: {E(o['account'][0].lower() + o['account'][1:])} Postal claims: {E(o['postal'][0].lower() + o['postal'][1:])}</p></div>
""" + (f"""<h3 class="faq-q">How long does {short} Delay Repay take to pay?</h3>
<div class="faq-a"><p>{speed}. When the money arrives after that depends on the payment method you choose (see how {short} pays, above).</p></div>
""" if speed else "") + f"""<h3 class="faq-q">Is it a refund or Delay Repay?</h3>
<div class="faq-a"><p>Delay Repay is compensation when you travel and arrive late. A refund is for a journey you did not make, for example because the train was cancelled and you chose not to go, and you ask the retailer that sold the ticket. See <a href="~/cancelled-trains/">train cancelled: refund or Delay Repay</a>.</p></div>
<h3 class="faq-q">How do I complain to {short}?</h3>
<div class="faq-a"><p>Use <a href="{E(o['complaints_url'])}" rel="noopener">{complaints_label}</a>. {E(o['appeal']['response']) if o.get('appeal', {}).get('response') else ''}{(' For a rejected or underpaid claim, follow the <a href="' + fb_appeal_url(o) + '">' + short + ' appeal guide</a>.') if has_appeal else ''} If you are still unhappy after the final response, or after 40 working days, the <a href="~/rail-ombudsman/">Rail Ombudsman</a> is free.</p></div>"""
    faq = f"""<h2 id="faq">{short} Delay Repay questions</h2>
<h3 class="faq-q">Is {short} DR15 or DR30?</h3>
<div class="faq-a"><p>{('It is ' + scheme + ': ' + name + ' pays from ' + o['scheme'][2:] + ' minutes late.') if o['scheme'] != 'own' else (name + ' runs its own scheme instead of Delay Repay: it pays for delays of ' + E(o['start']) + '.')} The amounts are in the table above. Checked on {short}&#8217;s own pages on {ddmmyyyy(fb_ops()['checked'])}.</p></div>
<h3 class="faq-q">How long do I have to claim from {short}?</h3>
<div class="faq-a"><p>Claim {E(o['window'])}. Claiming within a few days is easiest: you still have the ticket and know which train you planned to catch.</p></div>
<h3 class="faq-q">Does {short} pay compensation automatically?</h3>
<div class="faq-a"><p>{(E(auto[0]) + ': ' + E(auto[1])) if auto else 'No. You claim each delayed journey yourself.'}</p></div>
<h3 class="faq-q">I bought my ticket from another website. Who do I claim from?</h3>
<div class="faq-a"><p>From the train company whose train delayed you, not the website or app that sold the ticket. If your journey used several companies, you can send the claim to any of them and it must pass it on to the one responsible (National Rail Conditions of Travel 32.1). Refunds for journeys you did not make are different: those go to the retailer.</p></div>
<h3 class="faq-q">What if {short} rejects or underpays my claim?</h3>
<div class="faq-a"><p>Ask {short} to look again, with your evidence, then make a complaint. Train companies should usually give a full response within 20 working days. If you are still unhappy after its final response, or 40 working days have passed, take it to the Rail Ombudsman, which is free. See <a href="~/rejected-claim/">how to challenge a rejected claim</a>.</p></div>
{faq_more}"""
    body = f"""<p class="crumb"><a href="~/train-companies/">Train companies</a> › {name}</p>
<h1>{name} Delay Repay: how to claim for a late train</h1>
<p class="lead">{lead}</p>
{fb_pick(o)}
<p><a class="btn" href="~play:{'after-calc' if fb_pick_bands(o) else 'inline-top'}">Check my {short} train in FareBack</a></p>
<p class="muted small">Free on Google Play. FareBack checks your train against National Rail data and gets the claim ready; you send it to {short} yourself.</p>
{'<!--notice-->' if fb_pick_bands(o) else ''}
<div class="card" aria-labelledby="glance-h">
<h2 id="glance-h">{short} at a glance</h2>
<dl>
<dt>Scheme</dt><dd>{E(scheme)}: {E(scheme_txt)}</dd>
<dt>Claim window</dt><dd>{E(o['window'][0].upper() + o['window'][1:])}</dd>
<dt>Automatic claims</dt><dd>{E(auto[0]) + ', for some tickets' if auto else 'None: claim yourself'}</dd>
<dt>Account needed</dt><dd>{E(o['account'])}</dd>
<dt>Claim form</dt><dd><a href="{E(o['claim_url'])}" rel="noopener">{short} claim form</a>{claim2} · <a href="{E(o['info_url'])}" rel="noopener">{short}&#8217;s Delay Repay page</a></dd>
{speed_dt}
<dt>Complaints and appeals</dt><dd><a href="{E(o['complaints_url'])}" rel="noopener">{complaints_label}</a>{appeal_dd}</dd>
</dl>
<p class="muted small">Checked {ddmmyyyy(fb_ops()['checked'])} on {name}&#8217;s own pages (sources below). Rules can change: the claim form shows the current ones, and {short} makes the final decision.</p>
</div>
<p>{name} {'run' if ' and ' in o['name'] else 'runs'} {E(o['runs'])}. FareBack is an independent app, not affiliated with {name}.</p>

<h2 id="how-much">How much {short} pays</h2>
<p>The delay is measured at the station where your journey ends, against the timetable in force that day. The percentages are of the price you paid.</p>
<div class="table-wrap"><table>
<thead><tr><th>Arrival delay</th><th>Single ticket</th><th>{head_ret}</th></tr></thead>
<tbody>{rows}</tbody></table></div>
{bands_note}
{fb_example(o)}
<p class="muted small">More on the bands and how they compare: <a href="~/delay-repay/">Delay Repay explained</a>.</p>

{auto_html}

<h2 id="how-to-claim">How to claim from {short}, step by step</h2>
<ol>
<li><strong>Note the train you planned to catch</strong>, its scheduled arrival and the time you really arrived. Claims are for the train you intended to use, even if you caught a later one.</li>
<li><strong>Check the delay</strong> against the table above, at the station where your journey ended.</li>
<li><strong>Get your ticket evidence ready</strong> (list below).</li>
<li><strong>Open <a href="{E(o['claim_url'])}" rel="noopener">{short}&#8217;s claim form</a></strong>{claim2} and enter the journey, the delay and your ticket.</li>
<li><strong>Choose how to be paid</strong> and submit. Keep the claim reference.</li>
<li><strong>Watch for the answer.</strong> If it is refused or less than you expected, challenge it (see below).</li>
</ol>
<p><strong>Postal claims:</strong> {E(o['postal'])}</p>

<h2 id="what-you-need">What you need</h2>
<ul>{ev}</ul>
<p><strong>How {short} pays:</strong> {E(o['payout'])}</p>
{commuter}

<h2 id="season-tickets">Season tickets on {short}</h2>
<p>{E(o['season'])}</p>
{fb_season_example(o)}
<p>More on <a href="~/season-tickets/">season ticket Delay Repay</a> and <a href="~/strikes/">strike days</a>.</p>

<h2 id="rejected">Why {short} claims get rejected</h2>
<ul>{rej}</ul>
{fb_appeal_block(o)}
<p><strong>What to answer, by reason:</strong> <a href="~/rejected-claim/train-on-time/">&#8220;the train was on time&#8221;</a> · <a href="~/rejected-claim/no-proof-of-ticket/">no proof of ticket</a> · <a href="~/rejected-claim/out-of-time/">out of time</a> · <a href="~/rejected-claim/underpaid/">underpaid</a> · <a href="~/rejected-claim/#why">every other reason</a>. Not sent yet? <a href="~/check-before-you-claim/">Check your claim before you send it</a>.</p>
<!--v12-->
<p><a class="btn play" href="~play:inline-rejected">Answer {short}&#8217;s reason in FareBack</a></p>
<!--/v12-->
<p>If you think the decision is wrong, ask {short} to review it with your evidence (<a href="{E(o['complaints_url'])}" rel="noopener">{complaints_label}</a>). Then follow <a href="~/rejected-claim/">our step-by-step challenge guide</a> (with a letter you can copy) and, if needed, the <a href="~/rail-ombudsman/">Rail Ombudsman</a>.</p>

{notes_html}

<h2 id="fareback">How FareBack helps with {short} claims</h2>
<ul>
<li>Add a journey and FareBack checks your exact {short} train with live National Rail data once it is due.</li>
<li>It applies {short}&#8217;s threshold and bands and shows an estimate, such as &#8220;about £6.20&#8221;. {short} makes the final decision.</li>
<li>Your Claim Pack has every detail the form asks for, with copy buttons, your ticket photo and a link to {short}&#8217;s claim page. You submit it yourself in about a minute.</li>
<li>Each result shows its evidence: the data source, when it was checked, the train&#8217;s identity and planned against actual times, and you can save a Delay evidence PDF.</li>
<li>Every claim gets a dated record. If {short} rejects, underpays or ignores it, FareBack writes your challenge letter citing the National Rail Conditions of Travel and reminds you when a reply is due and when you can go to the Rail Ombudsman.</li>
</ul>
<p><a class="btn play" href="~play:inline-fareback">Get it on Google Play</a></p>

{faq}

<section class="card" aria-labelledby="sources-h">
<h2 id="sources-h">Where these facts come from</h2>
<p class="muted">Read on {ddmmyyyy(fb_ops()['checked'])}:</p>
<ul class="plain">{srcs}
<li><a href="https://www.nationalrail.co.uk/NRCoT" rel="noopener">National Rail Conditions of Travel</a> <span class="muted">(edition from 30/07/2026)</span></li></ul>
<p class="muted small">{name} sets its own rules and makes the final decision on every claim. This page is general information, not legal advice.</p>
</section>

{fb_route_links_for(o)}
<h2 id="related">Other delays and tickets on {short}</h2>
<ul class="links"><li><a href="~/delay-repay-calculator/">Delay Repay calculator<span>What any delay is worth, season tickets too</span></a></li>
<li><a href="~/cancelled-trains/">Train cancelled<span>Refund or Delay Repay, and which to ask for</span></a></li>
<li><a href="~/split-tickets/">Split tickets<span>Yes, you can claim: the delay counts at your destination</span></a></li>
<li><a href="~/missed-connections/">Missed connection<span>The delay counts at your final destination</span></a></li>
<li><a href="~/prove-train-was-late/">Prove your train was late<span>The evidence a claim or an appeal needs</span></a></li></ul>
<h2 id="more">Other train companies</h2>
<ul class="links"><li><a href="~/train-companies/{prev['slug']}/">{E(prev['name'])}<span>{E(fb_scheme(prev)[1])}</span></a></li>
<li><a href="~/train-companies/{nxt['slug']}/">{E(nxt['name'])}<span>{E(fb_scheme(nxt)[1])}</span></a></li>
<li><a href="~/train-companies/">All {len(fb_ops()['operators'])} train companies<span>Thresholds, deadlines and claim links</span></a></li></ul>
<!--cta-->"""
    meta = {"title": fb_operator_title(o),
            "description": fb_operator_desc(o),
            "nav": "operators", "updated": max(fb_ops()["checked"], FB_OP_PAGE_UPDATED),
            "pitch": f"Train late on {o['short']}? FareBack checks your journey against National Rail data and gets your {o['short']} claim ready. Free to use.",
            "sticky": "Free · checks your trains"}
    return body, meta



FB_TITLES = {   # CTR fix 04/12/2026 (GSC: 100 to 240 impressions per company page, almost no clicks); the rest use the template
    # 06/12/2026 (GSC 28 days to 04/12: the searches name "Northern Rail", "TfW", the claim form, refunds and complaints)
    "TP": "TransPennine (TPE) Delay Repay, Refunds and Complaints",
    "NT": "Northern Rail Delay Repay: Claim Form, Amounts From 15 Mins",
    "VT": "Avanti West Coast Delay Repay: Claim Form, Amounts, Appeals",
    "GW": "GWR Delay Repay Calculator: Amounts and How to Claim",
    "AW": "TfW Delay Repay: Transport for Wales Compensation Amounts",
    "LE": "Greater Anglia Delay Repay: Claim Form, Amounts From 15 Mins",
    "LM": "LNR & WMR Delay Repay: How to Claim From 15 Minutes Late",
    "GC": "Grand Central Delay Repay: Compensation From 60 Minutes Late",
    "HX": "Heathrow Express Delay Repay: 25% Back From 30 Minutes Late",
    "ME": "Merseyrail Delay Repay: Full Fare Back After 30 Minutes",
    "EM": "EMR Delay Repay: East Midlands Railway, From 15 Mins Late",
    # 08/12/2026 (GSC 28 days to 06/12: "southern rail delay repay" 10 at 29, "southern railway delay repay" 7 at 27)
    "SN": "Southern Rail Delay Repay: How to Claim From 15 Minutes Late",
}

FB_OP_PAGE_UPDATED = "2027-01-01"   # last change to the company page template (sitemap lastmod); facts keep their own checked date

FB_DESC_HOOK = {   # one query-led sentence per company where GSC shows a specific search (04/12/2026)
    "TP": "TransPennine complaints and appeals covered.",
    "LM": "LNR has its own claim form.",
    "VT": "Claim form link and appeals.",   # 06/12: "avanti claim form", "avanti claims portal"
}
FB_DESC_NAME = {"LM": "LNR & WMR", "NT": "Northern Rail", "AW": "TfW (Transport for Wales)", "LE": "Greater Anglia (GA)",
                "SN": "Southern Rail"}   # GSC: the names people type
FB_LEAD_NAME = {"NT": "Northern (often called Northern Rail)", "LE": "Greater Anglia (GA)",   # 06/12/2026, same reason
                # 08/12/2026: "lnwr delay repay" 15 at 56, "emt delay repay" 13 at 29, "southern rail delay repay" 10 at 29
                "LM": "West Midlands Railway and London Northwestern Railway (WMR and LNR, sometimes written LNWR)",
                "EM": "East Midlands Railway (EMR, which took over from East Midlands Trains, EMT)",
                "SN": "Southern (often called Southern Rail)"}


def fb_lead_name(o):
    """'TransPennine Express (TPE)': the short name the searcher types, added when the full name does not contain it."""
    if o["code"] in FB_LEAD_NAME:
        return FB_LEAD_NAME[o["code"]]
    return o["name"] if o["short"] in o["name"] else f"{o['name']} ({o['short']})"


def fb_pay_range(o):
    """'25% to 100% of the fare' from the company's own single-ticket bands."""
    pcts = [p for p in (fb_pct(b[1]) for b in o["bands"]) if p is not None]
    lo, hi = min(pcts), max(pcts)
    if lo == hi == 1:
        return "the full fare back"
    return f"{lo * 100:.0f}% to {hi * 100:.0f}% of the fare"


def fb_operator_title(o):
    if o["code"] in FB_TITLES:
        return FB_TITLES[o["code"]]
    n = o["scheme"][2:]
    for t in (f"{o['name']} Delay Repay: How to Claim From {n} Minutes Late",
              f"{o['name']} Delay Repay: Claim From {n} Minutes Late",
              f"{o['short']} Delay Repay: How to Claim From {n} Minutes Late"):
        if len(t) <= 60:
            return t
    return f"{o['short']} Delay Repay: Claim From {n} Minutes Late"


def fb_fit(cands, n=158):
    """First candidate that fits a meta description (no cut words); else the last one trimmed at a word."""
    for c in cands:
        if len(c) <= n:
            return c
    return cands[-1][:n - 1].rsplit(" ", 1)[0].rstrip(",;:") + "."


def fb_join(names):
    """'A and B'; 'A, B and C'; with an Oxford comma when a name has its own 'and' (WMR and LNR)."""
    if len(names) == 1:
        return names[0]
    if len(names) == 2 and any(" and " in n for n in names):
        return " plus ".join(names)
    return ", ".join(names[:-1]) + (", and " if any(" and " in n for n in names) else " and ") + names[-1]


def fb_operator_desc(o):
    """A unique, complete meta description per company (CTR fix 04/12/2026: how much, from when, the deadline, where to
    claim and the free check; 140 to 158 characters, no cut words)."""
    when = f"for delays of {o['start']}" if o["scheme"] == "own" else f"from {o['scheme'][2:]} minutes late"
    claim = "Claim online within 28 days." if o["window"].startswith(("within 28 days", "up to 28 days")) else "Claim online as soon as you can."
    auto = [f"{o['auto'][0]} covers some tickets. "] if o.get("auto") else []
    if fb_pick_bands(o):   # 01/01/2027: Google's AI summary already gives the percentages; the picker is what only the page has
        claim = "Pick your fare and delay, see the amount."
    tails = ["How to claim, amounts and a free FareBack check.", "Steps and a free FareBack check.", "Free FareBack check."]
    names = list(dict.fromkeys(([FB_DESC_NAME[o["code"]]] if o["code"] in FB_DESC_NAME else []) + [fb_lead_name(o), o["name"], o["short"]]))
    # a searched-for hook (FB_DESC_HOOK) beats the full name; the full name beats the automatic-scheme line
    order = ([(nm, FB_DESC_HOOK[o["code"]] + " ") for nm in names] if o["code"] in FB_DESC_HOOK else []) + \
            [(nm, h) for nm in names for h in auto + [""]]
    cands = [f"{nm} Delay Repay: {fb_pay_range(o)} {when}. {claim} {h}{t}" for nm, h in order for t in tails]
    for c in cands:
        if 140 <= len(c) <= 158:
            return c
    return fb_fit([c for c in cands if len(c) <= 158] or cands)


def fb_pct(p):
    return float(p.rstrip("%").split("%")[0]) / 100 if p[0].isdigit() else None


FB_PICK_FARES = [5, 8, 10, 12, 15, 20, 25, 30, 35, 40, 50, 60, 70, 80, 100, 120, 150, 200]


def fb_pick_bands(o):
    """(short label, single share, return share or None) per band of the company, or [] when its scheme is not a share of the fare."""
    if o["scheme"] == "own" and o["code"] != "GC":
        return []   # Heathrow Express and Merseyrail: part-fare rules, their own table says it
    out = []
    for band, s_pct, r_pct in o["bands"]:
        label = re.sub(r"(\d+) to (\d+) minutes", r"\1 to \2 min", band).replace(" minutes or more", "+ min")
        # Grand Central pays a share of the delayed part of a return, which the fare alone does not give: singles only
        out.append((label, fb_pct(s_pct), None if o["code"] == "GC" else fb_pct(r_pct)))
    return out


def fb_pick(o):
    """The fare picker at the top of a company page (01/01/2027): ticket, delay and fare in, the amount out. No script (the CSP
    forbids them): radio buttons and a list, CSS :has() hides what was not chosen. Without :has() the whole tables show."""
    bands = fb_pick_bands(o)
    if not bands:
        return ""
    short = E(o["short"])
    fields, tables = fb_pick_parts(o, bands, f"what {short} pays back")
    return (f'<section class="card pick" aria-labelledby="calculator"><h2 id="calculator">{short} {"compensation" if o["scheme"] == "own" else "Delay Repay"} calculator</h2>\n'
            f'{fields}\n'
            f'<div class="table-wrap">{tables}</div>\n'
            f'<p class="muted small">Fare not in the list? Twice the fare pays twice the amount. {short} makes the final decision.</p></section>')


def fb_pick_parts(o, bands, caption):
    """The choices (ticket, delay, fare) and the tables of a picker."""
    kinds = [("s", "Single", 1)] + ([("r", "Return, one way late", 2)] if bands[0][2] is not None else [])
    tickets = "".join(f'<label><input type="radio" name="pk-t" class="pk-{k}"{" checked" if k == "s" else ""}> {t}</label>' for k, t, _ in kinds)
    first = next((n for n, b in enumerate(bands) if b[0].startswith("30")), 0)
    delays = "".join(f'<label><input type="radio" name="pk-d" class="pk-d{n + 1}"{" checked" if n == first else ""}> {b[0]}</label>'
                     for n, b in enumerate(bands))
    fares = '<option class="pk-all">All fares</option>' + "".join(
        f'<option class="pk-f{n + 1}"{" selected" if f == 20 else ""}>{fb_money(float(f))}</option>' for n, f in enumerate(FB_PICK_FARES))
    tables = ""
    for k, t, col in kinds:
        head = "".join(f"<th>{b[0]}</th>" for b in bands)
        rows = "".join(f'<tr class="pk-r{n + 1}"><td>{fb_money(float(f))}</td>' + "".join(f"<td>{fb_pence(f * b[col])}</td>" for b in bands) + "</tr>"
                       for n, f in enumerate(FB_PICK_FARES))
        tables += (f'<table class="pk-tab pk-tab-{k}"><caption>{t}: {caption}</caption>'
                   f"<thead><tr><th>You paid</th>{head}</tr></thead><tbody>{rows}</tbody></table>")
    kind_set = f'<fieldset><legend>Ticket</legend>{tickets}</fieldset>' if len(kinds) > 1 else ""
    return (f'{kind_set}<fieldset><legend>How late you arrived</legend>{delays}</fieldset>'
            f'<p class="pk-fare"><label for="pk-fare">What you paid</label> <select id="pk-fare">{fares}</select></p>'), tables


def fb_pick_any():
    """The picker of /delay-repay-calculator/ (02/01/2027), for any company: one more choice, paid from 15 or from 30 minutes.
    The two groups share their bands, so the choice only decides whether 15 to 29 minutes pays."""
    by = {sch: [o for o in fb_ops()["operators"] if o["scheme"] == sch] for sch in ("DR15", "DR30", "own")}
    first = by["DR15"][0]
    bands = first["bands"]
    short_bands = [["30 to 59 minutes", "50%", "25%"], ["60 minutes or more", "100%", "50%"]]
    no120 = [o for o in by["DR30"] if o["bands"] == short_bands]
    if any(o["bands"] != bands for o in by["DR15"]) or any(o["bands"] != bands[1:] for o in by["DR30"] if o not in no120):
        raise SystemExit("fareback: a company's bands differ from its group, so the picker of /delay-repay-calculator/ would be wrong for it")

    def links(ops):
        return fb_join([f'<a href="~/train-companies/{o["slug"]}/">{E(o["short"])}</a>' for o in ops])
    fields, tables = fb_pick_parts(first, fb_pick_bands(first), "estimate of what you get back")
    return (f'<section class="card pick" id="calculator" aria-label="Delay Repay calculator">\n'
            f'<fieldset aria-describedby="pk-who"><legend>Your train company pays</legend>'
            f'<label><input type="radio" name="pk-c" class="pk-15" checked> From 15 min</label>'
            f'<label><input type="radio" name="pk-c" class="pk-30"> From 30 min</label></fieldset>\n'
            f'<p class="muted small" id="pk-who">From 30: {", ".join(E(o["short"]) for o in by["DR30"])}. <a href="#which">Most others: 15</a>.</p>\n'
            f'{fields}\n'
            f'<div class="table-wrap">{tables}</div>\n'
            f'<p class="pk-none"><strong>Nothing due.</strong> Companies that pay from 30 minutes (DR30) pay nothing for a delay of 15 to 29 minutes.</p>\n'
            f'<p class="muted small">An estimate: your train company decides. Other fare? Twice the fare pays twice the amount. '
            f'<a href="#season">Season ticket? See the season tables</a>.</p>\n'
            f'<p class="muted small">{links(no120)} have no 120-minute band: a return stops at 50%. {links(by["own"])} have their own schemes.</p></section>')


def fb_pick_any_css():
    """What fb_pick_any() needs on top of pick.css (assets/pick-any.css, that page only)."""
    return "\n".join([
        ".pick{padding-top:12px;margin-top:12px}.pick .small{font-size:.8125rem;line-height:1.4}",
        "#pk-who{margin:-6px 0 8px;max-width:none}#pk-who a{white-space:nowrap}.pick fieldset{margin-bottom:8px}.pick legend{margin-bottom:4px}",
        ".pk-none{margin:0 0 12px}",
        "@supports selector(:has(*)){.pk-none{display:none}}",
        ".pick:has(.pk-30:checked):has(.pk-d1:checked) .pk-tab{display:none}",
        ".pick:has(.pk-30:checked):has(.pk-d1:checked) .pk-none{display:block}",
        ".pk-none strong{display:block;font-size:1.75rem;line-height:1.2;color:var(--accent)}"]) + "\n"


def fb_pick_css():
    """Rules of fb_pick(): only what was chosen stays. One file for all companies (assets/pick.css)."""
    css = [".pick fieldset{border:0;margin:0 0 12px;padding:0;display:grid;grid-template-columns:1fr 1fr;gap:8px}",
           ".pick legend,.pk-fare label{font-weight:700;padding:0;margin:0 0 6px}",
           ".pick fieldset label{display:inline-flex;align-items:center;gap:8px;min-height:44px;padding:0 10px;border:1.5px solid var(--line);border-radius:12px;background:var(--bg);font-size:.9375rem;line-height:1.2;font-weight:600;cursor:pointer}",
           ".pick fieldset label:has(:checked){border-color:var(--accent);background:var(--chip)}",
           ".pick input{accent-color:var(--accent);width:18px;height:18px;margin:0}",
           ".pick label:focus-within,.pick select:focus-visible{outline:3px solid var(--accent);outline-offset:2px}",
           ".pk-fare{display:flex;align-items:center;gap:12px;margin:0 0 12px}.pk-fare label{margin:0}",
           ".pick select{font:inherit;font-weight:600;min-height:44px;padding:0 12px;border:1.5px solid var(--line);border-radius:12px;background:var(--bg);color:var(--fg)}",
           ".pick caption{text-align:left;font-weight:700;padding:0 0 4px}.pick td:not(:first-child){font-weight:700}",
           ".pick:has(.pk-s:checked) .pk-tab-r,.pick:has(.pk-r:checked) .pk-tab-s{display:none}"]
    for n in range(1, 5):
        css.append(f".pick:has(.pk-d{n}:checked) .pk-tab :is(th,td):not(:first-child):not(:nth-child({n + 1})){{display:none}}")
    for n in range(1, len(FB_PICK_FARES) + 1):
        css.append(f".pick:has(.pk-f{n}:checked) tbody tr:not(.pk-r{n}){{display:none}}")
    css.append(".pick:not(:has(.pk-all:checked)) td:not(:first-child){font-size:1.75rem;line-height:1.2;color:var(--accent)}")
    return "\n".join(css) + "\n"


_FB_ROUTES = None


def fb_routes():
    global _FB_ROUTES
    if _FB_ROUTES is None:
        _FB_ROUTES = json.load(open(os.path.join(ROOT, "src", "fareback", "routes.json"), encoding="utf-8"))
    return _FB_ROUTES


def fb_route_name(rt):
    return f"{rt['a']} to {rt['b']}"


def fb_route_links_for(o):
    rts = [rt for rt in fb_routes()["routes"] if o["slug"] in rt["ops"]]
    if not rts:
        return ""
    items = "".join(f'<li><a href="~/routes/{rt["slug"]}/">{E(fb_route_name(rt))} Delay Repay'
                    f'<span>{E(rt["terminals"])}</span></a></li>' for rt in rts)
    return f'<h2 id="commutes">Popular {E(o["short"])} commutes</h2>\n<ul class="links">{items}</ul>'


def fb_route_list():
    items = []
    for rt in fb_routes()["routes"]:
        names = ", ".join(fb_op(s)["short"] for s in rt["ops"])
        items.append(f'<li><a href="~/routes/{rt["slug"]}/">{E(fb_route_name(rt))}<span>{E(names)}</span></a></li>')
    return '<ul class="links">' + "".join(items) + "</ul>"


def fb_op(slug):
    return {o["slug"]: o for o in fb_ops()["operators"]}[slug]


def fb_route_page(cfg, rt, others):
    ops = [fb_op(s) for s in rt["ops"]]
    a, b = E(rt["a"]), E(rt["b"])
    names = [o["short"] for o in ops]
    who = fb_join(names)
    schemes = {o["scheme"] for o in ops}
    pays = ("pays Delay Repay from 15 minutes late (DR15)" if len(ops) == 1 else
            ("both" if len(ops) == 2 else "all") + " pay Delay Repay from 15 minutes late (DR15)") \
        if schemes == {"DR15"} else "pay Delay Repay"
    pay_short = "pay from 15 minutes late" if schemes == {"DR15"} else "pay Delay Repay"
    op_items = []
    for o in ops:
        auto = f" {E(o['auto'][0])} for some tickets." if o.get("auto") else " No automatic claims: you claim each delay."
        op_items.append(f'<li><strong><a href="~/train-companies/{o["slug"]}/">{E(o["name"])}</a></strong>: {E(fb_scheme(o)[1])}; '
                        f'claim {E(o["window"].split(",")[0].split(" (")[0])}.{auto} '
                        f'<a href="{E(o["claim_url"])}" rel="noopener">{E(o["short"])} claim form</a>.</li>')
    notes = "".join(f"<p>{E(n)}</p>" for n in rt["notes"])
    other = "".join(f'<li><a href="~/routes/{x["slug"]}/">{E(fb_route_name(x))}<span>{E(", ".join(fb_op(s)["short"] for s in x["ops"]))}</span></a></li>'
                    for x in others)
    srcs = "".join(f'<li><a href="{E(o["info_url"])}" rel="noopener">Delay Repay</a> <span class="muted">({E(o["name"])}, read 28/11/2026)</span></li>' for o in ops)
    b_title = "London" if rt["b"].startswith("London") else rt["b"]
    appeal_links = "Appeal guides: " + ", ".join(
        f'<a href="{fb_appeal_url(o) if o["appeal"].get("page") else "~/train-companies/" + o["slug"] + "/#appeal"}">{E(o["short"])} claim rejected</a>' for o in ops)
    body = f"""<p class="crumb"><a href="~/routes/">Commuter routes</a> › {a} to {b}</p>
<h1>{a} to {b} Delay Repay: what a late train pays and how to claim</h1>
<p class="lead">Direct trains from {a} to {b} are run by {E(who)}, which {pays}. Here is who to claim from, what a delay is worth on a single or a season ticket, and how FareBack checks your commute every travel day.</p>
<p><a class="btn" href="~play:inline-top">Check my {a} commute in FareBack</a></p>

<div class="card">
<h2 id="who">Who runs {a} to {b}</h2>
<ul>{"".join(op_items)}</ul>
<p><strong>Stations:</strong> {E(rt['terminals'])}.</p>
{notes}
<p class="muted small">Operators from the National Rail journey planner (timetable for 02/12/2026), checked {ddmmyyyy(fb_routes()['checked'])}; claim rules checked on each company&#8217;s own pages. The departure board and your ticket show which company ran your train.</p>
</div>

<h2 id="how-much">What a late {a} to {b} train pays</h2>
<p>The delay is measured at the station where your journey ends, against the timetable in force that day, for the train you planned to catch.</p>
<div class="table-wrap"><table>
<thead><tr><th>Arrival delay</th><th>Single</th><th>Return, one way late</th></tr></thead>
<tbody>
<tr><td>15 to 29 minutes</td><td>25%</td><td>12.5%</td></tr>
<tr><td>30 to 59 minutes</td><td>50%</td><td>25%</td></tr>
<tr><td>60 to 119 minutes</td><td>100%</td><td>50%</td></tr>
<tr><td>120 minutes or more</td><td>100%</td><td>100%</td></tr>
</tbody></table></div>
<p><strong>Example.</strong> A £20.00 single that reaches {b} 22 minutes late pays £5.00; 41 minutes late pays £10.00; an hour late pays the full £20.00.</p>

<h2 id="season">On a season ticket</h2>
<p>Commuters on this route mostly travel on seasons. Each journey is valued at the season price divided by a set number (464 for an annual season, 40 for a monthly, 10 for a weekly, 16 for a Flexi Season on most of these companies), then the same percentages apply. Without quoting a fare, this is what each delay is worth:</p>
<div class="table-wrap"><table>
<thead><tr><th>Arrival delay</th><th>Per £1,000 of an annual season</th><th>Per £100 of a monthly season</th></tr></thead>
<tbody>
<tr><td>15 to 29 minutes</td><td>£0.54</td><td>£0.63</td></tr>
<tr><td>30 to 59 minutes</td><td>£1.08</td><td>£1.25</td></tr>
<tr><td>60 to 119 minutes</td><td>£2.16</td><td>£2.50</td></tr>
</tbody></table></div>
<p><strong>Example.</strong> If your annual season costs £4,000, a 20-minute delay is worth 4 × £0.54, about £2.16, and a 35-minute delay about £4.31. Delayed twice a week, that is around 90 claims a year. For 120 minutes or more, companies pay one or two journeys&#8217; value, up to one day&#8217;s travel: see each company&#8217;s guide. More in <a href="~/season-tickets/">season ticket Delay Repay</a>.</p>

<!--appcta
title: Your {a} commute, checked every travel day
text: Save your {a} to {b} trains once. FareBack Pro checks them every travel day against National Rail data, does the season ticket maths with {E(who)}&#8217;s rules and looks back 28 days for delays you can still claim. A single 20-minute delay on a £10 journey pays £2.50{FB_PRO_PAYS}
pos: inline-commuter
-->

<h2 id="claim">How to claim for a delayed {a} to {b} train</h2>
<ol>
<li><strong>Find the company</strong> that ran the train you planned to catch (above, or on the departure board).</li>
<li><strong>Note the planned train and your real arrival time</strong> at your destination.</li>
<li><strong>Open that company&#8217;s claim form</strong> (links above) with your ticket or smartcard number ready.</li>
<li><strong>Claim within the deadline</strong>, usually 28 days, and keep the claim reference.</li>
</ol>
<p>Claim from the train company, not the website or app that sold the ticket. If your journey used more than one company, any of them must pass the claim to the one responsible (National Rail Conditions of Travel 32.1). Claim once, not from each company. Refused or underpaid? {appeal_links}, or <a href="~/rejected-claim/">every reason and what to answer</a>.</p>

<h2 id="faq">{a} to {b} Delay Repay questions</h2>
<h3 class="faq-q">Who do I claim Delay Repay from for {a} to {b}?</h3>
<div class="faq-a"><p>From the company that ran the train you planned to catch: {E(who)} on this route. Each has its own claim form, linked on this page.</p></div>
<h3 class="faq-q">How late does my {a} to {b} train need to be?</h3>
<div class="faq-a"><p>{"15 minutes at your destination: every company running direct trains on this route is DR15." if schemes == {"DR15"} else "It depends on the company: see each company's guide."}</p></div>
<h3 class="faq-q">Can I claim on my season ticket?</h3>
<div class="faq-a"><p>Yes, for each delayed journey. On an annual season each 15 to 29-minute delay is worth about £0.54 for every £1,000 the season cost.</p></div>

<p><a class="btn play" href="~play:inline-fareback">Get it on Google Play</a></p>

<section class="card" aria-labelledby="sources-h">
<h2 id="sources-h">Where these facts come from</h2>
<ul class="plain">
<li><a href="https://www.nationalrail.co.uk/journey-planner/" rel="noopener">Journey planner</a> <span class="muted">(National Rail, timetable for 02/12/2026, read 29/11/2026)</span></li>
{srcs}
<li><a href="https://www.nationalrail.co.uk/NRCoT" rel="noopener">National Rail Conditions of Travel</a> <span class="muted">(edition from 30/07/2026)</span></li>
</ul>
<p class="muted small">Each train company sets its own rules and makes the final decision. General information, not legal advice. FareBack is not affiliated with any train company.</p>
</section>

<h2 id="more">Other commuter routes</h2>
<ul class="links">{other}<li><a href="~/routes/">All commuter routes<span>{len(fb_routes()['routes'])} routes on the often-late lines</span></a></li></ul>
<!--cta-->"""
    meta = {"title": f"{rt['a']} to {b_title} Delay Repay: How to Claim (2026)",
            "description": fb_fit([
                f"{rt['a']} to {rt['b']} Delay Repay: {who} {pay_short}. Who to claim from, what a delay is worth on a season ticket and how to claim.",
                f"{rt['a']} to {rt['b']} Delay Repay: {who} {pay_short}. Who to claim from and what a delay is worth on a season ticket.",
                f"{rt['a']} to {rt['b']} Delay Repay: {who} {pay_short}. Who to claim from and what a season ticket delay pays.",
                f"{rt['a']} to {rt['b']} Delay Repay: who to claim from ({who}) and what a season ticket delay pays."]),
            "nav": "commuters", "updated": fb_routes()["checked"],
            "pitch": f"Commute from {rt['a']}? FareBack checks your trains against National Rail data every travel day and gets each claim ready. Free to use.",
            "sticky": "Free · checks your trains"}
    return body, meta


def fb_auto_page():
    """/automatic-delay-repay/: every company's automatic or one-click scheme side by side, from operators.json
    (search intent "automatic delay repay", "which train companies pay delay repay automatically"; added 01/12/2026)."""
    ops = fb_ops()["operators"]
    checked = ddmmyyyy(fb_ops()["checked"])
    with_auto = [o for o in ops if o.get("auto")]
    without = [o for o in ops if not o.get("auto")]
    groups = []   # companies sharing one scheme (the four GTR companies) get one section
    for o in with_auto:
        for g in groups:
            if g[0] == tuple(o["auto"]):
                g[1].append(o)
                break
        else:
            groups.append((tuple(o["auto"]), [o]))
    rows = "".join(
        f'<tr><td><a href="~/train-companies/{o["slug"]}/#automatic">{E(o["name"])}</a></td>'
        f'<td>{E(o["auto"][0]) if o.get("auto") else "None: claim yourself"}</td><td>{E(fb_scheme(o)[1])}</td></tr>' for o in ops)
    sections = []
    for (aname, atext), gops in groups:
        names = fb_join([o["short"] for o in gops])
        links = " · ".join(f'<a href="~/train-companies/{o["slug"]}/">{E(o["short"])} Delay Repay guide</a> · '
                           f'<a href="{E(o["info_url"])}" rel="noopener">{E(o["short"])}&#8217;s own page</a>' for o in gops)
        sections.append(f'<h3 id="auto-{gops[0]["slug"]}">{E(names)}: {E(aname)}</h3>\n<p>{E(atext)}</p>\n<p class="muted small">{links}</p>')
    none_names = fb_join([f'<a href="~/train-companies/{o["slug"]}/">{E(o["short"])}</a>' for o in without])
    srcs = "".join(f'<li><a href="{E(o["info_url"])}" rel="noopener">Delay Repay</a> <span class="muted">({E(o["name"])})</span></li>' for o in ops)
    n, total = len(with_auto), len(ops)
    body = f"""<p class="crumb"><a href="~/delay-repay/">Delay Repay</a> › Automatic claims</p>
<h1>Automatic Delay Repay: which train companies claim for you</h1>
<p class="lead">{n} of the {total} train companies in Great Britain now offer an automatic, automated or one-click Delay Repay scheme. Each one covers only some tickets, usually Advance tickets bought on the company&#8217;s own website or app, or a smartcard you tap in and out with, and most still need you to confirm the claim from an email. Everything else, you claim by hand within the deadline.</p>
<p><a class="btn" href="~play:inline-top">Check my train in FareBack</a></p>
<p class="muted">Checked {checked} on each train company&#8217;s own pages (sources below). Schemes change: the company&#8217;s page shows the current rules, and the company makes the final decision.</p>

<h2 id="table">Every train company at a glance</h2>
<div class="table-wrap"><table>
<thead><tr><th>Train company</th><th>Automatic scheme</th><th>Delay Repay</th></tr></thead>
<tbody>{rows}</tbody></table></div>

<h2 id="not-covered">What automatic claims usually leave out</h2>
<ul>
<li><strong>Tickets from other retailers.</strong> Almost every scheme above is tied to tickets bought on the train company&#8217;s own website or app, or held on its own smartcard. Bought elsewhere? Expect to claim by hand, from the company whose train was late.</li>
<li><strong>Most season tickets.</strong> Seasons are covered only by some companies, and usually only on their smartcard: on the pages we read, South Western Railway (Touch), GWR (seasons bought on GWR.com on a GWR smartcard), Southeastern and the four GTR companies (Key), and c2c (its Smartcard). LNER&#8217;s scheme leaves seasons out, and Southeastern says paper seasons are not covered.</li>
<li><strong>Walk-up and flexible tickets.</strong> LNER covers only Advance eTickets bought direct; West Midlands Railway and London Northwestern Railway only Advance Singles bought through their account.</li>
<li><strong>Contactless and Oyster.</strong> c2c&#8217;s automatic scheme does not work for them.</li>
<li><strong>Cancelled trains.</strong> Northern&#8217;s automated scheme does not apply when the train is cancelled.</li>
<li><strong>Journeys on more than one ticket.</strong> The GTR scheme only works when the whole journey is on one Key ticket. Split tickets need a claim by hand: see <a href="~/split-tickets/">Delay Repay on split tickets</a>.</li>
<li><strong>Journeys before you opted in.</strong> Avanti West Coast and Lumo need you to opt in no later than the day of travel; it does not work backwards.</li>
</ul>
<p>{len(without)} companies have no automatic scheme on the pages we read, so you claim every delayed journey yourself: {none_names}.</p>

<!--appcta
title: The journeys automatic claims miss, checked for you
text: Save a journey or your whole commute, on any ticket and any train company in Great Britain. FareBack checks your exact train with live National Rail data once it is due, tells you when the company may pay automatically so you do not claim twice, and gets your Claim Pack ready when it will not.
pos: inline-auto
-->

<h2 id="schemes">How each automatic scheme works</h2>
{chr(10).join(sections)}

<h2 id="no-email">No automatic email? What to do</h2>
<ol>
<li><strong>Wait the time the company gives</strong>, usually 24 to 48 hours (South Western Railway says up to 3 days, TPE 2 to 3 days). Check your spam folder.</li>
<li><strong>Do not claim twice.</strong> On Southern, Thameslink, Great Northern and Gatwick Express a claim you make by hand cancels the automatic one, so check your email first.</li>
<li><strong>Then claim by hand</strong> on the company&#8217;s claim form. The 28-day deadline counts from the delayed journey, not from when you noticed the email did not come.</li>
<li><strong>Keep evidence</strong>: the train you planned to catch, when you arrived and your ticket. If the claim is refused, follow <a href="~/rejected-claim/">how to challenge a rejected claim</a>.</li>
</ol>

<h2 id="fareback">How FareBack fits alongside automatic claims</h2>
<ul>
<li>FareBack checks the trains you save, whatever ticket you hold and wherever you bought it, with live National Rail data once each train is due.</li>
<li>It applies your train company&#8217;s threshold and bands for all {total} companies, shows an estimate and tells you when the company may pay automatically.</li>
<li>When you need to claim by hand, your Claim Pack has every detail the form asks for, with copy buttons and a link to the right claim form. You submit it yourself in about a minute, and every penny goes to you.</li>
<li>The claims list shows the days left before each deadline. FareBack Pro checks your commute every travel day and looks back 28 days for delays you can still claim.</li>
</ul>
<p><a class="btn play" href="~play:inline-fareback">Get it on Google Play</a></p>

<h2 id="faq">Automatic Delay Repay questions</h2>
<h3 class="faq-q">Is Delay Repay automatic?</h3>
<div class="faq-a"><p>Only sometimes. {n} of {total} train companies offer an automatic or one-click scheme, each for some tickets only, and most send you an email to confirm the claim. For any other ticket you claim yourself, usually within 28 days.</p></div>
<h3 class="faq-q">Which train companies pay Delay Repay automatically?</h3>
<div class="faq-a"><p>On the pages we read on {checked}: {E(fb_join([o["short"] for o in with_auto]))}. The table above names each scheme and links to the company&#8217;s own rules.</p></div>
<h3 class="faq-q">Does automatic Delay Repay work with season tickets?</h3>
<div class="faq-a"><p>Only with some companies, and usually only on their smartcard: on the pages we read, South Western Railway, GWR, Southeastern, Southern, Thameslink, Great Northern, Gatwick Express and c2c. Paper seasons usually need a claim by hand for each delayed journey. See <a href="~/season-tickets/">season ticket Delay Repay</a> for what each journey is worth.</p></div>
<h3 class="faq-q">Does it work with tickets from Trainline or another website?</h3>
<div class="faq-a"><p>Almost every scheme we read covers only tickets bought on the train company&#8217;s own website or app, or held on its smartcard. With a ticket from another retailer, claim by hand from the train company whose train was late, not from the website that sold it.</p></div>
<h3 class="faq-q">I was opted in but got no email. Can I still claim?</h3>
<div class="faq-a"><p>Yes. Wait the time the company gives (usually 24 to 48 hours), then claim by hand within the deadline. On the GTR companies a manual claim cancels the automatic one, so make sure no email came first.</p></div>

<section class="card" aria-labelledby="sources-h">
<h2 id="sources-h">Where these facts come from</h2>
<p class="muted">Each train company&#8217;s own Delay Repay page, read on {checked}:</p>
<ul class="plain">{srcs}</ul>
<p class="muted small">Each train company sets its own rules and makes the final decision on every claim. General information, not legal advice. FareBack is not affiliated with any train company.</p>
</section>

<h2 id="more">More on Delay Repay</h2>
<ul class="links"><li><a href="~/delay-repay/">Delay Repay explained<span>Bands, amounts and the calculator tables</span></a></li>
<li><a href="~/train-companies/">All {total} train companies<span>Thresholds, deadlines and claim links</span></a></li>
<li><a href="~/season-tickets/">Season ticket Delay Repay<span>What each delayed journey is worth</span></a></li></ul>
<!--cta-->"""
    meta = {"title": "Automatic Delay Repay: Which Train Companies Pay It (2026)",
            "description": f"{n} of {total} train companies offer automatic or one-click Delay Repay, but only for some tickets. What each covers and when you still claim by hand.",
            "nav": "delay-repay", "updated": "2026-12-01",
            "pitch": "Automatic Delay Repay misses most tickets. FareBack checks the trains you save against National Rail data and gets each claim ready. Free to use.",
            "sticky": "Free · checks your trains"}
    return body, meta


# ---------- FareBack: data tables for the guides of 08/12/2026 (owner: the site gets the most effort) ----------
# /delay-repay-calculator/, /delay-repay-15-minutes/, /how-long-does-delay-repay-take/ and /season-tickets/ use these
# placeholders; every figure comes from src/fareback/operators.json or is plain arithmetic on the published bands.

def fb_pence(x):
    """Money rounded half up to the penny (12.5% of £5 is £0.63), never banker's rounding."""
    from decimal import Decimal, ROUND_HALF_UP
    d = Decimal(str(x)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return f"£{d:,.2f}"


def fb_lookup(prices, divisor, cols, label):
    """Static lookup table: one row per price, the journey value (price / divisor) and each band's share of it."""
    head = f"<th>{E(label)}</th>" + ("<th>One journey</th>" if divisor != 1 else "") + "".join(f"<th>{E(c)}</th>" for c, _ in cols)
    rows = []
    for p in prices:
        per = p / divisor
        cells = (f"<td>{fb_pence(per)}</td>" if divisor != 1 else "") + "".join(f"<td>{fb_pence(per * pct)}</td>" for _, pct in cols)
        rows.append(f"<tr><td>{fb_money(float(p))}</td>{cells}</tr>")
    return f'<div class="table-wrap"><table><thead><tr>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'


FB_CALC = {
    "single": lambda: fb_lookup([2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 14, 15, 16, 18, 20, 22, 25, 28, 30, 35, 40, 45, 50, 60, 70, 80,
                                 90, 100, 120, 150, 200], 1,
                                [("15 to 29 min (25%)", 0.25), ("30 to 59 min (50%)", 0.5), ("60 min or more (100%)", 1.0)], "Single fare"),
    "return": lambda: fb_lookup([5, 8, 10, 12, 15, 20, 25, 30, 40, 50, 60, 80, 100, 120, 150, 200, 250, 300], 1,
                                [("One way 15 to 29 min (12.5%)", 0.125), ("One way 30 to 59 min (25%)", 0.25),
                                 ("One way 60 to 119 min (50%)", 0.5), ("120 min or more (100%)", 1.0)], "Return fare"),
    "annual": lambda: fb_lookup([1000, 1500, 2000, 2500, 3000, 3500, 4000, 4500, 5000, 5500, 6000, 7000, 8000, 9000, 10000], 464,
                                [("15 to 29 min", 0.25), ("30 to 59 min", 0.5), ("60 to 119 min", 1.0)], "Annual season"),
    "monthly": lambda: fb_lookup([60, 80, 100, 150, 200, 250, 300, 350, 400, 450, 500, 600, 700, 800], 40,
                                 [("15 to 29 min", 0.25), ("30 to 59 min", 0.5), ("60 to 119 min", 1.0)], "Monthly season"),
    "weekly": lambda: fb_lookup([20, 30, 40, 50, 60, 80, 100, 120, 150, 200], 10,
                                [("15 to 29 min", 0.25), ("30 to 59 min", 0.5), ("60 to 119 min", 1.0)], "Weekly season"),
    "flexi": lambda: fb_lookup([80, 100, 120, 150, 180, 200, 250, 300], 16,
                               [("15 to 29 min", 0.25), ("30 to 59 min", 0.5), ("60 to 119 min", 1.0)], "Flexi Season (8 days in 28)"),
}


def fb_from(o):
    return f"{o['scheme'][2:]} minutes late ({o['scheme']})" if o["scheme"] != "own" else f"its own scheme: {o['start']}"


def fb_threshold_table():
    """Every company's starting point and single-ticket bands (search intent "delay repay 15 minutes")."""
    rows = "".join(
        f'<tr><td><a href="~/train-companies/{o["slug"]}/">{E(o["name"])}</a></td><td>{E(fb_from(o))}</td>'
        f'<td>{"; ".join(E(b) + ": " + E(sp) for b, sp, _ in o["bands"])}</td></tr>' for o in fb_ops()["operators"])
    return ('<div class="table-wrap"><table><thead><tr><th>Train company</th><th>Pays from</th><th>Single ticket, by delay at your destination</th>'
            f'</tr></thead><tbody>{rows}</tbody></table></div>')


def fb_threshold_names(scheme):
    """Linked short names; "WMR and LNR" becomes two names so the list needs no Oxford comma."""
    names = []
    for o in fb_ops()["operators"]:
        if o["scheme"] == scheme:
            names += [f'<a href="~/train-companies/{o["slug"]}/">{E(n)}</a>' for n in o["short"].split(" and ")]
    return fb_join(names)


def fb_reply_table():
    """ORR's share of claims closed within 20 working days per company, and what the company says about reply times."""
    rows = []
    for o in fb_ops()["operators"]:
        f = o.get("appeal", {}).get("orr_fy")
        orr = f"{f['within20']}%" + (f" <span class=\"muted small\">({E(f['name'])})</span>" if f["name"] not in (o["name"], o["short"]) else "") if f else "Not published"
        rows.append(f'<tr><td><a href="~/train-companies/{o["slug"]}/">{E(o["name"])}</a></td><td>{orr}</td>'
                    f'<td>{E(o.get("appeal", {}).get("response", ""))}</td></tr>')
    return ('<div class="table-wrap"><table><thead><tr><th>Train company</th><th>Claims closed within 20 working days (ORR, 2025 to 2026)</th>'
            f'<th>What the company says about reply times</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>')


def fb_season_table():
    """What each company publishes about season tickets (its own wording, read on its pages)."""
    rows = "".join(
        f'<tr><td><a href="~/train-companies/{o["slug"]}/#season-tickets">{E(o["name"])}</a></td><td>{E(fb_from(o))}</td>'
        f'<td>{E(o.get("season", "Not published on the pages we read."))}</td></tr>' for o in fb_ops()["operators"])
    return ('<div class="table-wrap"><table><thead><tr><th>Train company</th><th>Pays from</th><th>Season tickets, as the company publishes it</th>'
            f'</tr></thead><tbody>{rows}</tbody></table></div>')


def fb_orr_gb():
    gb = fb_ops()["orr"]["gb"]
    return gb, round(100 * gb["approved"] / gb["closed"], 1)


def fareback_routes(cfg, out):
    rts = fb_routes()["routes"]
    crumbs = [("Commuter routes", f"https://{cfg['host']}/routes/")]
    for i, rt in enumerate(rts):
        others = [rts[(i + k) % len(rts)] for k in (1, 2, 3)]
        body, meta = fb_route_page(cfg, rt, others)
        path = f"routes/{rt['slug']}/"
        write(out, path, page("fareback", cfg, path, meta, body, crumbs))
    return len(rts)


def fb_version_gate(body):
    live12 = tuple(int(x) for x in FAREBACK_PLAY_VERSION.split(".")[:2]) >= (1, 2)
    keep, drop = ("v12", "v11") if live12 else ("v11", "v12")
    body = re.sub(rf"<!--{drop}-->.*?<!--/{drop}-->", "", body, flags=re.S)
    body = body.replace(f"<!--{keep}-->", "").replace(f"<!--/{keep}-->", "")
    # 1.3.0 train features (claim form filling, booking e-mail import): <!--v13-->…<!--/v13--> only from 1.3 on Play
    keep, drop = ("v13", "pre13") if fb_live13() else ("pre13", "v13")
    body = re.sub(rf"<!--{drop}-->.*?<!--/{drop}-->", "", body, flags=re.S)
    body = body.replace(f"<!--{keep}-->", "").replace(f"<!--/{keep}-->", "")
    keep, drop = ("coach", "nocoach") if FAREBACK_COACH_LIVE else ("nocoach", "coach")
    body = re.sub(rf"<!--{drop}-->.*?<!--/{drop}-->", "", body, flags=re.S)
    body = body.replace(f"<!--{keep}-->", "").replace(f"<!--/{keep}-->", "")
    keep, drop = ("flights", "noflights") if FAREBACK_FLIGHTS_LIVE else ("noflights", "flights")
    body = re.sub(rf"<!--{drop}-->.*?<!--/{drop}-->", "", body, flags=re.S)
    body = body.replace(f"<!--{keep}-->", "").replace(f"<!--/{keep}-->", "")
    keep, drop = ("london", "nolondon") if FAREBACK_LONDON_LIVE else ("nolondon", "london")
    body = re.sub(rf"<!--{drop}-->.*?<!--/{drop}-->", "", body, flags=re.S)
    body = body.replace(f"<!--{keep}-->", "").replace(f"<!--/{keep}-->", "")
    keep, drop = ("parking", "noparking") if FAREBACK_PARKING_LIVE else ("noparking", "parking")
    body = re.sub(rf"<!--{drop}-->.*?<!--/{drop}-->", "", body, flags=re.S)
    body = body.replace(f"<!--{keep}-->", "").replace(f"<!--/{keep}-->", "")
    keep, drop = ("yearly", "monthly") if FAREBACK_YEARLY_PRICE_LIVE else ("monthly", "yearly")
    body = re.sub(rf"<!--{drop}-->.*?<!--/{drop}-->", "", body, flags=re.S)
    return body.replace(f"<!--{keep}-->", "").replace(f"<!--/{keep}-->", "")


# ---------- FareBack: per train company appeal pages (operators.json `appeal`, checked 03/12/2026) ----------

def fb_num(n):
    return f"{n:,}"


def fb_orr_line(o):
    a = o["appeal"]
    f = a.get("orr_fy")
    if not f:
        return ""
    R = fb_ops()["orr"]
    pct = round(100 * f["approved"] / f["closed"], 1)
    gb = R["gb"]
    gbpct = round(100 * gb["approved"] / gb["closed"], 1)
    note = f" {E(a['orr_note'])}" if a.get("orr_note") else ""
    return (f"<p><strong>{E(o['short'])}&#8217;s own numbers.</strong> From April 2025 to March 2026, {E(f['name'])} closed "
            f"{fb_num(f['closed'])} delay compensation claims and approved {fb_num(f['approved'])} of them, about {pct}%, so roughly "
            f"{fb_num(f['closed'] - f['approved'])} were not approved; {f['within20']}% were closed within 20 working days. Across Great "
            f"Britain the share approved was {gbpct}%. Source: Office of Rail and Road, <a href=\"{E(R['page'])}\" rel=\"noopener\">"
            f"{E(R['table'])}</a>, published {R['published']}.{note}</p>")


def fb_appeal_url(o):
    return f"~/train-companies/{o['slug']}/rejected/"


def fb_appeal_block(o):
    a = o["appeal"]
    short = E(o["short"])
    if a.get("page"):
        return (f'<h3 id="appeal">Appealing a {short} decision</h3>\n<p>{E(a["how"])}</p>\n'
                f'<p><a href="{fb_appeal_url(o)}">{short} claim rejected? The full appeal guide</a>: {short}&#8217;s complaints contacts, '
                f'reply times, the reasons it gives and its claim figures.</p>')
    contacts = "".join(f"<li>{E(c)}</li>" for c in a["contact"])
    review = f" {E(a['review'])}" if a.get("review") else ""
    return (f'<h3 id="appeal">Appealing a {short} decision</h3>\n<p>{E(a["how"])}{review}</p>\n<ul>{contacts}</ul>\n'
            f'<p>{E(a["response"])} After a final response, or 40 working days, you can go to the <a href="~/rail-ombudsman/">Rail Ombudsman</a>.</p>\n'
            f'{fb_orr_line(o)}')


def fb_appeal_page(cfg, o):
    a = o["appeal"]
    name, short = E(o["name"]), E(o["short"])
    checked = ddmmyyyy(fb_ops()["appeals_checked"])
    limit = (f"{E(a['limit'][0].upper() + a['limit'][1:])}." if a.get("limit")
             else f"{short} publishes no time limit for appeals: appeal as soon as you get the decision.")
    reasons = ""
    if a.get("reasons"):
        items = "".join(f"<li>{E(r[0].upper() + r[1:])}</li>" for r in a["reasons"])
        reasons = (f'<h2 id="reasons">Why {short} turns down claims</h2>\n<p>{E(a.get("reasons_label") or short + " lists these reasons")}:</p>\n<ul>{items}</ul>\n'
                   f'<p>Check the reason in your decision email against this list. If it does not fit your journey, say why in your appeal.</p>')
    else:
        reasons = (f'<h2 id="reasons">Why {short} turns down claims</h2>\n<p>{short} does not publish a list of reasons on the pages we read; '
                   f'the decision email gives the reason for your claim. The usual ones are below.</p>')
    contacts = "".join(f"<li>{E(c)}</li>" for c in a["contact"])
    review = f"<p>{E(a['review'])}</p>" if a.get("review") else ""
    extra = "".join(f"<p>{E(x)}</p>" for x in a.get("extra", []))
    ombuds = f"<p>{E(a['ombudsman'])}</p>" if a.get("ombudsman") else ""
    ev = "".join(f"<li>{E(x)}</li>" for x in o["evidence"])
    srcs = "".join(f'<li><a href="{E(u)}" rel="noopener">{E(t)}</a> <span class="muted">({name}, read {checked})</span></li>' for t, u in a["sources"])
    R = fb_ops()["orr"]
    window = E(o["window"].split(",")[0].split(" (")[0])
    scheme_txt = E(fb_scheme(o)[1])
    body = f"""<p class="crumb"><a href="~/train-companies/">Train companies</a> › <a href="~/train-companies/{o['slug']}/">{name}</a> › Claim rejected</p>
<h1>{name} Delay Repay claim rejected? How to appeal</h1>
<p class="lead">If {short} turns down or underpays your claim, you can ask it to look again, then complain, then go to the Rail Ombudsman. Here is {short}&#8217;s own appeal route, its contacts and reply times, the reasons it gives for refusing claims, and its claim figures. Checked on {short}&#8217;s own pages on {checked}.</p>
<p><a class="btn" href="~play:inline-top">Answer {short}&#8217;s reason in FareBack</a></p>

<div class="card">
<h2 id="glance">{short} appeals at a glance</h2>
<dl>
<dt>Appeal</dt><dd>{E(a['how'])}</dd>
<dt>Time limit</dt><dd>{limit}</dd>
<dt>Complaints</dt><dd><a href="{E(a['complaints_url'])}" rel="noopener">{short} complaints</a></dd>
<dt>Reply time</dt><dd>{E(a['response'])}</dd>
<dt>Rail Ombudsman</dt><dd>After {short}&#8217;s final response, or 40 working days after it received your complaint; within 12 months of the final response. Free.</dd>
<dt>Claim rules</dt><dd>{scheme_txt}; claim {window}. <a href="~/train-companies/{o['slug']}/">{short} Delay Repay guide</a></dd>
</dl>
</div>
{fb_orr_line(o)}

<h2 id="appeal">Step 1: ask {short} to look again</h2>
<p>{E(a['how'])}</p>
<p>{limit} Say which part of the decision is wrong and attach what proves it: the recorded arrival at your destination for the train you planned to catch, your ticket and, for an underpayment, your calculation.</p>

{reasons}
<p><strong>What to answer, by reason:</strong> <a href="~/rejected-claim/train-on-time/">&#8220;the train was on time&#8221;</a> · <a href="~/rejected-claim/no-proof-of-ticket/">no proof of ticket</a> · <a href="~/rejected-claim/out-of-time/">out of time</a> · <a href="~/rejected-claim/underpaid/">underpaid</a> · <a href="~/rejected-claim/#why">every other reason</a>.</p>

<!--appcta
title: Paste {short}'s reply and FareBack reads it
text: Paste {short}'s decision, or a screenshot or photo of it (read on your phone). FareBack replaces your personal details on your phone first, names the reason, compares it with the train data for your journey, says honestly whether to challenge and drafts your reply. You read it, edit it and send it yourself. Checking a reply is free 3 times a month; your first drafted reply is free.
pos: inline-appeal
-->

<h2 id="complain">Step 2: make a complaint to {short}</h2>
<p>If the appeal does not settle it, complain. Contacts on {short}&#8217;s own pages:</p>
<ul>{contacts}</ul>
<p><strong>Reply time:</strong> {E(a['response'])}</p>
{review}
<p>Ask for a final response if you are still unhappy, so the Rail Ombudsman can take the case.</p>

<h2 id="ombudsman">Step 3: the Rail Ombudsman</h2>
<p>You can go to the Rail Ombudsman when {short} has sent its final response (sometimes called a deadlock letter) or has not resolved your complaint within 40 working days of receiving it, and within 12 months of its final response. It is free, and its decision binds {short} if you accept it. It cannot help if you have already accepted {short}&#8217;s offer as a settlement. <a href="~/rail-ombudsman/">How to apply</a>.</p>
{ombuds}

<h2 id="send">What to send with your appeal</h2>
<ul>{ev}
<li>The recorded arrival at your destination for the train you planned to catch, and where it comes from</li></ul>
<p>Letters you can copy, for each reason: <a href="~/rejected-claim/appeal-letter/">Delay Repay appeal letter templates</a>.</p>
{extra}

<!--appcta
title: The evidence and the dates, kept for you
text: FareBack keeps the delay evidence for each journey (data source, time checked, planned against actual times) with a PDF to attach, a dated record of the claim, and the reply due dates up to the Rail Ombudsman.
pos: inline-evidence
-->

<h2 id="faq">{short} appeal questions</h2>
<h3 class="faq-q">How do I appeal a {short} Delay Repay decision?</h3>
<div class="faq-a"><p>{E(a['how'])}</p></div>
<h3 class="faq-q">How long does {short} take to reply to a complaint?</h3>
<div class="faq-a"><p>{E(a['response'])}</p></div>
<h3 class="faq-q">When can I take a {short} claim to the Rail Ombudsman?</h3>
<div class="faq-a"><p>After {short}&#8217;s final response, or once 40 working days have passed since it received your complaint, and within 12 months of the final response. It is free.</p></div>

<!--cta-->

<section class="card" aria-labelledby="sources-h">
<h2 id="sources-h">Where these facts come from</h2>
<ul class="plain">{srcs}
<li><a href="{E(R['page'])}" rel="noopener">{E(R['table'])}</a> <span class="muted">(Office of Rail and Road, published {R['published']}, {R['period']})</span></li>
<li><a href="https://www.railombudsman.org/en/faq" rel="noopener">FAQ</a> <span class="muted">(Rail Ombudsman)</span></li>
<li><a href="https://www.nationalrail.co.uk/NRCoT" rel="noopener">National Rail Conditions of Travel</a> <span class="muted">(edition from 30/07/2026)</span></li>
</ul>
<p class="muted small">{name} sets its own procedures and makes the final decision. FareBack is not affiliated with {name}. General information, not legal advice.</p>
</section>

<h2 id="more">More for {short} passengers</h2>
<ul class="links"><li><a href="~/train-companies/{o['slug']}/">{name} Delay Repay<span>Amounts, deadline, automatic claims and how to claim</span></a></li>
<li><a href="~/rejected-claim/">Claim rejected? Every reason, and what to answer<span>With a reply written for you in the app</span></a></li>
<li><a href="~/prove-train-was-late/">How to prove your train was late<span>The record train companies check</span></a></li></ul>"""
    for name_try in (o["name"], o["short"]):
        title = f"{name_try} Delay Repay Rejected? How to Appeal"
        if len(title) <= 60:
            break
    meta = {"title": title,
            "description": (f"{o['name']} rejected or underpaid your Delay Repay claim? {o['short']}'s appeal route, complaints contacts, "
                            f"reply times, refusal reasons and claim figures, and when the Rail Ombudsman can help.")[:158],
            "nav": "rejected", "updated": fb_ops()["appeals_checked"],
            "pitch": f"{o['short']} said no? Paste their reply and FareBack names the reason, checks it against the train data and drafts your answer. Free to try.",
            "sticky": "Free · answers their reason"}
    return body, meta


def fb_appeal_list(commuter=False):
    items = []
    for o in fb_ops()["operators"]:
        if commuter and not o.get("commuter"):
            continue
        href = fb_appeal_url(o) if o["appeal"].get("page") else f"~/train-companies/{o['slug']}/#appeal"
        f = o["appeal"].get("orr_fy")
        stat = f" · {round(100 * f['approved'] / f['closed'])}% of claims approved in 2025-26" if f and not o["appeal"].get("orr_note", "").startswith("ORR reports Southern") else ""
        items.append(f'<li><a href="{href}">{E(o["name"])}: claim rejected<span>Appeal route, contacts and reply times{stat}</span></a></li>')
    return '<ul class="links">' + "".join(items) + "</ul>"


def fareback_appeals(cfg, out):
    n = 0
    for o in fb_ops()["operators"]:
        if not o["appeal"].get("page"):
            continue
        body, meta = fb_appeal_page(cfg, o)
        path = f"train-companies/{o['slug']}/rejected/"
        crumbs = [("Train companies", f"https://{cfg['host']}/train-companies/"), (o["name"], f"https://{cfg['host']}/train-companies/{o['slug']}/")]
        write(out, path, page("fareback", cfg, path, meta, body, crumbs))
        n += 1
    return n


def fb_operator_links():
    items = []
    for o in fb_ops()["operators"]:
        scheme, txt = fb_scheme(o)
        auto = " · automatic claims for some tickets" if o.get("auto") else ""
        items.append(f'<li><a href="~/train-companies/{o["slug"]}/">{E(o["name"])}<span>{E(txt[0].upper() + txt[1:])} · claim within 28 days{auto}</span></a></li>'
                     if o["window"].startswith(("within 28 days", "up to 28 days")) else
                     f'<li><a href="~/train-companies/{o["slug"]}/">{E(o["name"])}<span>{E(txt[0].upper() + txt[1:])}{auto}</span></a></li>')
    return '<ul class="links">' + "".join(items) + "</ul>"


def fareback_operators(cfg, out):
    ops = fb_ops()["operators"]
    crumbs = [("Train companies", f"https://{cfg['host']}/train-companies/")]
    for i, o in enumerate(ops):
        body, meta = fb_operator_page(cfg, o, ops[i - 1], ops[(i + 1) % len(ops)])
        path = f"train-companies/{o['slug']}/"
        write(out, path, page("fareback", cfg, path, meta, body, crumbs))
    return len(ops)


# ---------- FareBack: wider rights (flights now; London travel and parking tickets next) ----------
# Owner decision 03/12/2026 (~/Code/fareback/AGENTS.md): FareBack grows beyond Delay Repay; the site grows with it.
# Facts: ~/Code/fareback/docs/flight-rights-facts.md, CONFIRMED rows only; which row backs each figure on the pages:
# docs/fareback-flight-pages-sources.md.

FB_WIDER = ("flights/", "flights", "more-rights/", "london-travel/", "parking-tickets/")


def fb_wider(path):
    return path.startswith(FB_WIDER)


def fb_wider_chrome(path, meta):
    """Pitch, sticky bar, notice, footer and closing card for a wider-rights page. London pages use FB_LONDON_CHROME;
    meta `chrome: train` (the TfL refund or Delay Repay page) keeps the train pitch, bar and closing card, since the
    app's train claims are what that reader needs, with the London notice and footer."""
    if path.startswith(("london-travel/", "parking-tickets/")):
        ch = (FB_LONDON_CHROME[FAREBACK_LONDON_LIVE] if path.startswith("london-travel/") else FB_PARKING_CHROME[FAREBACK_PARKING_LIVE])
        if meta.get("chrome") == "train":
            ch = {k: ch[k] for k in ("notice", "disclaimer")}
        return ch
    return FB_FLIGHT_CHROME[FAREBACK_FLIGHTS_LIVE]


# One entry per section of /more-rights/. Owner 03/12/2026: bus and coach refunds stay out; London travel (TfL refunds)
# and parking tickets are the two sections to come. Set `live` only when that section's pages exist and are checked.
RIGHTS_SECTIONS = [
    dict(key="trains", title="Late and cancelled trains", path="delay-repay/", live=True,
         text="Delay Repay from every train company in Great Britain: what a delay is worth, how to claim and how to challenge a refusal. This is what the FareBack app does.",
         links=[("delay-repay/", "Delay Repay guide"), ("train-companies/", "Train companies"), ("rejected-claim/", "Claim rejected?")]),
    dict(key="flights", title="Late, cancelled and overbooked flights", path="flights/", live=True,
         text="UK261 compensation: who is covered, the £220 / £350 / £520 bands, the time limits, a letter to send the airline yourself, and what to do if it says no. Free guides.",
         links=[("flights/", "Flight delay compensation"), ("flights/claim-letter/", "Claim letter"), ("flights/airlines/", "Airlines"),
                ("flights/claim-rejected/", "Claim rejected?")]),
    dict(key="tfl", title="London travel: delay and fare refunds", path="london-travel/", live=True,
         text="Tube and DLR 15 minutes or more late, London Overground and Elizabeth line 30 minutes or more: the single fare back if the cause was within TfL\u2019s control, claimed within 28 days. Plus maximum fare refunds, and when it is Delay Repay instead. Free guides.",
         links=[("london-travel/", "London delay refunds"), ("london-travel/tube-delay-refund/", "Tube"),
                ("london-travel/maximum-fare-refund/", "Maximum fare and card clash"), ("london-travel/refund-or-delay-repay/", "Refund or Delay Repay?")]),
    dict(key="parking", title="Parking tickets", path="parking-tickets/", live=True,
         text="Council Penalty Charge Notice or private Parking Charge Notice? Which one you have, the deadlines at each stage, the grounds that work, the new private parking code from 21/12/2026, station car parks, and letters to send yourself. Free guides.",
         links=[("parking-tickets/", "Which ticket is it?"), ("parking-tickets/private-parking-charge-appeal/", "Private charge appeal"),
                ("parking-tickets/council-pcn-appeal/", "Council PCN appeal"), ("parking-tickets/station-car-park/", "Station car parks")]),
]


def fb_rights_sections():
    out = []
    for r in RIGHTS_SECTIONS:
        if not r["live"]:
            continue
        links = "".join(f'<li><a href="~/{p}">{E(t)}</a></li>' for p, t in r["links"])
        out.append(f'<section class="card" id="{r["key"]}" aria-labelledby="{r["key"]}-h">\n<h2 id="{r["key"]}-h"><a href="~/{r["path"]}">{E(r["title"])}</a></h2>\n'
                   f'<p>{E(r["text"])}</p>\n<ul class="plain">{links}</ul>\n</section>')
    return "\n".join(out)


FB_FLIGHT_CHROME = {
    False: dict(   # today: FareBack on Google Play does train claims only; the flight pages are free guides
        pitch="These flight guides are free to read. FareBack itself is an Android app for UK train delay claims: if you also travel by train, it checks your trains and gets each Delay Repay claim ready.",
        sticky_sub="Free app for train delay claims",
        notice='<strong>Independent guide.</strong> FareBack is made by Kodfu Bilisim. It is not affiliated with or endorsed by any airline, airport, the Civil Aviation Authority (CAA), AviationADR or CEDR. FareBack is not a law firm and this is not legal advice. You send every claim yourself; the airline decides whether to pay.',
        disclaimer='FareBack is made by Kodfu Bilisim. It is not affiliated with or endorsed by any airline, airport, the Civil Aviation Authority, AviationADR, CEDR, any train company or National Rail. Airline names are used only to say who to claim from. FareBack is not a law firm and this site is general information, not legal advice.',
        cta='''<section class="card cta" aria-labelledby="cta-h">
<div class="cta-head"><img src="~/favicon.svg" width="48" height="48" alt=""><h2 id="cta-h">Also travel by train?</h2></div>
<p>The guides on this page are free. The FareBack app is for train delays in Great Britain: add a journey or your commute and it checks your exact train with live National Rail data, tells you what you can claim under Delay Repay, gets your claim ready and helps you challenge a refusal. It does not handle flights. You submit every claim yourself, and every penny goes to you.</p>
<p>''' + PLAY_BTN.format(pos="footer") + '''</p>
<p class="muted small"><!--ios--> Free to use; FareBack Pro is optional.</p>
</section>'''),
    True: dict(   # after a FareBack release with flights is live on Google Play production
        pitch="Flight late, cancelled or overbooked? FareBack works out what UK261 says you may be owed, writes the letter you send the airline and keeps the dates and the next step. Every penny goes to you.",
        sticky_sub="Free · flight and train claims",
        notice='<strong>Independent app.</strong> FareBack is made by Kodfu Bilisim. It is not affiliated with or endorsed by any airline, airport, the Civil Aviation Authority (CAA), AviationADR or CEDR. FareBack is not a law firm and this is not legal advice. You send every claim yourself; the airline decides whether to pay.',
        disclaimer='FareBack is made by Kodfu Bilisim. It is not affiliated with or endorsed by any airline, airport, the Civil Aviation Authority, AviationADR, CEDR, any train company or National Rail. Airline names are used only to say who to claim from. FareBack is not a law firm and this site is general information, not legal advice.',
        cta='''<section class="card cta" aria-labelledby="cta-h">
<div class="cta-head"><img src="~/favicon.svg" width="48" height="48" alt=""><h2 id="cta-h">Claim it yourself, with FareBack</h2></div>
<p>Type in your flight and what happened. FareBack checks whether UK261 covers it, works out the band from the distance and the time the doors opened, and writes your letter to the airline in your name. It keeps a dated record, reminds you when the airline&#8217;s eight weeks are up and tells you the next step: the airline&#8217;s ADR body or the CAA. You send every letter yourself, and FareBack never takes a share.</p>
<p>''' + PLAY_BTN.format(pos="footer") + '''</p>
<p class="muted small"><!--ios--> The check is free, and so is the letter for your first flight claim; later flight claims are part of FareBack Pro. General information, not legal advice; the airline decides whether to pay.</p>
</section>'''),
}

FB_LONDON_NOTICE = '<strong>Independent guide.</strong> FareBack is made by Kodfu Bilisim. It is not affiliated with or endorsed by Transport for London (TfL), London TravelWatch, the Rail Ombudsman or any train company. FareBack is not a law firm and this is not legal advice. You make every claim yourself; TfL decides whether to pay.'
FB_LONDON_DISCLAIMER = 'FareBack is made by Kodfu Bilisim. It is not affiliated with or endorsed by Transport for London, London TravelWatch, the Rail Ombudsman, National Rail or any train company. Service names are used only to say which services a refund covers. FareBack is not a law firm and this site is general information, not legal advice.'
FB_LONDON_CHROME = {
    False: dict(   # today: FareBack on Google Play does train claims only (Delay Repay), not TfL refunds
        pitch="These London refund guides are free to read. FareBack itself is an Android app for train delay claims: if your commute uses Thameslink, Southern, Southeastern, SWR, c2c or another train company, it checks your trains and gets each Delay Repay claim ready.",
        sticky_sub="Free app for train delay claims",
        notice=FB_LONDON_NOTICE, disclaimer=FB_LONDON_DISCLAIMER,
        cta='''<section class="card cta" aria-labelledby="cta-h">
<div class="cta-head"><img src="~/favicon.svg" width="48" height="48" alt=""><h2 id="cta-h">Commute on a train company&#8217;s trains?</h2></div>
<p>The guides on this page are free. The FareBack app is for train delays: add your commute and it checks your exact train on Thameslink, Southern, Southeastern, South Western Railway, c2c, Greater Anglia or any other train company with live National Rail data, tells you what Delay Repay pays and gets your claim ready. It does not claim TfL refunds. You submit every claim yourself, and every penny goes to you.</p>
<p>''' + PLAY_BTN.format(pos="footer") + '''</p>
<p class="muted small"><!--ios--> Free to use; FareBack Pro is optional.</p>
</section>'''),
    True: dict(   # after a FareBack release with TfL refunds is live on Google Play production
        pitch="Tube, DLR, Overground or Elizabeth line late? FareBack tells you whether TfL&#8217;s delay refund applies, when you can claim and the 28-day limit, and reminds you. You claim from your own TfL account.",
        sticky_sub="Free · train and London claims",
        notice=FB_LONDON_NOTICE, disclaimer=FB_LONDON_DISCLAIMER,
        cta='''<section class="card cta" aria-labelledby="cta-h">
<div class="cta-head"><img src="~/favicon.svg" width="48" height="48" alt=""><h2 id="cta-h">Every late journey, worked out</h2></div>
<p>Type in a London journey and FareBack says whether TfL&#8217;s delay refund or a train company&#8217;s Delay Repay applies, from when you can claim and by when, and reminds you before the 28 days run out. It never signs in to your TfL account: you claim yourself, and every penny goes to you.</p>
<p>''' + PLAY_BTN.format(pos="footer") + '''</p>
<p class="muted small"><!--ios--> The check is free, and so is the text for your first London claim; later London claims are part of FareBack Pro. General information, not legal advice; TfL decides whether to pay.</p>
</section>'''),
}

# Train companies with trains inside London (operators.json, read on their own pages 28/11/2026), for the
# "TfL refund or Delay Repay" page.
FB_LONDON_OPS = ["c2c", "chiltern-railways", "gatwick-express", "great-northern", "great-western-railway", "greater-anglia",
                 "heathrow-express", "southeastern", "southern", "south-western-railway", "thameslink", "west-midlands-railway"]


def fb_london_ops():
    rows = []
    for slug in FB_LONDON_OPS:
        o = fb_op(slug)
        _, txt = fb_scheme(o)
        ev = " ".join(str(x) for x in (o.get("evidence") or []))
        payg = "Its claim page accepts your TfL journey history or statement" if re.search(r"(Oyster|contactless)[^,\]]*TfL|TfL (statement|journey)", ev) else "See its page for the proof it accepts"
        rows.append(f'<tr><td><a href="~/train-companies/{o["slug"]}/">{E(o["name"])}</a></td><td>{E(txt[0].upper() + txt[1:])}</td><td>{payg}</td></tr>')
    return ('<div class="table-wrap"><table><thead><tr><th>Train company</th><th>Delay Repay</th><th>Oyster or contactless proof</th></tr></thead><tbody>'
            + "".join(rows) + "</tbody></table></div>")


FB_PARKING_NOTICE = '<strong>Independent guide.</strong> FareBack is made by Kodfu Bilisim. It is not affiliated with or endorsed by any council, Transport for London, the Department for Infrastructure, any parking company, POPLA, the IAS or any tribunal. FareBack gives general information, not legal advice. Check the dates on your own notice. You send your appeal yourself.'
FB_PARKING_DISCLAIMER = 'FareBack is made by Kodfu Bilisim. It is not affiliated with or endorsed by any council, Transport for London, the Department for Infrastructure, any parking company or trade association, POPLA, the IAS, any tribunal or any train company. FareBack is not a law firm and this site is general information, not legal advice.'
FB_PARKING_CHROME = {
    False: dict(   # today: FareBack on Google Play does train claims only, not parking appeals
        pitch="These parking ticket guides are free to read. FareBack itself is an Android app for train delay claims: if you also commute by train, it checks your trains and gets each Delay Repay claim ready.",
        sticky_sub="Free app for train delay claims",
        notice=FB_PARKING_NOTICE, disclaimer=FB_PARKING_DISCLAIMER,
        cta='''<section class="card cta" aria-labelledby="cta-h">
<div class="cta-head"><img src="~/favicon.svg" width="48" height="48" alt=""><h2 id="cta-h">Also travel by train?</h2></div>
<p>The guides on this page are free. The FareBack app is for train delays in Great Britain: add a journey or your commute and it checks your exact train with live National Rail data, tells you what you can claim under Delay Repay, gets your claim ready and helps you challenge a refusal. It does not handle parking tickets. You submit every claim yourself, and every penny goes to you.</p>
<p>''' + PLAY_BTN.format(pos="footer") + '''</p>
<p class="muted small"><!--ios--> Free to use; FareBack Pro is optional.</p>
</section>'''),
    True: dict(   # after a FareBack release with parking appeals is live on Google Play production
        pitch="Parking ticket? FareBack tells you which kind it is, works out every deadline from the dates on your notice, picks the grounds that fit and writes the appeal you send. General information, not legal advice.",
        sticky_sub="Free · parking and train claims",
        notice=FB_PARKING_NOTICE, disclaimer=FB_PARKING_DISCLAIMER,
        cta='''<section class="card cta" aria-labelledby="cta-h">
<div class="cta-head"><img src="~/favicon.svg" width="48" height="48" alt=""><h2 id="cta-h">Appeal it yourself, with FareBack</h2></div>
<p>Enter the dates on your notice and FareBack says whether it is a council PCN or a private charge, works out the discount date and each appeal deadline, suggests the grounds that fit what happened and the evidence to attach, and writes the appeal for you to send. It reminds you before each deadline. You send everything yourself.</p>
<p>''' + PLAY_BTN.format(pos="footer") + '''</p>
<p class="muted small"><!--ios--> The check is free, and so is the letter for your first parking appeal; later appeals are part of FareBack Pro. General information, not legal advice; the council, operator or tribunal decides.</p>
</section>'''),
}


# ADR bodies (fact sheet 7.4 to 7.12, 10.A to 10.F; read 03/12/2026)
FB_ADR = {
    "aviationadr": dict(name="AviationADR", url="https://www.aviationadr.org.uk/",
                        text="AviationADR is free for passengers. Apply after the airline&#8217;s final answer or once eight weeks have passed without one, and within 12 months of its final answer (or of your last message if it never answered). It decides within 60 days of having your complete file; if you accept the decision the airline must follow it, and it pays within 30 days of getting your bank details."),
    "pact": dict(name="the CAA&#8217;s Passenger Advice and Complaints Team (PACT)", url="https://www.caa.co.uk/air-passengers/travel-problems-and-rights/travel-complaints/how-the-caa-can-help/",
                 text="This airline is not on the CAA&#8217;s list of ADR members, so the next step is the CAA&#8217;s Passenger Advice and Complaints Team (PACT), after the airline&#8217;s final answer or eight weeks without one. PACT can look at your case and put it to the airline, but it cannot force the airline to pay and there is no appeal; it will not take a case with less than a year left before the court time limit. Phone 0330 022 1916 or email passenger.complaints@caa.co.uk."),
}

_FB_AIRLINES = None


def fb_airlines():
    global _FB_AIRLINES
    if _FB_AIRLINES is None:
        _FB_AIRLINES = json.load(open(os.path.join(ROOT, "src", "fareback", "airlines.json"), encoding="utf-8"))
    return _FB_AIRLINES


def fb_airline_list():
    items = []
    for a in fb_airlines()["airlines"]:
        adr = "AviationADR" if a["adr"] == "aviationadr" else "CAA (PACT)"
        items.append(f'<li><a href="~/flights/airlines/{a["slug"]}/">{E(a["name"])}<span>If it says no: {adr}</span></a></li>')
    return '<ul class="links">' + "".join(items) + "</ul>"


FB_AMOUNTS = '''<div class="table-wrap"><table>
<thead><tr><th>Flight distance</th><th>Arrived 3 hours or more late</th></tr></thead>
<tbody>
<tr><td>1,500 km or less</td><td>£220</td></tr>
<tr><td>1,500 to 3,500 km</td><td>£350</td></tr>
<tr><td>Over 3,500 km</td><td>£260 if 3 to 4 hours late; £520 if more than 4 hours late</td></tr>
</tbody></table></div>
<p class="muted small">Per passenger, fixed: not linked to what the ticket cost. Distance is the great-circle distance to your final destination.</p>'''


def fb_airline_covered(n, lic):
    """Coverage by operating licence class (flight fact sheet 1.1 to 1.6 and section 13, CONFIRMED rows only). EEA/Swiss
    licences get no conclusion: the sheet marks their treatment (1.22) as the agent's reading."""
    if not lic:
        return ""
    def one(name, cls, country):
        nm = E(name)
        if cls == "UK":
            return (f"<li><strong>{nm}</strong> holds a UK operating licence from the CAA. UK261 covers its flights departing the UK, "
                    f"its flights into the UK from anywhere, and its flights into the EU from outside the UK.</li>")
        if cls == "EU":
            where = f" ({E(country)})" if country else ""
            return (f"<li><strong>{nm}</strong> is licensed in an EU country{where}. UK261 covers its flights departing the UK and its "
                    f"flights into the UK; flights departing the EU fall under the EU&#8217;s own rules.</li>")
        if cls == "EEA-CH":
            return (f"<li><strong>{nm}</strong> is licensed in {E(country)}, which is not an EU country. UK261 covers its flights departing "
                    f"the UK. For a flight into the UK, ask {n} which rules it applies: we have not confirmed how UK261 treats it.</li>")
        return (f"<li><strong>{nm}</strong> is licensed outside the UK and the EU ({E(country)}). UK261 covers its flights departing "
                f"the UK; its flights into the UK are not covered by UK261.</li>")
    many = len(lic) > 1
    intro = (f"<p>{n} flies under {len(lic)} companies with different licences, and the one that operated your flight decides. "
             f"Check which company operated yours, and ask {n} if you are not sure.</p>" if many else "")
    return (intro + "<ul>" + "".join(one(*x) for x in lic) + "</ul>"
            "<p>A connection booked as one trip counts as one flight from the first airport. Codeshare? Claim from the airline "
            "that flew the plane, not the one that sold the ticket.</p>")


def fb_airline_page(cfg, a, prev, nxt):
    n = E(a["name"])
    adr = FB_ADR[a["adr"]]
    claim = "".join(f'<li><a href="{E(u)}" rel="noopener">{E(t)}</a></li>' for t, u in a["claim"])
    notes = "".join(f"<li>{x}</li>" for x in a.get("notes", []))
    src = "".join(f'<li><a href="{E(u)}" rel="noopener">{E(t)}</a> <span class="muted">({E(p)})</span></li>' for t, p, u in a["sources"])
    checked = ddmmyyyy(a["checked"])
    covered = fb_airline_covered(n, a.get("licences")) or a.get("covered") or (
        f"<p>UK261 covers every {n} flight that <strong>departs a UK airport</strong>. A flight <strong>into</strong> the UK from "
        f"outside is covered only if the airline that flew the plane holds a UK or EU operating licence; we have not confirmed "
        f"{n}&#8217;s licence at a primary source, so for a flight into the UK, ask {n} which rules it applies. A connection booked "
        f"as one trip counts as one flight from the first airport. Codeshare? Claim from the airline that flew the plane, not the one that sold the ticket.</p>")
    body = f'''<p class="crumb"><a href="~/flights/">Flights</a> › <a href="~/flights/airlines/">Airlines</a> › {n}</p>
<h1>How to claim flight delay compensation from {n}</h1>
<p class="lead">If your {n} flight arrived three hours or more late, was cancelled at short notice or you were bumped off it, UK261 may give you £220, £350 or £520 each. Here is where to claim from {n}, what to send, and where to go if it says no. You claim yourself; it is free.</p>
<p class="muted">Checked {checked}: {n}&#8217;s own pages, the Civil Aviation Authority and the UK261 text on legislation.gov.uk. FareBack is not affiliated with {n}. General information, not legal advice.</p>

<h2 id="covered">Which {n} flights are covered</h2>
{covered}

<h2 id="amounts">What you may be owed</h2>
{FB_AMOUNTS}
<p>Not owed if {n} can show the delay or cancellation was caused by <a href="~/flights/extraordinary-circumstances/">extraordinary circumstances</a> it could not have avoided. A technical fault or crew illness is not one. Meals, calls and a hotel when needed are owed whatever the cause.</p>

<h2 id="how">How to claim from {n}</h2>
<ol>
<li><strong>Use {n}&#8217;s own claim route</strong>, in your own name:<ul>{claim}</ul>{a.get("claim_note", "")}</li>
<li><strong>Give every detail</strong>: each passenger&#8217;s name, the booking reference, flight number, date and airports, the scheduled arrival and the time the doors opened, and receipts for any costs. See <a href="~/flights/evidence/">what to keep as evidence</a>.</li>
<li><strong>Say what you are owed and why.</strong> Our <a href="~/flights/claim-letter/">claim letter</a> sets it out; paste it into the form or send it by email.</li>
<li><strong>Ask for money</strong>, not vouchers: vouchers only with your signed agreement.</li>
<li><strong>Keep a copy</strong> and note the date you sent it. If {n} has not given a final answer after <strong>eight weeks</strong>, you can go to the next step.</li>
</ol>

<h2 id="refused">If {n} says no</h2>
<p>{adr["text"]}</p>
{"<ul>" + notes + "</ul>" if notes else ""}
<p><a href="{E(adr["url"])}" rel="noopener">{adr["name"]}</a> · <a href="~/flights/claim-rejected/">Claim rejected: every step, with deadlines and court fees</a></p>

<h2 id="time">How long you have</h2>
<p>Six years from the flight to start a court claim in England and Wales, five years in Scotland. Escalating to ADR or the CAA has shorter limits. <a href="~/flights/time-limit/">Time limits in full</a>.</p>

<!--noflights-->
<p class="muted small">FareBack, the app behind this site, is for train delay claims in Great Britain; it does not handle flights. This page is a free guide.</p>
<!--/noflights-->
<!--flights-->
<!--appcta
title: Your {n} claim, worked out
text: Type in your {n} flight and what happened. FareBack checks whether UK261 covers it, works out the band, writes your letter in your name and keeps the dates and the next step. You send it.
pos: inline-flight
-->
<!--/flights-->

<p>Other airlines: <a href="~/flights/airlines/{prev["slug"]}/">{E(prev["name"])}</a> · <a href="~/flights/airlines/{nxt["slug"]}/">{E(nxt["name"])}</a> · <a href="~/flights/airlines/">all airlines</a></p>

<!--cta-->

<section class="card" aria-labelledby="sources-h">
<h2 id="sources-h">Where these facts come from</h2>
<ul class="plain">{src}
<li><a href="https://www.caa.co.uk/air-passengers/travel-problems-and-rights/travel-complaints/alternative-dispute-resolution/" rel="noopener">Alternative dispute resolution, with the list of airlines in each scheme</a> <span class="muted">(Civil Aviation Authority)</span></li>
<li><a href="https://www.caa.co.uk/air-passengers/travel-problems-and-rights/flight-delays-and-cancellations/delays/" rel="noopener">Delays</a> <span class="muted">(Civil Aviation Authority)</span></li>
<li><a href="https://www.legislation.gov.uk/eur/2004/261/contents" rel="noopener">Regulation (EC) No 261/2004 as it forms part of UK law</a> <span class="muted">(legislation.gov.uk)</span></li>
</ul>
<p class="muted small">Read on {checked}. General information, not legal advice.</p>
</section>'''
    meta = dict(title=f"{a['name']} Flight Delay Compensation: How to Claim (UK261)",
                description=fb_fit([f"Claim flight delay compensation from {a['name']}: £220 to £520 under UK261, where to claim, what to send, and {'AviationADR' if a['adr'] == 'aviationadr' else 'the CAA'} if it says no.",
                                    f"Claim delay compensation from {a['name']}: amounts, where to claim and what to do if it says no."]),
                updated=a["checked"], nav="rights")
    return body, meta


def fareback_flights(cfg, out):
    al = fb_airlines()["airlines"]
    host = cfg["host"]
    crumbs = [("Flights", f"https://{host}/flights/"), ("Airlines", f"https://{host}/flights/airlines/")]
    for i, a in enumerate(al):
        body, meta = fb_airline_page(cfg, a, al[i - 1], al[(i + 1) % len(al)])
        path = f"flights/airlines/{a['slug']}/"
        write(out, path, page("fareback", cfg, path, meta, body, crumbs))
    return len(al)


# ---------- output ----------

WRITTEN = []


def write(out, path, content):
    f = os.path.join(out, path, "index.html") if path.endswith("/") or path == "" else os.path.join(out, path)
    os.makedirs(os.path.dirname(f), exist_ok=True)
    with open(f, "w", encoding="utf-8") as fh:
        fh.write(content)
    WRITTEN.append((path, f))


def write_redirect(out, cfg, path, target):
    """A moved page: meta refresh + canonical to the new URL, noindex. nginx sends a real 301 on the own host;
    this stub covers the GitHub Pages copy and old bookmarks."""
    rel = relink_href(target, path)
    url = f"https://{cfg['host']}/{target}"
    f = os.path.join(out, path, "index.html")
    os.makedirs(os.path.dirname(f), exist_ok=True)
    open(f, "w", encoding="utf-8").write(
        f'<!doctype html>\n<html lang="en-GB">\n<head>\n<meta charset="utf-8">\n<meta name="robots" content="noindex">\n'
        f'<meta http-equiv="refresh" content="0; url={rel}">\n<link rel="canonical" href="{url}">\n<title>Moved | {E(cfg["name"])}</title>\n'
        f'</head>\n<body>\n<p>This page has moved to <a href="{rel}">{url}</a>.</p>\n</body>\n</html>\n')


CSS_VERSION = "1"
NOINDEX = set()   # URLs whose fragment says `robots: noindex` (left out of the sitemap)
LASTMOD = {}   # FareBack: url -> the page's own "updated" date for the sitemap

# Sitemap lastmod = the day a page's content last changed (owner 12/12/2026; before, every page showed 27/11 or 05/12).
# src/lastmod.json keeps url -> {hash, date}. The hash covers the title, the description and <main> (not the shared header,
# footer, stylesheet version or sticky bar). A page whose hash changes gets today's date (UTC); a page not in the file yet
# gets the date of the commit that first published its current content (from git history), else today. FareBack keeps
# its own per-page `updated` dates (LASTMOD above).
LASTMOD_FILE = os.path.join(ROOT, "src", "lastmod.json")


def content_key(doc):
    parts = []
    for pat in (r"<title>(.*?)</title>", r'<meta name="description" content="([^"]*)"', r"<main\b[^>]*>(.*?)</main>"):
        m = re.search(pat, doc, re.S)
        parts.append(FOLD_AT.sub(r'<details class="\1" id="\3">\2', m.group(1)) if m else "")   # where a fold's id stands is no change of content
    return hashlib.sha1("\x00".join(parts).encode()).hexdigest()[:16]


def git_content_date(rel, key, cat):
    """Oldest commit date in the newest unbroken run of commits whose copy of `rel` has this content key; None if the
    committed copy differs (the page changes in this build) or the file was never committed."""
    log = subprocess.run(["git", "log", "--format=%H %cs", "--", rel], cwd=ROOT, capture_output=True, text=True).stdout.split()
    date = None
    for sha, day in zip(log[0::2], log[1::2]):
        cat.stdin.write(f"{sha}:{rel}\n".encode())
        cat.stdin.flush()
        head = cat.stdout.readline().split()
        if len(head) < 3 or head[1] != b"blob":
            break
        blob = cat.stdout.read(int(head[2]) + 1)[:-1].decode("utf-8", "replace")
        if content_key(blob) != key:
            break
        date = day
    return date


def content_lastmod(app, cfg, written):
    """Sets LASTMOD for every page of `app` from src/lastmod.json (see LASTMOD_FILE) and saves the file."""
    base = f"https://{cfg['host']}/"
    data = json.load(open(LASTMOD_FILE)) if os.path.exists(LASTMOD_FILE) else {}
    today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    cat = None
    fresh = {}
    for p, f in written:
        url = base + p
        key = content_key(open(f, encoding="utf-8").read())
        old = data.get(url)
        if old and old["hash"] == key:
            date = old["date"]
        elif old:
            date = today
        else:
            if cat is None:
                cat = subprocess.Popen(["git", "cat-file", "--batch"], cwd=ROOT, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
            date = git_content_date(os.path.relpath(f, ROOT), key, cat) or today
        fresh[url] = {"date": date, "hash": key}
        LASTMOD[url] = date
    if cat:
        cat.stdin.close()
        cat.wait()
    data = {u: v for u, v in data.items() if not u.startswith(base)}
    data.update(fresh)
    with open(LASTMOD_FILE, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=1, sort_keys=True)
        fh.write("\n")


def build(app):
    global CSS_VERSION
    cfg = SITES[app]
    if app == "sparkwise":
        sw_price_guard()   # first, before the old pages are removed
    out = os.path.join(ROOT, app)
    css = CSS % cfg + cfg.get("css_extra", "")
    CSS_VERSION = hashlib.sha1(css.encode()).hexdigest()[:8]
    # remove previously generated pages (keeps README.md)
    for f in glob.glob(os.path.join(out, "**", "index.html"), recursive=True):
        os.remove(f)
    for d in sorted(glob.glob(os.path.join(out, "**", ""), recursive=True), reverse=True):
        if d.rstrip("/") != out and not os.listdir(d):
            os.rmdir(d)
    start = len(WRITTEN)
    ensure_screens(app, cfg, out)
    src = os.path.join(ROOT, "src", app)
    for f in sorted(glob.glob(os.path.join(src, "**", "*.html"), recursive=True)):
        rel = os.path.relpath(f, src)
        meta, body = parse_fragment(f)
        if app == "sparkwise" and meta.get("pack") == "cg2366" and not sw_live.WEB:   # tools/sw_live.py
            continue
        qf = f[:-5] + ".questions.json"
        if "<!--questions-->" in body:
            body = body.replace("<!--questions-->", render_questions(json.load(open(qf))))
        path = url_path(rel)
        if meta.get("redirect"):   # moved page: tiny stub (nginx also 301s it); not in the sitemap
            write_redirect(out, cfg, path, meta["redirect"])
            continue
        crumbs = [("Free practice", f"https://{cfg['host']}/practice/")] if path.startswith("practice/") and path != "practice/" else None
        if meta.get("parent"):   # meta `parent: Label|path/` adds a breadcrumb level (FareBack reason pages)
            label, _, ppath = meta["parent"].partition("|")
            crumbs = [(label.strip(), f"https://{cfg['host']}/{ppath.strip()}")]
        write(out, path, page(app, cfg, path, meta, body, crumbs))
    extra = None
    if app == "sparkwise":
        extra = sparkwise_practice(cfg, out)
    if app == "hivis":
        extra = hivis_practice(cfg, out)
    if app == "burnerwise":
        extra = burnerwise_practice(cfg, out)
    if app == "fareback":
        extra = fareback_operators(cfg, out) + fareback_routes(cfg, out) + fareback_appeals(cfg, out) + fareback_flights(cfg, out)
        body, meta = fb_auto_page()
        write(out, "automatic-delay-repay/", page(app, cfg, "automatic-delay-repay/", meta, body,
                                                  [("Delay Repay", f"https://{cfg['host']}/delay-repay/")]))
    # A folder with pages below it but no page of its own answered 403 (Search Console, Sparkwise
    # /practice/18th-edition/, audit 04/12/2026): give it a moved-page stub to the nearest page above it.
    for d in sorted(glob.glob(os.path.join(out, "**", ""), recursive=True)):
        rel = os.path.relpath(d, out).replace(os.sep, "/")
        if rel == "." or rel.split("/")[0] == "assets" or os.path.exists(os.path.join(d, "index.html")):
            continue
        up = rel.rsplit("/", 1)[0] if "/" in rel else ""
        while up and not os.path.exists(os.path.join(out, up, "index.html")):
            up = up.rsplit("/", 1)[0] if "/" in up else ""
        write_redirect(out, cfg, rel + "/", (up + "/") if up else "")
    os.makedirs(os.path.join(out, "assets"), exist_ok=True)
    open(os.path.join(out, "assets", "site.css"), "w").write(css)
    if app == "fareback":
        open(os.path.join(out, "assets", "pick.css"), "w").write(fb_pick_css())
        open(os.path.join(out, "assets", "pick-any.css"), "w").write(fb_pick_any_css())
    if app == "sparkwise":
        sw_sheets(out)
        calculators.check()   # stops the build if a printed table and its formula disagree
        open(os.path.join(out, "assets", "calculators.css"), "w").write(calculators.css())
        open(os.path.join(out, "assets", "am2-fault.css"), "w").write(am2_fault.css())
        open(os.path.join(out, "assets", "route-checker.css"), "w").write(route_checker.css())
        open(os.path.join(out, "assets", "readiness.css"), "w").write(readiness.css(load_bundle("sparkwise")))
        for js in TOOL_JS[app].values():
            shutil.copy(os.path.join(ROOT, "tools", js), os.path.join(out, "assets", js))
        shutil.copytree(os.path.join(src, "am2"), os.path.join(out, "assets", "am2"), dirs_exist_ok=True)   # /am2-practical/ pictures
        am2_facts_check()
        am2_guard(out)
        claims_guard(out)
    if cfg.get("track"):
        shutil.copy(TRACK_JS, os.path.join(out, "assets", "v.js"))
    elif os.path.exists(os.path.join(out, "assets", "v.js")):
        os.remove(os.path.join(out, "assets", "v.js"))
    open(os.path.join(out, "favicon.svg"), "w").write(favicon(app, cfg) + "\n")
    for f in ICON_FILES:
        if os.path.exists(os.path.join(src, f)):
            shutil.copy(os.path.join(src, f), os.path.join(out, f))
    if cfg.get("og_image"):   # src/<app>/og.png (the Play feature graphic) -> the share card
        shutil.copy(os.path.join(src, "og.png"), os.path.join(out, cfg["og_image"]))
    # 404 page: root-absolute links (served by nginx for any depth on the app's own host)
    nf = page(app, cfg, "404.html", {"title": f"Page not found | {cfg['name']}", "description": "", "nav": "-"},
              '<h1>Page not found</h1><p class="lead">That page does not exist or has moved.</p><p><a class="btn" href="~/">Go to the home page</a></p>')
    nf = nf.replace('href="./', 'href="/').replace('src="./', 'src="/')
    nf = re.sub(r'<link rel="canonical"[^>]*>\n', "", nf)
    nf = re.sub(r'<script type="application/ld\+json">.*?</script>\n?', "", nf)
    nf = nf.replace("<head>", '<head>\n<meta name="robots" content="noindex">', 1)
    open(os.path.join(out, "404.html"), "w").write(nf)
    pages = [p for p, _ in WRITTEN[start:] if f"https://{cfg['host']}/{p}" not in NOINDEX]
    if app != "fareback":
        content_lastmod(app, cfg, [(p, f) for p, f in WRITTEN[start:] if p in pages])
    base = f"https://{cfg['host']}/"
    urls = "\n".join(f"  <url><loc>{base}{p}</loc><lastmod>{LASTMOD.get(base + p, cfg.get('today', TODAY))}</lastmod></url>" for p in sorted(pages, key=lambda p: (p.count('/'), p)))
    open(os.path.join(out, "sitemap.xml"), "w").write(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n')
    open(os.path.join(out, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\n\nSitemap: https://{cfg['host']}/sitemap.xml\n")
    if cfg.get("indexnow_key"):   # IndexNow key file (SEO pass 2, 20/12/2026): deploy/deploy.sh sends changed URLs (tools/indexnow.py)
        open(os.path.join(out, f"{cfg['indexnow_key']}.txt"), "w").write(cfg["indexnow_key"])
    # Google Search Console HTML-file verification (account info.kodfu@gmail.com): the repo-root
    # google*.html files are copied to every host's root so URL-prefix properties verify.
    for name in os.listdir(ROOT):
        if name.startswith("google") and name.endswith(".html"):
            shutil.copy(os.path.join(ROOT, name), os.path.join(out, name))
    script_guard(app, cfg, out)
    if TOO_LONG:
        raise SystemExit("too much on a short page (docs/seo-strategy.md, \"Sparkwise page pattern\"):\n" + "\n".join(TOO_LONG))
    print(f"{app}: {len(pages)} pages -> https://{cfg['host']}/" + (f" ({extra} {'train company, route and appeal pages' if app == 'fareback' else 'practice questions'})" if extra else ""))


if __name__ == "__main__":
    apps = sys.argv[1:] or list(SITES)
    for a in apps:
        build(a)
