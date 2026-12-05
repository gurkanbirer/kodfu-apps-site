# Sparkwise free pages and free guide: plan (05/12/2026)

Owner decision 05/12/2026 (`~/Code/sparkwise/AGENTS.md`, "Owner decisions"): "Ücretsiz site sayfalarını yap (honey pot gibi
düşün, millet gelsin orada vakit geçirsin oradan uygulamaya yönlendirelim) ücretsiz rehberi yap, uygulamaya yönlendirelim".
Free pages on sparkwiseapp.co.uk where people spend time (free timed practice, look-up drills, plain answers to the questions
they ask) and every block ends in a route to the app. Judged by Play installs, like every page (`docs/seo-strategy.md`).

Research behind the page list: `~/Code/sparkwise/docs/forum-research-2026-12-04/marketing.md` (section 3 and "What Reddit
changes", actions 7, 8, 16, 17), `.../reddit-research-2026-12-05.md` (Part B sections 3 and 7),
`~/Code/sparkwise/docs/rivals-reddit-names-2026-12-05.md` (rivals win with one free timed page per exact search, a reference on
every answer, choice of length), `~/Code/sparkwise/docs/growth-plan-2026-12-03.md` section 7. Exam facts:
`~/Code/sparkwise/docs/spec/04-electrician-exams.md` section 2 (rows marked VERIFY are not confirmed: open the source first).

## 1. What shaped the approach

- **No scripts.** nginx sends `default-src 'none'; style-src 'self'` and the site promises no scripts, cookies or trackers
  (`docs/deployment.md`). The mini mock is therefore pure HTML and CSS: radio buttons, `:has()` for marking, CSS counters for
  the score, an `@property` countdown and a reset button. Tested 05/12/2026 in Chrome and WebKit (Playwright) behind the real
  CSP: marking, locking, score, timer, "time is up", the all-answered message and reset all work. Older browsers without
  `@property` (Firefox before 128, Safari before 16.4) still mark answers; only the clock digits do not tick (the bar does).
- **State in memory only.** The answers live in the page's form controls and vanish on leaving. Local storage is not
  possible without a script and is not wanted: the footer promises no cookies or trackers. Nothing is sent anywhere.
- **Only shipped questions.** Mini mocks draw from `questions` of the bundle (single-answer, true or false and scenario items
  with a source and an explanation; never `verify: true`). `richQuestions` (order, numeric, picture) are not in any bundle yet,
  not even the committed v15, so the site shows none. **Later:** picture items first, once a Play release ships them (an image
  and the same radios); NUMERIC could work script-free with a text field, `pattern` and `:valid`; ORDER needs drag or a script
  and should stay in the app ("only in the app" is a reason to install).
- **Build against the version on Google Play.** Play production is 1.2.2 = content v13 (app commit `3087973`); the app repo's
  committed bundle is already v15 (3,776 questions) and is not released. Counts, free counts and sample questions on the site
  must match what a visitor installs, so build with an export of the live bundle:
  ```bash
  SW13=<your scratch dir>/sw-v13; mkdir -p "$SW13"
  git -C ~/Code/sparkwise archive 3087973 app/assets/content/sparkwise.json content/sparkwise | tar -x -C "$SW13"
  SPARKWISE="$SW13" python3 tools/build.py sparkwise && python3 tools/linkcheck.py sparkwise
  ```
  When the next Sparkwise release is live on Play production, build without `SPARKWISE=` (or export that release's commit).
  **Done 05/12/2026:** 1.3.0 (content v16) is live on Play production; the site builds without `SPARKWISE=`, counts include
  `richQuestions`, the short-mock switch is on and the price wording pass is done (`docs/seo-strategy.md`).
  Note: the generated `sparkwise/` committed at `1234d70` was built from a newer working tree (3,355 questions, not the live
  3,331); a v13 build corrects those counts.
  v13 limits: look-up drills (`kind=lookup`, the `findItFast` items) exist only for the 18th Edition (60 items, none in the
  `design-calcs` and `amendment-4` topics); manifests have no `checked` date, so the "Checked against" line stays off.
- **Prices.** Owner decision 05/12/2026: one year of access, "pay once" dropped, details open. New copy never says "pay
  once", "one-off", "lifetime", "no subscription" or an app price; it says "free to try" and "see Google Play for the current
  price". Enforced by the build on every `offer: open` page (section 3).
- **What the live app does (1.2.2).** Describe only: practice by topic, an explanation with its source on every answer, worked
  solutions, timed full mocks in the real format (one free per exam), free questions per exam, spaced review, readiness, the
  maximum Z<sub>s</sub> calculator and the Amendment 4 hub, offline, no ads, no account. Do **not** promise the short mock
  (gated by `<!--shortmock-->`), the free Find it fast round, book-order mocks, the checked line, "report a question" or "I
  passed": they are built but not released.
- **One page per search.** Where an existing page already holds a phrase, the mini mock goes into that page (package W-U)
  instead of a new URL. `/ecs-hse-mock-test/` and `/am2-mock-exam/` are left alone until the daily routine has read its
  03/12 and 02/12 changes (from about 10/12/2026).

## 2. Page list

Type A = practice page (timed mini mock and, where it fits, a look-up drill). B = answer page (answer first, then practice).
C = the free guide. Status "built" = working now in a local build (groundwork, section 4).

| # | Path | Target search (primary; secondary) | Type | What the visitor does | Sources to open | Package |
|---|---|---|---|---|---|---|
| A0 | `/free-mock-tests/` | free electrician mock tests; 18th edition mock test free online | A hub | Picks an exam; 10-question 18th Edition warm-up (20 min) | none (no facts beyond the app) | built (list grows in W-Z) |
| A1 | `/2391-52-mock-exam/` | 2391-52 mock exam; 2391-52 mock exams, 2391 practice test | A | 20 questions in 40 minutes; 6-observation coding drill | C&G 2391 page, handbook v2.4, permitted materials v3.1 | built |
| A2 | `/ecs-health-and-safety-test-questions/` | ECS health and safety test questions and answers; ECS test questions | A | Two timed sets of 17 questions in 10 minutes (closed book) | ecscard.org.uk HS&E page, ECS revision guide page (link only, never copy it) | W-A |
| A3 | `/find-it-in-bs-7671/` | how to find answers in BS 7671; 18th edition open book exam tips | A (look-up) | Method (contents, index, Part numbers, tables) then a 10-question look-up drill (20 min) and a second of 5 | C&G permitted materials v3.1 (tabs, highlighting); C&G 2382 page | W-A |
| A4 | `/am2-online-test/` | AM2 online test; AM2 online exam, AM2 multiple choice, AM2 books allowed | A+B | Answer box (what Section E is, books, versions), then 15 questions in 30 minutes | NET AM2, AM2S v1, AM2E pages, pre-assessment manual | W-A |
| U1 | `/18th-edition-mock-test/` (existing) | 18th edition mock test (free) | A upgrade | Adds 20 questions in 40 minutes | none new | W-U |
| U2 | `/pat-testing-exam-2377/` (existing) | PAT testing exam questions and answers; 2377 practice test | A upgrade | Adds 17 questions in 36 minutes | none new | W-U |
| U3 | `/ev-charging-exam-2921/` (existing) | 2921 exam questions; EV charging course mock exam | A upgrade | Adds 10 questions in 20 minutes | none new | W-U |
| U4 | `/ecs-electrical-safety-unit/` (existing) | electrical safety unit mock test; ESU questions | A upgrade | Adds 10 questions in 10 minutes | none new | W-U |
| U5 | `/ewa-entry-test/` (existing) | EWA entry test questions | A upgrade | Adds 10 questions in 20 minutes | none new | W-U |
| U6 | `/solar-pv-battery-exam-2922-2923/` (existing) | solar PV 2922 / battery storage 2923 exam questions | A upgrade | Adds two sets of 6 questions (one per exam) | none new | W-U |
| B1 | `/18th-edition-exam-only/` | 18th edition exam only; cost, at home, without the course | B | Short answer, price table (centres read 05/12/2026), what to bring, 5-question look-up drill | C&G 2382 page, permitted materials v3.1, five centre price pages | built |
| B2 | `/amendment-4-resit/` | do I need to resit 18th edition amendment 4; 18th edition A4 update | B | Short answer (no blanket rule: employer, client or scheme decides), what changed, 8 A4 questions (16 min) | C&G 2382 page; IET A4 page; NICEIC and NAPIT statements if published (quote only what they say) | W-B1 |
| B3 | `/2391-52-assessment/` | 2391-52 assessment; what is in the 2391 exam, 2391 practical, 2391 books | B | The four parts (052 test, Tasks A, B, C) with times and books, what to practise for each, 6-question paperwork drill (`cg2391-51/pi-eicr`) | C&G 2391 page, handbook v2.4, permitted materials v3.1 | W-B1 |
| B4 | `/which-ecs-test/` | which ECS test do I need; ECS card test, ECS labourer card test | B | Card type to test table (HS&E alone, HS&E + ESU, exemptions), 10 HS&E questions (6 min) | ecscard.org.uk HS&E page, card type pages, ESU page | W-B2 |
| B5 | `/ecs-hse-vs-electrical-safety-unit/` | ECS HS&E vs electrical safety unit; is the ESU the same as the ECS test | B | Side-by-side table, then 5 HS&E and 5 ESU questions | ecscard.org.uk HS&E and ESU pages | W-B2 |
| B6 | `/is-the-ecs-test-hard/` | is the ECS health and safety test hard; ECS test pass rate | B | Honest answer (43 of 50 = 7 mistakes, 36 seconds a question; no published pass rate), 10 questions (6 min) | ecscard.org.uk HS&E page, ECS revision guide page | W-B2 |
| B7 | `/ecs-test-online-at-home/` | ECS test online at home; ECS remote assessment requirements | B | What the remote sitting needs (device, room, ID; answers locked on submit), checklist, 10 questions | ecscard.org.uk online assessment pages; ISCVE page if cited, attributed | W-B2 |
| B8 | `/pat-testing-course-2377/` | 2377 PAT testing course; do I need a qualification to PAT test | B | What 2377-77 covers, training versus competence (HSE), 10 questions | C&G 2377 page, HSE INDG236 and PAT FAQ, IET Code of Practice page (title and edition only) | W-B3 |
| B9 | `/experienced-worker-assessment/` | experienced worker assessment electrical; EWA skills scan, EWA cost | B | Eligibility, skills scan, entry test, portfolio, AM2E, in order; 10 EWA questions | TESP electrical-ewa.org.uk pages, NET AM2E page | W-B3 |
| B10 | `/ev-charging-course-2921/` | EV charging course 2921-34; EV charger installer course entry requirements | B | Who can take it, what it covers, the exam; 10 questions | C&G 2921 page and handbook | W-B3 |
| B11 | `/solar-pv-battery-course-2922-2923/` | solar PV course City and Guilds; battery storage course | B | Who can take them, what they cover, the exams; 5 + 5 questions | C&G 2922 and 2923 pages and handbooks | W-B3 |
| C0 | `/electrician-exams-guide/` | UK electrician exams; which electrical qualifications do I need | C hub | Picks a route; 5-question look-up drill | ecscard.org.uk, NET AM2S v1, TESP entry test, C&G 2382 | built (links grow in W-C) |
| C1 | `/electrician-exams-guide/apprentice/` | electrical apprenticeship exams; what exams do electrician apprentices take | C | Route in order (18th Edition, ECS, AM2S), 10 AM2 questions | NET, GOV.UK apprenticeship standard (Installation and maintenance electrician), C&G 2382 | W-C |
| C2 | `/electrician-exams-guide/new-to-electrical-work/` | how to become an electrician UK; electrician qualifications for adults | C | Honest routes (apprenticeship, Level 3 + AM2, ECS card to start on site), 10 ECS questions | GOV.UK apprenticeships, NET AM2 page, ECS ESU page ("not a route into training") | W-C |
| C3 | `/electrician-exams-guide/qualified-electrician/` | courses for qualified electricians; what after AM2 | C | Which add-on exam for which work (2382 update, 2391, 2377, 2921, 2922/2923), 10 questions | C&G pages for each | W-C |
| C4 | `/electrician-exams-guide/how-to-prepare/` | how to revise for electrical exams; open book vs closed book exam | C | Method by book rule and pace table for every exam, two short drills | permitted materials v3.1, ecscard.org.uk | W-C |
| C5 | `/electrician-exams-guide/all-exams/` | list of electrical qualifications UK 2026 | C | One table: exam, code, who it is for, format, book rule, link to its page | the same awarding body pages | W-C |

Routes for the ECS card and the experienced worker are B4 and B9; the guide links to them instead of having its own pages
(one page per search). Every new page is in the sitemap automatically (the build lists every page that is not `noindex`);
open pages get their own `lastmod` from meta `updated`.

## 3. How a page is made (groundwork in `tools/build.py`, built 05/12/2026)

A page is a fragment `src/sparkwise/<path>.html` (`a/b.html` is `/a/b/`) with a `<!--meta ... -->` header; `python3
tools/build.py sparkwise` wraps it in the layout and writes `sparkwise/<path>/index.html`. Never edit the generated folder.

Meta for every page of this plan:
```
<!--meta
title: <the search phrase first, about 60 characters> | Sparkwise
description: <answer or offer in about 150 characters>
updated: 2026-12-05            (the day you read the sources)
nav: exam | ecs | exams | practice | guide
offer: open                    (price-free chrome + lint; required)
exam: bs7671 | ecs-hse | cg2391 | cg2377 | cg2921 | ecs-esu | am2 | ewa | cg2922   (closing card for that exam; optional)
parent: Free guide|electrician-exams-guide/   (guide sub-pages only: breadcrumb level)
pitch: <one line under the header; counts as {{count:...}}, never a price>
-->
```
Placeholders added for these pages (plus the existing ones listed at the top of `tools/build.py`):
- `<!--minimock:<exam>[|<exam>][/<topic>] n=10 [min=20] [kind=lookup] [ids=a,b] [title="..."]-->`: a timed mini mock from the
  shipped bank. Without `min` the time keeps the real exam's pace (`round(n × minutes ÷ questions)`); `kind=lookup` draws the
  findItFast items, 2 minutes each; questions already on the page are never repeated; `ids=` pins items (the build stops if one
  is not shipped). It ends in its own card: score, "There are N more ... in the app", free counts, the Play button
  (`after-mock` or `after-drill`) and "Start again". First mock on a page is `#mm1`, the next `#mm2`.
- `<!--sources` + one line per source `Title | Publisher | https://... | DD/MM/YYYY` + `-->`: the dated "Where these facts come
  from" card. Every fact on a page comes from a line here, read on that date.
- `<!--byline-->`: who wrote it (the makers of Sparkwise, an independent study app, Kodfu Bilisim), not linked to any exam body,
  "Checked <updated>". Required on guide pages, optional elsewhere.
- `<div class="answer"><p><strong>Short answer:</strong> ...</p></div>`: the answer box on B pages.
- `<!--shortmock-->...<!--/shortmock-->` and `<!--noshortmock-->...<!--/noshortmock-->`: copy for the short mock, shown only when
  `SW_SHORT_MOCK_LIVE` is on (off until a release with it is on Play production).

`offer: open` does this: sticky bar "Free to try on Android", app boxes "Free to try · current price on Google Play", the
closing card (`<!--cta-->`) for the meta `exam` (or all exams) with "Free to try: N questions and one full mock exam are free.
The rest unlock in the app: see Google Play for the current price.", no screenshot whose caption names a price, and
`lint_open()`: the build **stops** if the page says "pay once", "paid once", "one-off", "lifetime", "no subscription", "no time
limit", "£x once", uses `{{price:...}}` or `pack:`, contains "official" in its text, has an em or en dash, or has no Play link.

Page shapes:
- **A:** crumb (`<a href="~/free-mock-tests/">Free mock tests</a> › ...`), h1 with the search phrase, a lead of 2 to 3 sentences
  with the real format, `<p class="actions">` with a ghost button to `#mm1` and a Play button (`~play:top-mock`), the free line,
  a short real-format table, an `<!--appcta-->`, the mini mock(s), "what to do with your score", 3 to 5 FAQ (FAQ JSON-LD is
  automatic), a callout to the matching B and C pages, `<!--cta-->`, `<!--sources ...-->`.
- **B:** crumb, h1 as the question, the answer box first, `actions` (ghost to `#mm1`, Play `~play:top-answer`), toc, 3 to 5
  short sections (700 to 1,200 words in all, a table where it helps), an `<!--appcta-->` after the first section, a mini mock
  or drill, 3 to 5 FAQ, callout, `<!--cta-->`, sources.
- **C:** crumb or `parent`, h1, `<!--byline-->`, lead, `actions` (Play `~play:top-guide`), one section per step of the route,
  each ending in a "Next step" line with a link to the practice page and a Play link (`~play:guide-<route>`), one mini mock or
  drill, `<!--cta-->`, sources.

Play referrer positions on these pages: `hero` and `sticky` (automatic), `top-mock`, `top-answer`, `top-guide`,
`inline-<section>`, `after-mock`, `after-drill`, `guide-<route>`, `footer`. The campaign is the page slug (`play_link()`).

## 4. Groundwork built (05/12/2026, this session)

- `tools/build.py`: `offer: open` chrome (`open_cfg`, `OPEN_SCOPES`, `PRICE_SHOTS`), `lint_open`, `minimock` +
  `mock_questions`, `open_sources`, `byline`, `sw_gate` (`SW_SHORT_MOCK_LIVE`), the mini mock CSS in
  `SITES["sparkwise"]["css_extra"]` (other sites' CSS unchanged), "Free guide" in the Sparkwise nav, own `lastmod` for open pages.
  Existing pages change only by the nav item and the stylesheet hash.
- Example pages, each working end to end: A0 `free-mock-tests.html`, A1 `2391-52-mock-exam.html`, B1
  `18th-edition-exam-only.html`, C0 `electrician-exams-guide.html` (all in `src/sparkwise/`).
- `docs/seo-strategy.md`: section "Sparkwise free pages and price wording" so the daily routine follows the same rules.
- Local check: `SPARKWISE=<v13 export> python3 tools/build.py sparkwise` (59 pages) and `python3 tools/linkcheck.py sparkwise`
  (0 broken). Not committed, not deployed.

## 5. Work packages (disjoint files)

Every builder: read this file and `docs/seo-strategy.md` "Hard rules"; work only in your files; never edit `tools/build.py`,
the generated `sparkwise/` folder (the build rewrites it), docs, or another package's files (need a build change? say so in
your report). Build and check with the v13 export (section 1); the site has no test suite. Do not commit, deploy or push. Report:
files written, every source with its read date, facts you could not confirm (left out), links to pages of other packages you
want added (W-Z adds them), and question ids you pinned.

Rules for the words: en-GB, dates DD/MM/YYYY, no em or en dash, never "official", never imply Sparkwise is linked to an exam
body, no logos, no pass promises ("cannot promise a pass"), no fake reviews or invented statistics, no app price or "pay once"
wording, Android only ("Android now; iPhone version not yet available", via `<!--ios-->`), only what the live app does
(section 1), only questions through `<!--minimock-->` or `<!--sample-->` (never type a question), say what varies by centre
and that the reader should ask their centre. Facts only from the awarding body or scheme page opened on the day (City &
Guilds, ECS/JIB, NET, TESP, IET, HSE, GOV.UK, legislation.gov.uk); training centre pages only for prices, named as examples.
Reddit findings may shape what a page answers, never appear as facts.

| Package | Owns (all under `src/sparkwise/`) | Order |
|---|---|---|
| **W-shared** (done) | `tools/build.py`, `free-mock-tests.html`, `2391-52-mock-exam.html`, `18th-edition-exam-only.html`, `electrician-exams-guide.html`, `docs/sparkwise-free-pages-plan-2026-12-05.md`, `docs/seo-strategy.md` section | first |
| **W-A** practice pages | `ecs-health-and-safety-test-questions.html`, `find-it-in-bs-7671.html`, `am2-online-test.html` | parallel |
| **W-U** mini mocks into existing pages | `18th-edition-mock-test.html`, `pat-testing-exam-2377.html`, `ev-charging-exam-2921.html`, `ecs-electrical-safety-unit.html`, `ewa-entry-test.html`, `solar-pv-battery-exam-2922-2923.html` | parallel |
| **W-B1** 18th Edition and 2391 answers | `amendment-4-resit.html`, `2391-52-assessment.html` | parallel |
| **W-B2** ECS answers | `which-ecs-test.html`, `ecs-hse-vs-electrical-safety-unit.html`, `is-the-ecs-test-hard.html`, `ecs-test-online-at-home.html` | parallel |
| **W-B3** specialist and EWA answers | `pat-testing-course-2377.html`, `experienced-worker-assessment.html`, `ev-charging-course-2921.html`, `solar-pv-battery-course-2922-2923.html` | parallel |
| **W-C** guide | `electrician-exams-guide.html` (hub: link each route page), `electrician-exams-guide/apprentice.html`, `electrician-exams-guide/new-to-electrical-work.html`, `electrician-exams-guide/qualified-electrician.html`, `electrician-exams-guide/how-to-prepare.html`, `electrician-exams-guide/all-exams.html` | parallel |
| **W-Z** integration (coordinator or one builder, after all) | `free-mock-tests.html` list; cross-links inside the new pages (section 6); related links in existing `18th-edition-exam.html`, `amendment-4.html`, `ecs-hse-assessment.html`, `inspection-testing-exam-2391.html`, `am2-knowledge-test.html`, `exams.html`, `faq.html`; then the fact check, one build with the live bundle, linkcheck, commit, deploy, `docs/seo-log.md` row | last |

W-U rules: add one `<!--minimock:...-->` block near the existing sample (it skips the sample's questions), a ghost button to
`#mm1` next to the top Play button and a toc entry; change no title, description or price line (the routine measures them and
the price pass comes later); `pack:` pages stay `pack:` pages (their mini mock card already uses the price-free line).

Per builder, locally:
```bash
cd ~/Code/kodfu-apps-site
SW13=<your scratch dir>/sw-v13; mkdir -p "$SW13"
git -C ~/Code/sparkwise archive 3087973 app/assets/content/sparkwise.json content/sparkwise | tar -x -C "$SW13"
SPARKWISE="$SW13" python3 tools/build.py sparkwise      # stops on a lint break, an unknown exam or a missing pinned id
python3 tools/linkcheck.py sparkwise                    # every internal link and #anchor
open sparkwise/<path>/index.html                         # look at it (light and dark, a phone-width window)
```

## 6. Internal links and where each call to action goes

- Every A page: crumb to `/free-mock-tests/`; callout to its B page and the guide route; closing card for its exam.
- Every B page: crumb to the exam page; answer box, then the drill or mini mock; callout to the A page of the same exam and the
  guide route.
- Guide pages: hub links every route page and B4/B9; every section ends in "Next step" (practice page + `~play:guide-<route>`).
- Link map to add in W-Z: A2 ↔ B4, B5, B6, B7; A3 ↔ B1, B2, C4; A4 ↔ `/am2-knowledge-test/`, `/am2-mock-exam/`, C1; A1 ↔ B3,
  `/eicr-codes/`; B8 ↔ U2; B9 ↔ U5, C2; B10 ↔ U3; B11 ↔ U6; C0 ↔ every C page, B4, B9, A0.
- Every Play button goes to the Sparkwise Play listing with the referrer `utm_campaign=<page>--<position>`; nothing links to the
  App Store (iOS is in review).

## 7. Existing pages that still say "pay once" or similar (not changed, by instruction)

Shared chrome in `tools/build.py`: `SITES["sparkwise"]` `sticky_sub`, `appcta_sub`, `pro_line` (lines 241 to 243), screen
captions `08-results`, `24-pat-paywall`, `33-am2-paywall`, `43-ewa-paywall` (252 to 267), closing card (282), `pack_cfg()`
(561, 562, 571, 576, 577), `more_exams_links()` (1636); these reach every older page and the generated `/practice/` pages.
In `src/sparkwise/`: `index.html` (3, 14, 21, 36, 42, 47, 56, 60, 184), `exams.html` (6, 11, 13, 17, 18, 26, 36, 45, 49, 79),
`faq.html` (75), `terms.html` (19), and the "Pro £12.99 once" or "{{price}} once" facts line and FAQ of
`18th-edition-exam-questions.html` (13, 66, 89), `18th-edition-exam.html` (12), `18th-edition-mock-test.html` (13, 81, 105),
`am2-knowledge-test.html` (7, 14, 106), `am2-mock-exam.html` (7, 15, 79, 108, 109, 115), `amendment-4.html` (12),
`bathroom-zones.html` (13, 72), `cable-sizing-voltage-drop.html` (13), `earthing-systems.html` (12),
`ecs-electrical-safety-unit.html` (7, 13, 107), `ecs-hse-assessment.html` (12), `ecs-hse-mock-test.html` (13, 77, 95),
`eicr-codes.html` (13, 121), `ev-charging-exam-2921.html` (7, 13, 147), `ewa-entry-test.html` (7, 14, 109),
`inspection-testing-exam-2391.html` (13, 89, 152), `max-zs.html` (13), `pat-testing-exam-2377.html` (7, 13, 102),
`rcd-protection.html` (12), `safe-isolation-procedure.html` (12, 129), `solar-pv-battery-exam-2922-2923.html` (13, 101),
`surge-protection-spd.html` (13). Line numbers as of 05/12/2026.

## 8. Educated guesses (05/12/2026; the owner may override)

- Script-free mini mocks instead of changing the CSP: the hard rules forbid touching nginx and promise no scripts.
- Mini mock length: a third of the real test at the real pace for the main mock on a page (mirrors the app's planned short
  mock), 5 to 10 for drills; two sets on the ECS page because a 17-question closed-book set takes only 10 minutes.
- Existing pages that already hold a search get a mini mock rather than a second URL; `/ecs-hse-mock-test/` and
  `/am2-mock-exam/` wait until about 10/12/2026 so the routine can read its recent changes.
- The guide is one hub plus five route pages under `/electrician-exams-guide/`; the ECS card and EWA routes are the B4 and B9
  answer pages, so two pages never chase one search. "Free guide" joins the main nav.
- The B1 price table names five centres as examples with the date read; prices come from the centres' own pages
  (`~/Code/sparkwise/docs/rivals-reddit-names-2026-12-05.md`, JOB 2), never from Reddit.
- Builds use the bundle of the version on Play production (v13 today), not the newer committed bundle.
- Pages are not committed by this session; the coordinator commits after the fact check.
- The AM2E v1 format on `/am2-knowledge-test/` (30 questions, 1 hour, "expect the AM2S v1 format") may be out of date: the
  store records say the AM2E listing was corrected to 40 questions in 1 hour 30 minutes on 04/12/2026. A4 (W-A) must check NET's
  AM2E page and the fact checker should look at the older page too.

## 9. W-Z done (05/12/2026, finisher)

- Fact check "Needs a decision" 1 to 3 settled in `tools/build.py`: `MM_BOOK_RULE` gives the mini mock's book sentence per exam
  (ESU: no notes in remote sittings, ask your provider for a centre sitting; AM2: the centre supplies the books; EWA: NAPIT says
  open book, ask your provider); `PACKS["am2"]` sources gained NET's AM2E v1 Full Candidate Checklist. The generated ECS HS&E
  topic practice pages no longer say "no app or website can show you" the real questions (the ECS prints its bank).
- ECS remote ID (read 05/12/2026): the ECS Online Assessment Service page and the delegate guide (2022-08) say passport or UK
  photo driving licence; the Remote Invigilation "What is needed" page also accepts an existing ECS card. `/ecs-test-online-at-home/`
  says exactly that, all three sources in its card.
- `/free-mock-tests/` lists every practice page (12 timed, 11 answer pages); the section 6 link map is in place; older pages
  `18th-edition-exam`, `amendment-4`, `ecs-hse-assessment`, `inspection-testing-exam-2391`, `am2-knowledge-test`, `exams`, `faq`,
  `eicr-codes` and the W-U pages link the new ones. Content sections of the new pages that had no route to the app end in a
  "Next step" Play line (`inline-<section id>`).
- v16 check (not deployed): building against the app repo's committed v16 bundle works; no `richQuestions` item is shown or
  counted (the site would count 3,914, the `questions` key only). When the site moves to v16, decide whether counts should add
  the rich items the app shows.
