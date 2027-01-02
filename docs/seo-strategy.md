# Conversion strategy and daily routine (Kodfu UK app sites)

Owner decision 27/11/2026: **conversion is the only goal** ("bizim yegane hedefimiz dönüşüm,
sistemi buna göre kurgula"). A site, page or change is judged only by the installs and purchases it produces, never by
traffic, impressions or rankings on their own. SEO is the way people arrive; the page's job is to send them to the app.
For Bluebell, HiVis, Burnerwise and FareBack that means the Play listing (Play installs and Pro purchases). **For
Sparkwise (owner decision 14/12/2026: "şimdi web sitesi sadece google play uygulamasına yönelik, bunun biz webden de
satışına yönelik yapmamız lazım, onun için siteyi baştan sona düzenle") it means two routes:** the browser version at
`https://app.sparkwiseapp.co.uk/` (browser starts and web purchases through Stripe) and the Play listing (Play installs
and purchases); see "Sparkwise: two routes" below. A daily scheduled task
(`kodfu-apps-seo-gunluk`) works on this with full authority and never asks the owner. This file is what
that routine reads first on every run. The order of work is "What to work on" and "Backlog" below; a monthly review in
`docs/seo-reviews/` replaces that order only if it is dated later than it (the reviews of 02/12/2026 and 01/01/2027 are not: the January one was written together with them). The run log is
`docs/seo-log.md`.

## Sites and goals

| Host | App (Google Play) | Goal | Weight |
|---|---|---|---|
| `https://sparkwiseapp.co.uk/` | Sparkwise `com.kodfu.sparkwise` (12 exams since 1.2.0: 18th Edition C&G 2382-26, ECS HS&E, 2391-52/-50/-51, AM2 knowledge, EWA entry test, PAT 2377, EV 2921-34, ECS ESU, solar PV 2922 + battery 2923) | Two routes since 14/12/2026: browser starts and web purchases (Stripe) plus Play installs → an unlock: 18th Edition + ECS HS&E £12.99, one exam £7.99 or £9.99, All exams £24.99 for 1 year, the same price on both routes. The only app with a sale (25/11/2026). | **Lead: most runs** |
| `https://bluebell.kodfu.com/` | Bluebell `com.kodfu.bluebell` (Life in the UK Test) | Play installs → Pro (£6.99). Very crowded market: win high-intent long-tail searches. | Second |
| `https://hivis.kodfu.com/` | HiVis `com.kodfu.hivis` (CITB HS&E test for the CSCS card) | Play installs → Pro (£5.99). Test-level and topic practice searches. | Third |
| `https://fareback.co.uk/` (fareback.kodfu.com 301s here since 29/11/2026) | FareBack `com.kodfu.fareback` (Delay Repay claims; live rail data since 27/11/2026) | Play installs → Pro (£12.99 a year). Full rail passenger-rights site since 28/11/2026: one page per train company and per right. | Raised 08/12/2026 (owner: the site is how people find FareBack, see "Owner 08/12/2026" below); still after Sparkwise |
| `https://burnerwise.kodfu.com/` | Burnerwise `com.kodfu.burnerwise` (ACS gas CCN1 theory; Android only; public on Google Play since 09/12/2026, 1.1.0) | Play installs → Burnerwise Pro (£9.99 for 1 year, does not renew). Conversion site since 03/12/2026; Play buttons live since 10/12/2026: see the Burnerwise section. | Fourth, after HiVis |
| `https://tickover.kodfu.com/` | Tickover: **unpublished 27/11/2026**, to be re-released by another company | None. Keep the pages up, do not invest. | — |

Search Console (account `info.kodfu@gmail.com`): `sc-domain:sparkwiseapp.co.uk` and URL-prefix
properties for the `*.kodfu.com` hosts (`https://burnerwise.kodfu.com/` added 03/12/2026, verified by the HTML file, sitemap submitted). Keyword research and competitor notes from the store
side: `~/Code/sparkwise/store/sparkwise/aso.md` (Sparkwise, own repo since 03/12/2026; its prices and decisions are in `~/Code/sparkwise/AGENTS.md`), `~/Code/exam-apps/store/<brand>/aso.md` (Bluebell, HiVis), `~/Code/burnerwise/store/burnerwise/aso.md` (Burnerwise, own repo since 29/12/2026), `~/Code/fareback/store/aso.md`.

## Measuring conversion

Every Play link on the sites carries an install referrer
`&referrer=utm_source=<site>&utm_medium=site&utm_campaign=<page-slug>&utm_content=<position>`
(built by one helper in `tools/build.py`; scheme in `docs/deployment.md`). **What Play really shows** (read 14/12 to
22/12/2026): Statistics has a UTM view, but it puts all our campaigns together as "Other", so no page or button can be read
there; it gives a site total only. **Listing visitors and the listing rate** are on the app's "Store listings" page (`.../app/<id>/store-listings`, last 28 days; found 29/12/2026). Orders and financial reports show purchases. Search
Console shows how many people reach each page. The weakest step is where the work goes.

**Sparkwise is measured on the site itself (owner decisions 20/12 and 22/12/2026: anonymous, but "nerelere tıklıyor ne
yapıyor bunu görmem lazım"; numbers from 20/12/2026, clicks and reading from 22/12/2026).** Read
https://vantage.kodfu.com/app/sparkwise-site. The owner signs in once in the browser the routine uses and the session does
not expire; **if a sign-in page shows, never type a password: log "Vantage not readable" and go on with Search Console.** It shows
visits per day, landing pages, sources, devices, every click by page and area, button presses by route (browser or
Play), page and position, free practice use, how far people read, each visit as a line of steps (through the one-time `hop` link id
also in the browser version), and **site press → browser start → web sale per `utm_campaign`** (`<page>--<position>`).
**Every Sparkwise run reads it before choosing the job, and before changing a page reads that page's row** in "Okuma" (do
people reach the buttons? a page read to a quarter by most visitors needs its offer higher, not more text), its list in
"Nereye tıklıyorlar: sayfa sayfa" (a link that takes many visitors away from a selling page, or a menu item nobody uses,
is a finding) and the visits that landed on it ("Ne yapıyorlar", filters "Hiç tıklamadan çıkan" and "Uygulamaya geçen").
Read the same page again when its reading is due. **Never write sales or install numbers into a repo file** (this repo is
public): log "up", "down", "no change" or a rate. Our own visits, robots and opted-out browsers (Global Privacy Control, Do
Not Track) are not in the numbers. Stripe and Vantage `purchase_success` stay the total check. How it is built:
`docs/deployment.md`, "Site tracking".
The other brand sites have no tracking: Play Console's referrer and Search Console only.

## What to work on (order since 23/12/2026, until a later monthly review)

**Where Sparkwise is stuck (Search Console 27/11 to 20/12/2026, read 22/12/2026).** Not indexing: every important page is
indexed. Not click-through: on page 1 people click (`/ewa-entry-test/` 15%, home 10%). It is **ranking**: the searches with
exam intent sit mostly between 40 and 90 (page averages: "ecs ..." about 400 impressions at 35 to 69, "18th edition ..." 36
to 77, 2391 52 to 73, 2377 35 to 44), on a four-week-old domain with one linking site besides Google Play (Links report: 31
external links, 30 from google.com, 1 from kodfu.com). Two clusters win: the EWA entry test family (24 of 66 clicks) and the
home page (18). Three facts every run must know:
- **A new page's first 5 to 9 days prove nothing.** Google shows it for about a week, then many go silent while still
  indexed: 12 of the 21 pages published on 05/12 had no impression at all from 17 to 20/12. Never judge or retitle on that week.
- **A change counts from the day Google crawls it.** `/2391-52-mock-exam/`, `/pat-testing-course-2377/` and
  `/ev-charging-course-2921/` were last crawled on 06/12, so titles changed on 12 and 20/12 have never been shown.
- **Most impressions of the topic guides cannot be won by a title.** `/rcd-protection/`: 582 impressions, only about 110 from
  searches Google names, at 52 on average; the rest are rare searches it does not name, most likely pasted exam questions.

**Choosing the day's job, in this order:**
1. **Something broken:** a failed build, a page not 200, a new "not indexed" reason, a sentence on a page that is no longer true.
2. **A reading that is due** ("Readings due" below): keep, revert or set a new date, and write the verdict in the log. If the
   verdict needs a change on the page, that change is the day's job; if not, go on to 3.
3. **The top open item of the Backlog** whose page is not frozen. Conversion leaks that Vantage shows (many landings, few
   presses, or most readers gone before the offer) go to the top of it.
4. **Nothing fits: change nothing.** Log what was read and stop. A quiet run is a good run.

**Never the day's job on its own:** trimming a description, swapping words in a title, a new `updated` date, one more link. Do
them together with real work on that page. **A title is the job only if** the page's average position over 28 days is 10 or
better, it has 100+ impressions, and named searches it really answers sit in the top 10 with a CTR under 2%.

**What counts as real work on a page**, best first:
- the thing the searcher came for, on the page itself. For "mock exam", "mock test" and "exam questions" every page that ranks
  on Google UK is a mock you can sit there (read 20 and 22/12/2026), so the app's free Mock 1 goes on the page
  (`<!--minimock:<exam> appmock=1-->`, near the top, title and h1 say "mock exam"; never more than the app gives free);
- the missing part of an answer for a page at 8 to 30 on a named search, from a primary source;
- one owner per search: say on each page what its job is and link to the owner with the searcher's words. Merging and a 301
  are proposals for a site session (`docs/deployment.md`, "Moved Sparkwise pages");
- **a new page only for one narrow search a candidate types close to the test** (an exam or a named part of it, its questions,
  its mock, a format or rule question; models `/ewa-entry-test/`, `/2346-04-experienced-worker-entrance-test/`) **and only when
  Search Console shows the search with 10 or more impressions and no page of ours answers it.** No more broad topic guides
  (owner 12/12/2026); the existing ones stay and link to the niche pages.
**Longer is not stronger** (owner 26/12/2026): real work follows "Sparkwise page pattern" below and leaves the page shorter or as long as it was.
High-intent searches come before informational ones; pages lead with the practice. The words
candidates use per exam: `~/Code/sparkwise/docs/electrician-exams-research-2026-11-27.md` §3 and the `aso.md` files above.

**Which brand, by week** (agent's guess 23/12/2026 inside the owner's weights: Sparkwise most runs, FareBack raised 08/12/2026):
five days Sparkwise (Monday starts with the weekly tables), one day FareBack (about 19,000 impressions in 28 days at position
18.7 and only 36 clicks: the largest unused demand of all the sites), one day HiVis and Bluebell in turn (HiVis 1,320
impressions and no click at 38.6; Bluebell 131). Once a month that day is Burnerwise. A due reading of any brand comes first.

### Backlog (one list, top first; the routine removes what is done and adds what the weekly tables show, with its evidence)

| # | From | Page and job | Evidence | Expected |
| --- | --- | --- | --- | --- |
| 3 | after the reading of 16/01 | One owner per "ecs" search: "ecs test / exam / assessment" = `/ecs-hse-assessment/`, card types = `/which-ecs-test/`, mock and practice test = `/ecs-hse-mock-test/` (Mock 1 on it since 26/12) | read 26/12: 380 impressions at 54.4, no click; `/which-ecs-test/` gets 129 of them at 50.8, also for "ecs exam" (17.6) and "ecs test" (19.4); the assessment page 63 at 50.5 | Fair; hard competition |
| 5 | 03/01, after its reading | `/pat-testing-exam-2377/`: the app's Mock 1 (50 questions) in place of the 17; the course page keeps "do you need it" | "test2377", "2377", "2377-77": 41 impressions at 43; Google UK shows only playable mocks | Fair |
| 6 | January, page by page, after its reading | The year in titles: 25 pages say "2026" in the title (`grep -rE "^title:.*2026" src`). Read the facts of the page again, then write 2027 or leave the year out, as part of other real work on that page. "A4:2026" and "Code of Practice 2026" are names and stay. The footer of every page says "© 2026" (`foot_close` in `tools/build.py`): change it with the first release of each site | read 31/12/2026: 7 of them are Bluebell and HiVis, 4 FareBack, the rest Sparkwise | Small, but an old year in a result looks out of date |
| 7 | after the readings of 13/01 | Mock 1 of 2922 and 2923 on the solar exam page, of 2391-50 on `/inspection-testing-exam-2391/` | solar exam page 3 impressions ever; "2391 mock exam" 69 | Only if the 23/12 pages moved |
| 9 | after the readings of 13/01, on a HiVis day | HiVis `/citb-mock-test/`: a longer mock near the top in place of the 10 questions, never more than the app gives free (check that first) | read 25/12: page 31 impressions at 69; "health safety and environment test", "hs&e test", "h&s test" 41 to 69 impressions each at 40 to 61; no HiVis click yet | Only if the 23/12 mock pages moved; hard competition |
| 10 | after the reading of 13/01 | AM2 pass mark wording on `/am2-online-test/`, `/am2-mock-exam/`, `/electrician-exams-guide/all-exams/`: say it as `/am2-knowledge-test/` does since 26/12 | an older NET page (`/am2s-section-e-assessment-of-applied-knowledge/`, last changed 2020) gives 21 of 30 for the AM2S; NET's current pages and manuals give none | Small, but true everywhere |
| 11 | page by page, after its reading | Name the AM2P and AM2SN v1 where a list still stops at "AM2, AM2S and AM2E". `/am2-practical/` after 12/01 (a separate app: never say it covers these two); `/` after 03/01 (exam tile, FAQ); `/electrician-exams-guide/` after 04/01 (link list; its AM2S v1 sentence is for England); `/am2-mock-exam/` after 13/01 (two FAQ answers); the h2 and contents line of `/am2-knowledge-test/` after 16/01 and of `/am2-online-test/`; the `what=` of the `am2` pack in `tools/build.py` (the closing box on every AM2 page) after 16/01; "Level 3 with the AM2" in the description of `/electrician-exams-guide/new-to-electrical-work/` | the other lists were done on 26/12; `/am2-knowledge-test/#format` and `#am2p` explain both versions | True everywhere; first searches for "am2p" and "am2sn" |
| 12 | after the reading of 12/01 | `/am2-practical/`: one line with a link to `/am2-fault-finding/` ("AM2 fault finding practice"), beside its fault finding section (`/am2-mock-exam/` and `/am2-knowledge-test/` have it since 28/12) | the trainer is new (26/12) and is linked only from the pages that were not frozen | Small, but its nearest neighbour |
| 8 | when a primary source is found | "Is RCD protection a legal requirement?" on `/rcd-protection/` (HSE's standards page does not say; try the HSR25 memorandum) | asked in searches | Small |

Descriptions over 160 characters, to fix only while working on the page: `/18th-edition-exam-only/`,
`/ecs-hse-vs-electrical-safety-unit/`, `/eicr-codes/`, the `/electrician-exams-guide/` sub-pages, `/exams/`,
`/experienced-worker-assessment/`, `/is-the-ecs-test-hard/`. A skills scan page (EWA) only if Search Console shows the search
10 times: TESP holds the top three results.

### Readings due (a page here is frozen until its date; do not change it before unless it is broken)

First look at "Last crawl" in URL inspection: if Google has not crawled the page since the change, request indexing and set the
date 14 days after the crawl. No verdict under 50 impressions: write "too little data" and a new date, once; after the second
time keep the change and close the line. Verdicts: **keep** (clicks or position better, or no clear difference), **revert the
title only** (impressions or CTR fell at the same position).

| Due | Page or pass | Read |
| --- | --- | --- |
| 16/01 | `/experienced-worker-assessment/` title 16/12, second and last time | read 30/12: too little data. 17 to 29/12: 2 clicks / 46 impressions / 18.8, against 3 / 75 / 22.2 on 01 to 15/12; "experienced worker route" 62 on one impression (was 42.8 on 14), so its named searches have nearly stopped. Last crawl 29/12. The part "Is there an experienced worker test?" (26/12) is read the same day, below |
| 03/01 | both 20/12 passes, without `/max-zs/` and `/cable-sizing-voltage-drop/` (read on 28/12, new titles, see 18/01) | the 16 topic pages (5 to 9, no clicks), `/ecs-test-online-at-home/` "ecs exam" (7.0), `/which-ecs-test/` "ecs card" 55, "types of ecs cards" 80, "ecs managers card" 24, `/18th-edition-mock-test/` "18th edition mock exam" 68 and "practice exam" 76, "2391 52 mock exam" 66, "rcd socket bs number" 11, "difference between pme and pnb" 11, "am2s" 84, "am2e" 64, "2377" 39, "2377-22" 24, "18th edition course online free" 79, brand: 3rd for "sparkwise", not in the top 8 for "sparkwise electrical"; Vantage `mock_answer` and presses on the mock pages |
| 04/01 | whole site and `/ewa-entry-test/`: the fall that started about 20/12 | read 28/12, 7 days against the 7 before: site 13 clicks / 1.62k / 41.2 against 37 / 1.67k / 29.2; `/ewa-entry-test/` 6 / 50 / 19.3 against 11 / 56 / 6.4. It started before the short pages of 26/12, over Christmas, and other pages fell too (`/earthing-systems/`, `/pme-vs-pnb/`), so nothing was reverted. Back to about 30 and 6? If the site is back and this page is not, open its question folds first |
| 04/01 | `/electrician-exams-guide/` title 21/12 | "electrician tests" (was 64) |
| 05/01 | `/2346-04-experienced-worker-entrance-test/` (new 15/12), HiVis `/book-citb-hse-test/`, Bluebell `/book-life-in-the-uk-test/`, `/2391-52-assessment/` description 22/12, first links reading | under 10 for "2346-04"? first clicks? new linking sites? |
| 07/01 | FareBack `/split-tickets/` title 17/12 | CTR over 1% at the same position (28 days to 30/12: 2 clicks / 1,025 / 9.3) |
| 22/01, or 14 days after the crawl | FareBack company pages: fare picker at the top, button after the result (`after-calc`), descriptions say "Pick your fare and delay, see the amount" (01/01/2027; titles and h1 as they were) | before, 28 days to 30/12 (clicks / impressions / position): GWR 1 / 2,060 / 9.9, Northern 0 / 1,910 / 8.8, Avanti 0 / 1,550 / 11.7, TPE 2 / 1,400 / 9.8; "gwr delay repay calculator" 31 at 7.6, "gwr delay repay rates" 25 at 8.3, "delay repay gwr how much" 11 at 7.2, "avanti delay repay amounts" 13 at 11.3. Only these "how much" searches can click: the portal searches belong to the company. Why: `docs/seo-reviews/2027-01.md` |
| 23/01, or 14 days after the crawl | FareBack `/delay-repay-calculator/`: working fare picker at the top (from 15 or from 30 minutes, ticket, delay, fare), button after the result (`after-calc`), new description (02/01/2027; title, h1 and URL as they were) | before, 28 days to 31/12: 2 clicks / 373 impressions / 15.4, but its named searches are few and far back ("how is delay repay calculated" 73, "delay repay calculator" 64.5, "delay repay checker" 82, 4 to 6 impressions each), so most of the 373 are searches Google does not name. Is "delay repay calculator" nearer, and are there more clicks? Read it with the company pages of 22/01 |
| 08/01 | `/earthing-systems/` title 18/12 | it stood at 10 to 15 on 14 to 16/12, fell to 29 the day before the change and to 36 to 77 on 18 to 20/12: if it has not recovered, restore the old title |
| 09/01/2027 | App Store button beside Google Play on every page (released 26/12) | Vantage, 27/12 to 08/01: `click` with `to` = `apps.apple.com` by page and area, against `cta_click` with `route` `play` and `web`. Did browser starts from phones fall? Freezes no page |
| 09/01/2027 | `/2366-exam-350-351/` (new 26/12, indexing requested the same night) | crawled and indexed? "2366-351 practice questions", "2366 exam 351", "2366-350"; Vantage: `mock_answer`, `cta_click` `web` from this page. Its Google Play button came on 29/12 (Android 1.6.0): count browser presses up to 28/12 apart. Too little data is likely: then 23/01 |
| 12/01 | `/am2-practical/` (new 22/12), second and last time | read 29/12: indexed, 0 clicks / 10 impressions / 17.6, "am2" 1 impression: too little data; Vantage not readable. Presses on its box without fewer browser starts on the AM2 pages? Its Google Play button came on 27/12: count browser presses up to 26/12 apart |
| 14/01 | `/ecs-electrical-safety-unit/` Mock 1, title and h1 (23/12) | "ecs electrical safety unit assessment mock test" (55), "esu test" (63), page 80 impressions at 33.8 with 2 clicks; Vantage: `mock_answer`, presses `after-mock` against `top` |
| 16/01 | `/ecs-hse-mock-test/` Mock 1, title and h1 (26/12) | before, 13 to 24/12: page 1 / 65 / 51.2; "ecs mock test" 55.5, "ecs practice test" 72, "ecs test questions" 80 (1 to 3 impressions each); Vantage: `mock_answer`, presses `after-mock` against `top-mock` |
| 16/01 | `/ewa-entry-test/` (26/12, owner's order): Mock 1 with a score for each part, PDF, who sits it, before and after, new description; title and h1 as they were | before, 28d to 24/12: "ewa entry test questions and answers pdf" 4.3, page 9.6; Vantage: `mock_answer`, visits with `utm_source=sheet-pdf`, presses `after-mock`. **Made short the same evening:** 5,562 visible words to about 330, one question at a time (`click` to `#mm1-qN` shows how far people get), no button row at the top any more, so compare all presses per visit, not `top`. If the page falls under position 15 for its searches while others hold, open the folds with the questions again first |
| 16/01 | answer sections of 26/12: `/experienced-worker-assessment/` (`#is-there-a-test`, `#evidence`), `/am2-knowledge-test/` (`#pass-rate`, `#am2p`), `/inspection-testing-exam-2391/` (`#how-hard`, `#am2-or-2391`, `#new-tester`, `#after-a-fail`), `/18th-edition-exam/` (`#how-hard`; page short since 26/12 evening, this section still open on it), `/electrician-exams-guide/new-to-electrical-work/` (`#career-change`) | "experience worker test" (29), "am2 pass rate", "how hard is the 2391", "how hard is the 18th edition exam", "am2p": shown at all? |
| 16/01 | `/am2-fault-finding/` (new, released 26/12, owner's order: tools people pass on) | indexed? "am2 fault finding", "am2 fault finding practice"; Vantage: visits with no search referrer, `click` to `#fault-N`, presses on "Name the fault", "Check my answer to fault N", "Copy result" and "Share" and to `wa.me`. Rebuilt short the same evening (one step at a time), so the long version has no reading of its own |
| 16/01 | `/which-electrician-route/` (new, released 26/12, owner's order: tools from what people really ask) | indexed? "which electrician route", "how to become a qualified electrician", "electrician route"; Vantage: page views against "Show my route" (finished), "Copy this answer" and "Share", presses `answer` to the browser and to Play, visits with no search referrer |
| 14 days after its crawl | `/practice/ecs-hse/manual-handling/` title 12/12 | last crawl was 29/11; indexing requested 26/12; no impression since 12/12 |
| 18/01 | `/amendment-4/` short, 8 A4 questions one at a time (28/12; title, description and h1 as they were) | before, 15 to 27/12: 1 click / 96 impressions / 15.9. "bs 7671 amendment 4" (135 impressions at 26.6 in all) has shown nothing since 16/12: back? "bs7671 amendment 4 pdf free download" 38 (its answer is in the FAQ fold: if it gets 10 impressions, open it). Vantage: `mock_answer`, `click` to `#mm1-qN`, presses `after-mock` against the old `top-a4`, `inline-glance`, `inline-a4` |
| 21 days after the release (18/01 if it goes out on 28/12) | `/max-zs/` and `/cable-sizing-voltage-drop/`: titles, descriptions and h1 say "calculator" (28/12, owner's order) | before, 28 days to 26/12: `/max-zs/` 1 click / 124 impressions / 46.0 ("zs values" 77, "max zs values" 69, "max zs table" 75, "max zs calculator" 62); `/cable-sizing-voltage-drop/` 0 / 333 / 77.0 ("cable calculations bs7671" 87, "volt drop calculations uk" 94, "voltage drop calculations uk" 92, "bs7671 cable sizing" 82, "niceic cable calculator" 47). Shown for "calculator" searches now? Vantage: "Work it out" |
| 05/01 | "Crawled, not indexed", first seen 31/12: `/18th-edition-readiness-test/`, `/18th-edition-calculations/`, `/18th-edition-revision-plan/`, `/r1-r2-zs-calculation/`, `/support/` | all crawled 29/12, one day after the release of the first four, so nothing was changed. Still out on 05/01? Then look at what they share with the pages beside them |
| 21 days after the release (18/01 if it goes out on 28/12) | `/free-electrical-tools/`, `/r1-r2-zs-calculation/`, `/18th-edition-revision-plan/` (new 28/12) | indexed? "zs calculation", "how to calculate zs", "r1 r2 calculation"; "18th edition revision" (55, on `/18th-edition-exam/`), "18th edition revision plan"; "electrical calculators". Vantage: which tool people open from the hub, visits that go from the plan to the readiness test |
| 19/01, or 14 days after its crawl | `/ev-charging-course-2921/`: title, description and h1 on entry, cost and online, new section "Can you do the 2921-34 online?" (29/12) | before, 26/11 to 27/12: 0 clicks / 65 impressions / 12.8 ("city and guilds electric vehicle charging" 5; "ev charging course online", "virtual ev charging course", "2921-34 course", "ev charger qualification" 1 each); exam page 0 / 14 / 7.2. First clicks? Does the exam page keep the mock and exam searches? |
| 17/01 | `/rcd-protection/` short, with six RCD questions one at a time (27/12; title, description and h1 as they were) | before, 14 to 25/12: 1 click / 477 impressions / 19.1; "rcd socket bs number" 21 (its table is a fold now: if it falls under 30 while others hold, open that fold first); Vantage: `click` to `#q2` and on, presses `after-questions` against the old `inline-rcd` and `inline-bs` |
| 13/01 | Mock 1 on `/am2-mock-exam/`, `/ev-charging-exam-2921/`, `/2391-51-exam/` (23/12) | shown at all? "am2 mock exam" (56), "2921-34 ...", "2391-51" (56); Vantage: `mock_answer`, presses `after-mock` against `top` |
| 21/01, or 14 days after its crawl | Bluebell `/guide/`: BRP and BRC taken off the accepted ID, year out of title and description (31/12) | before, 28 days to 29/12: 0 clicks / 134 impressions / 22.4, nearly all since 15/12 ("life in the uk test booking" 8.2, "how to book life in the uk test" 13.4, "life in the uk test fee" 6.2, "life in the uk test what to bring" 10.7); last crawl 14/12, indexing requested 31/12. Shown for "brp" searches? The booking and fee searches belong to `/book-life-in-the-uk-test/` (18 impressions at 52.5): look at both on 05/01 |

## Hard rules (owner conventions; breaking one is a failed run)

- **Sparkwise: two routes (14/12/2026).** Wherever a Sparkwise page offers Google Play it also offers the browser version,
  browser first: a `btn play` button always stands as a pair with "Start in your browser" (`sw_two_routes()` adds it, so
  write fragments with the Play button only), a Play text link always has the browser route beside it, and the header and
  sticky bar carry both. iPhone, iPad and computer visitors are never left with only a Play button. Copy never assumes "the
  app" means an Android download ("on Google Play or in your browser"); pages whose search intent is "online" or "at home"
  lead with the browser version. A purchase unlocks only the version it is made in (browser or Play) and progress does not
  move between them; never say otherwise. The App Store button stands beside every Google Play button since 26/12/2026 (made by the build, `docs/deployment.md`, "App Store"): never write one, and never promise on an iPhone what `SW_IOS` does not have (an exam that is missing there gets no App Store button).

- **`/am2-practical/` is another company's app** (Sparkwise AM2, Granta Intella Ltd, owner 22/12/2026): never put Kodfu's name on it, and
  switch its buttons only as `docs/deployment.md`, "Sparkwise AM2", says. It may be tuned like any other page; its price and numbers
  come from `AM2_FACTS`.
- Never imply official status; no logos; never copy BS 7671, the Life in the UK handbook, CITB/ECS/City &
  Guilds question banks or official text. Questions shown on the sites come only from the apps' shipped
  bundles (`~/Code/sparkwise/app/assets/content/sparkwise.json`, `~/Code/burnerwise/app/assets/content/burnerwise.json`, `~/Code/exam-apps/app/assets/content/<brand>.json`); ids marked `verify: true` in
  those repos' `content/` are never published (the build drops them). Write any new questions in
  the app repo's content workflow, not on the site.
- Every factual claim (regulation numbers, exam format, fees, pass marks, Delay Repay rules) must come
  from a primary or clearly authoritative public source, linked or recorded in the commit message.
  Uncertain facts are worded cautiously or left out. Never promise a pass.
- Brand disclaimer at the foot of every page, whole (the build adds it), and a notice above it, short on short pages; en-GB, UK spelling, dates DD/MM/YYYY.
- No cookies and no third-party scripts, analytics or trackers on any site. Scripts are allowed on the Sparkwise site only, our own
  and from the site itself: its counter (`assets/v.js` from `tools/vantage-site.js`, owner decision 20/12/2026, sending to
  Vantage), and on a tool page one small script for that tool, on that page only (2026-12-26: the coordinator's reading of the
  owner's order for tools people share; the owner may overrule it). A tool script stores nothing and sends nothing, the page must
  work without it, and it is listed in `TOOL_JS` in `tools/build.py` and by its full address in the vhost CSP; today that is
  `tools/am2-fault.js` for `/am2-fault-finding/` and `tools/route-checker.js` for `/which-electrician-route/`, `tools/max-zs.js` for `/max-zs/` and
  `tools/voltage-drop.js` for `/cable-sizing-voltage-drop/` (27/12/2026), `tools/ohms-law.js` for `/ohms-law-calculator/` and
  `tools/calc-practice.js` for `/18th-edition-calculations/` (28/12/2026). Never add any other script, change what the counter sends, or put one on another
  brand without the owner. `script_guard()` and the CSP stop anything else. Copy never claims "no tracking" or "no analytics" on Sparkwise; its privacy page says what is counted.
  Since 20/12/2026 the counter also warms the browser version's files ("Instant start", owner: the browser version must
  come up at once): after interest it opens `https://app.sparkwiseapp.co.uk/warm.html` in a hidden frame, the one frame the
  CSP allows (`frame-src` exactly that page, checked by `script_guard()`). Never on the page's load, never with Save-Data
  or on 2G/3G; it adds nothing to the page's first paint. Details: `docs/deployment.md`, "Instant start".
- Privacy and terms pages: change only to fix a factual error, and move "Last updated".
- Keep `googleea66026b8981bf38.html` (Search Console verification) and FareBack's `id="delete"`.
- Do not change DNS, Cloudflare settings, nginx vhosts, the server, the apps, store listings or the
  GitHub Pages setting. Publishing is only `python3 tools/build.py` → commit → `deploy/deploy.sh <app>`
  → `deploy/deploy.sh check` → `git push origin main` (see `docs/deployment.md`).

## Owner reminders (report, do not act)

- GitHub Pages switch-off: after Google has approved the 27/11/2026 Play privacy-URL changes and the
  1.1.0 / FareBack 1.0.1 updates have been out about a week (≈ from 05/12/2026), the coordinator turns
  Pages off. The routine only reports when that point looks reached.

## Sparkwise: two routes (owner decision 14/12/2026)

Recorded in `~/Code/sparkwise/AGENTS.md`, "Owner decisions", 14/12/2026; replaces, for Sparkwise, the 27/11/2026 rule that
pages send visitors only to the Play listing. What it means on the site (built 14/12/2026, `docs/seo-log.md`):
- **The exam travels with the visitor (owner 20/12/2026, "Smooth web").** Every browser link on a page about one exam carries
  `exam=<the app's exam id>` after its `utm_*` tags (`web_link()`), so the browser version does not ask again which exam;
  Google Play links stay as they are. Ids are the app's own, read from `~/Code/sparkwise/content/sparkwise/manifest.<id>.json`;
  an unknown id stops the build (`sw_check_exam()`). Which exam: meta `app-exam: <id>` (or `none`), else the free page's
  `exam`, else the pack's first exam, else `nav: exam`/`a4` = `bs7671`, `nav: ecs` = `ecs-hse` (`sw_page_exam()`). No exam:
  home, `/exams/`, `/faq/`, `/practice/`, privacy, terms, the guide (`nav: guide`), `/free-mock-tests/`,
  `/ecs-hse-vs-electrical-safety-unit/`. Pinned by meta: `/2391-51-exam/` and `/eicr-codes/` `cg2391-51`; the BS 7671 topic
  guides (`nav: -`) `bs7671`. Two-exam products use the exam the page is about, else the first (2391 page `cg2391`, solar and
  battery `cg2922`). A new exam page: check its `exam=` in the built links. Since 22/12/2026 a button about one exam on a page
  with no exam of its own carries that exam too: write `~play:<position>@<exam id>` (or `exam:` in an `<!--appcta-->` box); the
  button after a mini mock or a look-up drill gets the exam of its questions from the build. Buttons about several exams stay without.
- **Buttons:** "Start in your browser" then "Get it on Google Play" (a button labelled "<lead>: Sparkwise on Google Play"
  becomes "<lead> in your browser" and "Get it on Google Play"); sticky bar "Start in browser" and "Google Play" (since the 14/12 conversion design). Both links
  carry the page and position (`web_link()`, `play_link()`). No script changes the page, so the order is the same on Android.
- **Prices:** one price per unlock for both routes. Source of truth: `~/Code/sparkwise/config/sparkwise.json` (`PRODUCTS`,
  Play `1y`) and `~/Code/sparkwise/web/shop/shop.json` (the shop; its deploy refuses a price that differs from the config).
  **When a price changes**, the app repo changes first (config, stores, `shop.json`, terms of sale), then on this site
  `PRO_PRICE`, `ALL_EXAMS_PRICE` and `PACKS` in `tools/build.py` and any price typed in `src/sparkwise/*.html` (grep `£`);
  `sw_price_guard()` stops the build until the site matches both. Free pages (`offer: open`) stay price-free.
- **Facts the copy may use** (from `~/Code/sparkwise/docs/web-sales.md` and the terms of sale): sold by Granta Intella Ltd,
  paid on Stripe's page by card, or by Apple Pay or Google Pay where the visitor's device offers them (wallets depend on the
  device and browser: the live test of 20/12/2026 saw only card on a computer, so never promise the wallets flatly); 1 year of access, does not renew; a licence code (SW-XXXX-XXXX-XXXX)
  shown after paying and on Stripe's receipt restores access in any browser or device ("Enter a licence code"); lost code:
  hello@grantaintella.com; web purchases unlock only the browser version and store purchases do not unlock it; progress is
  kept in that browser; "needs a recent web browser". Not stated anywhere, so never claim: which browsers are supported,
  offline use of the browser version.
- **Structured data:** home `SoftwareApplication` has `operatingSystem` "Android, iOS, Web browser" and both store addresses, plus a `WebApplication`
  node for the browser version (free offer, no ratings).

## Sparkwise page pattern: short pages, the tool or the answer first (owner 26/12/2026)

> **All Sparkwise pages are short since 26/12/2026, except the ones below; the daily run may edit them again, in this pattern.**
> Still long, and waiting for a reading first: `/electrician-exams-guide/` (04/01),
> `/am2-mock-exam/` (13/01). Take the reading and write it down, then shorten the page with the steps under **How** and compare it. `/am2-practical/` (12/01) belongs to the
> separate app and is with another agent; `/privacy/` and `/terms/` stay as they are.

Owner 26/12/2026, after `/am2-fault-finding/`: "aşırı metin ağırlıklı ve çok uzun bir sayfa ... biz genel olarak ayarı kaçırdık bence bu
web sayfalarında her yerden bilgi fışkırıyor" (far too much text, on the whole site). This replaces the long pattern of 14/12/2026; his
two points of that day stay: sparkwiseapp.co.uk is the storefront, and the design works for conversion.

**The rules, for every page that is new or gets real work:**
1. **First phone screen (375 x 812):** h1, at most one sentence, and the tool or the short answer itself. No contents box, no button
   row, no notice above it.
2. **Words a visitor sees without opening anything** (the tool not counted): about 300 on a tool page, about 700 on an information
   page. The build stops at 400 and 800 (`tools/page_words.py`): a quarter over the aim is room for a format table or a search
   phrase that must stay readable, not a new aim. At most five visible blocks (h2).
3. **Fold what only some readers need:** a closed `<details class="fold">` whose label says what is inside. A fold is not a cellar:
   delete what repeats, what is obvious and what is there only for search engines. An answer that a search already finds is folded, not
   deleted, and keeps its words and its id.
4. **One main action per screen.** On a tool page the tool is the main action. The browser version and Google Play stay both present,
   but after the result; the sticky bar steps aside while somebody plays.
5. **The notice is short and stands after the tool or the answer** (`<!--notice-->`); the full affiliation list is at the foot of
   every page, the sources are a fold.
6. **What somebody needs before they book or pay never stands in a fold only** (coordinator 26/12/2026, from the route tool): who may
   not sit it, what must come first, which nation, what is not accepted, "ask first", no refund. One visible line with meta `before:`
   (HTML; the build puts it before the notice), the detail may stay folded. `python3 tools/page_words.py folded <page>/` lists what is in folds only: read it for
   every page before its release.
7. **Strengthening a page means a better first screen, a clearer answer or a better tool, not more paragraphs.** Whoever adds a
   sentence takes one out. A run that makes a page longer than it was has done the job wrong.

The owner saw the first two pages and approved the style for all Sparkwise pages (26/12/2026: "böyle güzel, diğer sayfaları da aynı
şekilde kısalt").

**How:** `layout: tool` or `layout: info` in the page's meta switches the short layout on (`sw_short()`, `SW_SHORT_CSS`, the limits
in `tools/page_words.py`). With `open: id,id` the build does most of the work (`sw_short_src()`): the named h2 sections stay visible, every
other section becomes a fold with its own heading, id and words, and the old panel's button row, the contents box, the closing card and all offers but the
first go; the lead is cut to one sentence by hand. A mock on such a page takes `steps=1`: one question at a time, still without a script. Models:
`/am2-fault-finding/` and `/which-electrician-route/` (tools with a script) and `/ewa-entry-test/` (a mock and a search winner). `python3 tools/page_words.py`
lists every page with its visible and total words, longest first. A page without `layout:` keeps the old template until its turn.

**A link to a fold opens it (26/12/2026).** Write the id on the fold, `<details class="fold" id="x">`; the build moves it into the fold's
content (`fold_targets()`), because Chromium and Safari 26 open a closed fold by themselves when the target stands inside it, with scripts off too.
An older Safari gets it from `unfold()` in the counter script (with scripts off it stays at the top of the page); a fold opened by a link is not counted as a press.
**Questions that are the page (`/faq/`):** in an open section every `faq-q` with an id becomes a fold of its own, the question in sight, the answer inside
(`faq_folds()`); the FAQPage data stays the same. An FAQ at the end of another page is one fold.
**The number of exams** is `{{count:exams}}` everywhere, menu, titles and descriptions included: it changes with the bundle, never by hand.

**Rollout: done on 26/12/2026 in eight batches** (docs/seo-log.md), the waiting pages in the box above excepted. `python3 tools/page_words.py` shows
what is left (no "short" beside it).
**Compare before a release:** `python3 tools/page_words.py lost <page>/ [more/]` lists the source links, figures and rules that the live page has and
the new one no longer has; read it, and put back what people decide by. A corrected fact never comes back in its old form: the live text
is the truth, not an older draft. A page with a reading due keeps title, description, h1 and URL, and the date of its short version is
in the log, so that the reading can be read with it. When the last long page is gone, take the panel, the contents box, the long
notice, `after_sample()`, `sw_nudge()` and the header pitch out of the template.

**Still valid from 14/12/2026** (pages without `layout:`, and the parts both kinds share):
- **The browser button** ("Start in your browser", `btn web`, brand yellow, arrow) is the first of the two routes: it works for every
  visitor with nothing to install. Google Play is always next to it, outlined. Sticky bar on phones: only the two buttons.
- **Old top panel:** crumb, h1, lead, first button row and facts line in one panel (`.intro`); the notice after it, never a yellow box
  above the offer. The home page places it in "Who makes Sparkwise".
- **Practice topic pages (short since 26/12/2026, `sparkwise_practice()`):** h1, one sentence, then the ten questions one at a time
  (`pick_one()`: a link to the next question and CSS `:target`, no script; without `:has()` one list), the short "You've seen 10 of N" card after the last one
  (`pick_end()`, position `after-questions`, the only offer besides the sticky bar), the short notice, the next topic, the hub and mock links, the notes as a fold. The
  sample on `/18th-edition-exam-questions/` works the same way (`steps=1`, set by the build when a `tool` page has no mock). Its
  20 printable questions are a fold that opens the section after it (`fold next`), so that printing the page still prints them.
  A long page whose `<!--sample:-->` shows more than four questions keeps the nudge after question 4 (once a page, built in) until its turn.
- **Questions react (20/12/2026).** Sample and practice questions are real radio buttons ("Select TWO": check boxes): a tap
  or the keyboard shows at once "Correct." or "Not this one.", the option marked in words ("Your answer: correct",
  "Correct answer", "Your answer: not right") as well as colour, then the answer, explanation and where to look. "Show the
  answer" still opens it without choosing. No script: CSS `:has()` (`render_pick_questions()`, `SW_PICK_CSS`); without
  `:has()` the answer is simply open. The counter sends `question_reveal` once per question when its answer appears,
  either way. Other brands keep the old cards.
- **After-questions and closing cards** (`.aq`, `.cta`) are dark brand bands: the moment a visitor has tried questions.
- **Home order (short since 26/12/2026):** hero (headline, one proof sentence, the two buttons, one line with the free start, the devices and
  "1 year from £7.99, it does not renew"; the screenshot from tablet width up) → "Which exam are you sitting?" tiles → Prices (one
  table of four rows, the terms line, the two buttons) → Who makes Sparkwise with the notice → folds: what each unlock includes with how you pay, seller, terms of
  sale and refunds; what's in the app; 18th Edition and ECS HS&E compared; guides; common questions and support (`#support`); privacy,
  terms and purchases.
- **New positions** (Play referrer and browser tags): home `plan-free` (`plan-18th-ecs`, `plan-one`, `plan-all`,
  `how-it-works`, `home-screens`, `new-exams` ended on 26/12/2026); practice pages `top` and `mid-questions` and `/practice/` `top` (all three ended on 26/12/2026); `/faq/` `top`. `hero`, `sticky`, `footer`,
  `after-questions` and the rest are unchanged.
- **Measured without work (22/12/2026).** The counter names the area of every click from the page structure (`nav.main`
  menu, `.crumb` breadcrumb, `.toc` contents, `.tiles` and `.exam-go` exam chooser, `.plan` price card, `.sticky`,
  `.appcta`, `.cta` closing card, `.nudge`, `.links`, `.faq-q`/`.faq-a`, `details`, `table`, `footer`, the header
  `hero`, anything else in `main` is `body`). A new page built from these templates is covered; a new kind of block
  that should be read on its own gets a class and a line in `AREAS` in `tools/vantage-site.js`. Browser buttons must
  link to the browser version's start page (`web_link()`): only those count as route presses and carry the `hop`.
- **Never:** reviews, ratings, user counts, pass rates, guarantees, countdowns, popups or anything that needs a script to work.
  Titles and meta descriptions were not changed by this design (the 12/12 to 14/12 CTR tests run on).

## Sparkwise free pages and price wording (owner decisions 05/12/2026)

Recorded in `~/Code/sparkwise/AGENTS.md`, "Owner decisions", 05/12/2026: (1) free site pages and a free guide that keep
visitors busy and send them to the app ("honey pot"); plan, page list and work packages in
`docs/sparkwise-free-pages-plan-2026-12-05.md`. (2) Sparkwise sells **one year of access** for one payment that does not
renew (live on Google Play with 1.3.0 since 05/12/2026; iOS still keeps lifetime products until its own step). Settled the
same day, so the earlier "no app price, details open" rule is replaced:

- **Price wording (every Sparkwise page and the shared chrome):** "£X for 1 year" or "1 year of access"; the terms line is
  the app's own: "One payment. Access for 12 months from the day you buy. It does not renew." Prices: 18th Edition + ECS
  HS&E £12.99, 2391 £9.99, AM2 £9.99, every other exam £7.99, All exams £24.99 (any exam added during the year
  included). Never "pay once", "one-off", "£X once", "no subscription", "subscription", "monthly", "no time limit" or
  "every exam we add later". "Lifetime" / "for life" only in `/terms/` (owner 20/12/2026): the one FAQ answer for earlier buyers
  (`/faq/#app-earlier-unlocks`) says it plainly without those words; the home page, `/exams/` and every selling page carry
  neither. `lint_sw_price()` in `tools/build.py` stops the build on any of these.
  Do not call the £12.99 unlock "Pro" in new copy (the app names it "ECS HS&E + 18th Edition").
- **Free pages (`offer: open`)** stay price-free ("free to try", "see Google Play or the browser version for the current price"; `lint_open()`), as
  before; they may name the terms where a visitor would ask, but do not need to.
- Paywall screenshots (`PRICE_SHOTS`) show the old lifetime paywall and are retired from every Sparkwise page; since 29/12/2026 also the
  two 1.2.0 home screens whose card said "Pay once, keep it". The build reads the words inside every Sparkwise app picture
  (`lint_sw_shots()`, needs `tesseract`; without it the build only prints a warning).

**Build Sparkwise against the bundle of the version on Google Play production.** Since 05/12/2026 that is 1.3.0 = content v16,
which was then the app repo's committed bundle. **Build from an export of that repo's committed state, never from its working tree while a
session is editing content** (22/12/2026): `git -C ~/Code/sparkwise archive <commit> app/assets/content content config web/shop | tar -x -C <dir>`,
then `SPARKWISE=<dir> python3 tools/build.py sparkwise`; first check that the export reproduces the committed site with no difference.
The site has shown content v18 since 22/12/2026 (app commit `9c1d447`, the content of Sparkwise 1.5.0; built on the day 1.5.0 went out,
so this once a little before Play production). **Since the 2366 went live (26/12/2026) build from an export of `4204878`** (checked 27/12/2026: it gives
the committed site with no difference); older exports, `9c1d447` too, have no 2366 price and the build stops. A stopped build also leaves `git status` clean, so check that the build
ends with "96 pages" (30/12/2026) and exit code 0, not only the status. After every Sparkwise release reaches
Play production, rebuild and deploy (counts change); while a newer bundle is committed but not yet on Play, build with
`SPARKWISE=<export of the released commit>` (see the plan, section 1). Totals count `questions` plus `richQuestions` (order,
type-the-number and picture items, as the app shows them); samples and mini mocks draw only from `questions`.

## Sparkwise Search Console: the routine and the passes (owner 12/12/2026 and 20/12/2026)

Owner 20/12/2026 (recorded in `~/Code/sparkwise/AGENTS.md`): "SEO konsol optimizasyonunu da yap bu da önemli bizim için".
Search Console is part of every Sparkwise run, for conversion: it says which searches show a page, Vantage (see
"Measuring conversion") says whether the people who land press a button. Judge a page with both.

**How to read it.** Claude in Chrome, a new tab of your own (never the owner's tabs), account `info.kodfu@gmail.com`,
usually `https://search.google.com/u/1/search-console?resource_id=sc-domain%3Asparkwiseapp.co.uk` (try `/u/0/`, `/u/2/` if
not). The interface is in Turkish. The performance tables hold every row in the page: read them with a script over
`tr`/`td` (filters go in the URL: `&num_of_months=3`, `&breakdown=query|page|country|device`, `&page=!<full URL>` for one
page, `&country=gbr`); a script result longer than 1,000 characters is cut and one that looks like a query string is
blocked, so return it in chunks and never print `location.search`. Never use Removals or Disavow, never change owners,
users or verification.

**What to do and how often.**
- Every run (a few minutes): the Pages report (a new "not indexed" reason or a jump in the count comes first), the last
  7 days against the 7 before, and URL inspection plus "request indexing" for what the run changed: at most 3 a run (the
  quota is about 10 a day for the whole account), new pages first, then pages Google has not crawled since their last change.
- Once a week (Monday's run): the full query and page tables for the whole period and the last 28 days, UK, phone and
  desktop; Links; Bing. Update the Backlog from them: a search with exam intent at 8 to 30 with 10 or more
  impressions; two of our pages sharing one search; a search with 10 or more impressions and no page of ours; a page that went silent though indexed.
- Once a month (with the monthly review): sitemaps (status, last read, discovered count against the live page count;
  resubmit after a large change), Core Web Vitals, HTTPS, Enhancements (breadcrumbs), Manual actions, Security issues,
  internal links (pages with traction but few links in `<main>` get links with the searcher's words as
  anchor text), Crawl stats (response codes; the 404s that are fine: `/app-ads.txt`, `apple-app-site-association`,
  `/cdn-cgi/l/email-protection`), the brand searches "sparkwise", "sparkwise app", "sparkwise electrical" on Google UK.
- Rules: one title change per page per 14 days; how to judge one: "Readings due". Titles 50 to 60 characters, descriptions
  140 to 155, in the searcher's words, saying what is free. Do not touch a winner (`/ewa-entry-test/`: position about 6, CTR
  15%; its content grew on 26/12 by the owner's order, title and h1 stay). The build drops " | Sparkwise" from titles longer than 60 characters, so write the title without counting on it.

**What the passes built** (details in `docs/seo-log.md`, rows of 12, 20 and 23/12/2026). 12/12: `/ewa-entry-test/` 22 printable
questions and answers, the ECS question pages merged into `/ecs-hse-mock-test/` (301), titles by `SW_PRACTICE_SEO`, sitemap
`lastmod` from a content hash. 20/12: title suffix rule, favicons (`ICON_FILES`), topic titles (`SW_18TH_TOPIC_NAMES`), new
titles on the ECS, mock, solar and PAT pages. 20/12 evening (`0c121a8`): `/18th-edition-exam-questions/` is the hub of the 16 topic
pages and repeats no question of any other page; `/18th-edition-course-online/`, `/about/`; per-exam browser starts on
`/exams/`; IndexNow on every deploy. **The app's free Mock 1 on the page** (`appmock=1`, the free tier guard: only questions of the
app's own free numbered mock): `/18th-edition-mock-test/`, `/2391-52-mock-exam/` (20/12), `/am2-mock-exam/`,
`/ev-charging-exam-2921/`, `/2391-51-exam/`, `/ecs-electrical-safety-unit/` (23/12; the last one whole, 30 of 30), `/ecs-hse-mock-test/` and `/ewa-entry-test/` (26/12; the EWA one also scores Part 1 and Part 2, `parts=60`). It must match the app at every new content version (`docs/deployment.md`, "The
app's Mock 1 on a page"). Say on other pages "the app's full Mock 1", never a question count: counts typed there were wrong for two days.
Pinned question ids must never be held back (`verify: true`) in the app repo's committed state: the build drops them
silently, so check pins when the app's content changes.

**Still to be crawled** (26/12/2026; request by value, 3 a run; requested 23/12: `/2391-52-mock-exam/`, `/ecs-electrical-safety-unit/`): `/pat-testing-course-2377/`
(last crawled 06/12, requested 25/12), `/ecs-hse-mock-test/` and `/practice/ecs-hse/manual-handling/` (requested 26/12), `/ev-charging-course-2921/` (last crawled 06/12, changed and requested 29/12), then the pages of 26/12: `/ewa-entry-test/` first, `/am2-fault-finding/` (new, once it is live), `/which-electrician-route/` (new, once it is live), `/am2-knowledge-test/`, `/experienced-worker-assessment/`, `/inspection-testing-exam-2391/`, `/18th-edition-exam/`, then `/safe-isolation-sheet/`, `/am2-preparation-checklist/`, `/ecs-test-day-checklist/` (new). Crawled 21 to 25/12, nothing to do:
`/for-training-centres/`, `/am2-mock-exam/`, `/ev-charging-exam-2921/`, `/2391-51-exam/`,
`/18th-edition-exam-questions/`, `/18th-edition-course-online/`, `/about/`, `/18th-edition-mock-test/`, `/which-ecs-test/`,
`/rcd-protection/`, `/amendment-4/`, `/pme-vs-pnb/`, `/exams/`.

**Bing Webmaster Tools** (owner 22/12/2026, "Bing masterı hallet"). "Sign in with Google" as `info.kodfu@gmail.com` at
`https://www.bing.com/webmasters/` (the account holds other sites too, such as golbasim.com; leave them alone).
`https://sparkwiseapp.co.uk/` came in by import from Search Console, so it needs no file, tag or DNS record. Links take
`?siteUrl=https://sparkwiseapp.co.uk/`. URL Submission quota: 100 a day. What the routine reads there:
- Once a week (with the weekly Search Console tables): Search Performance (clicks, impressions, top queries and pages;
  Bing's UK share is small, so read it for queries Google misses), Sitemaps (status, URLs discovered against the live
  page count), Site Explorer (indexed URLs, crawl errors), Recommendations, and IndexNow (submissions received from our
  deploys; on 22/12 the page still showed only its intro, so check that our deploy pings appear there).
- When a run adds or changes a page: URL Submission for it too (in addition to IndexNow), by the same value order as
  "Still to be crawled".
- If a sign-in page shows (it did on the evening of 22/12/2026), log it and go on; never type a password.
- Never change settings, users, verification or connected products there (Microsoft Advertising, Clarity and so on).

**Link earning for sparkwiseapp.co.uk (open since 22/12/2026).** Owner: "aç abi link kazanma işini makul ve mantıklı şekilde
yapabildiklerini yap" (`~/Code/sparkwise/AGENTS.md`, first Owner decisions row; replaces "outreach waits for the iPhone
release" for links only). On 20/12/2026 two sites linked to us; the pages are good, links are what is missing.
- **The page made for it: `https://sparkwiseapp.co.uk/for-training-centres/`** (training centres, colleges, apprenticeship
  providers, employers): the free resources exam by exam, sheets to print, what is free and what is paid, a line to copy,
  who makes it, learners' data, how to report a mistake. Every message to another site points here. In the footer of every
  page, and by one quiet line (`<!--tutors-->`) on the exam pages, `/exams/`, the exams guide and the free mock tests.
- **Things worth linking to and printing:** `/free-electrical-tools/` (the list of every tool; a new tool gets a line there, 28/12/2026), `/am2-fault-finding/` (a daily fault for a whole class, 26/12/2026), `/which-electrician-route/` (which route fits a learner, 26/12/2026), `/safe-isolation-sheet/`, `/ecs-test-day-checklist/`,
  `/am2-preparation-checklist/`: one A4 page each, web page and PDF ("Printable sheets" in `docs/deployment.md`). `/ewa-entry-test/` has a five-page one, 22 questions with answers (26/12/2026). Facts only
  from the primary sources named on the sheet; the safe isolation sheet names both positions of the first proving (rule in
  `~/Code/sparkwise/AGENTS.md`, 2026-12-05 content rules). A new sheet only when learners search for it, tutors would print
  it and every line has a primary source. When a source changes, change the sheet, its "Read" date and the PDF together.
- **Our own sites:** one link each, where it helps the reader, never sitewide: HiVis `/guide/#who` (electricians cannot use
  the CITB test), Burnerwise `/faq/#not-covered`, kodfu.com home ("Our apps"). Bluebell and FareBack readers have no use for
  it, so no link. No link rings.
- **What we do outside:** free listings on real, relevant sites under Kodfu's name, and polite one-to-one requests to training
  centres, colleges and trade resource pages. A message is a draft; it goes out only on the owner's explicit yes.
- **What we never do:** buy or exchange links, link networks, comment or forum spam, fake people or reviews, offers of codes,
  discounts, commission or partnership (not decided), any hint that an awarding body approves us. Always say who makes the
  app. Still waiting for the owner: paid ads, codes for training centres, Reddit or forum posts, sponsorships.
- **Never in this repo** (it is public): names or addresses of people or organisations we plan to contact, or who answered.
- **What the routine watches, once a week with the weekly tables:** Search Console "Links" (top linking sites and top linked
  pages; new domains since the last log row), Bing Webmaster Tools "Backlinks", and in Vantage's site view the visits whose
  source is another website (referrer) or `utm_source=sheet-pdf` (someone pressed the address in a PDF): where they land and
  whether they press a button. Log the number of linking sites and new domains that are public anyway; a spammy domain is
  noted and left alone (no Disavow). First read on or after 05/01/2027; links take weeks to show.

## Burnerwise (owner request 03/12/2026: "siteyi seo ve convertiona dönük yap")

Site of the ACS gas app (CCN1 theory, Android only; `~/Code/burnerwise/docs/spec/07-gas-acs.md`). Built like
sparkwiseapp.co.uk: a home page with the offer and plans, `/ccn1-exam/` (guide), `/acs-reassessment/`, the two
high-intent pages `/ccn1-mock-exam/` and `/ccn1-questions-and-answers/`, `/gas-safety-regulations-1998/` (a GSIUR
regulation finder), `/faq/`, and `/practice/` with one page per topic generated from the shipped pack
(`burnerwise_practice()`: 10 questions, the first 4 study notes in full and the other headings as a "more in the app"
line; the two free topics print every note).

**Launch gate: done 10/12/2026** (routine). The app is public on Google Play (1.0.0 approved by 09/12, 1.1.0 live 09/12/2026); `on_play=True` in `tools/build.py`, so every `~play:` button, the header button and the sticky bar link to the listing with `utm_source%3Dburnerwise.kodfu.com`.

Rules on top of the hard rules below:
- "Gas Safe" is a registered mark: descriptive sentences only (registration, the Register itself), never in a title, H1,
  button or claim. No logos. Never "official" or "approved".
- Paywalled documents are never quoted and give no figures: BS 6891, BS 5440, BS 6172, BS 5871, BS 6400, BS 7967,
  IGEM/UP/1B, IGEM/G/5, IGEM/G/11. Facts come from the shipped pack (every question has a `source`) or from the free
  sources of spec §9.1, opened on the day and linked.
- The real theory format (number of questions, time, pass mark) is not published: each certification body sets its own
  papers against the IGEM criteria (CCN1 Issue 20.1). Never state one. The 40-question, 60-minute, 32-to-pass mock is
  always "the app's own practice format". "Open book" only as attributed to a named centre's page (Leicester College,
  read 03/12/2026: six open-book papers and one closed-book paper).
- Android only: no iPhone or App Store wording. Theory only: the practical assessment is not covered. Never promise a pass.
- Offer: free = two full topics, the first 3 questions and first note of every other topic, one full mock; Burnerwise Pro
  £9.99 for 1 year (prepaid `one-year` plan since 09/12/2026, lifetime off sale; earlier lifetime buyers keep it) = every
  question, every mock and Find it fast. Wording: "£9.99 for 1 year", "one payment; it does not renew"; never "once",
  "one-off", "lifetime" or "no subscription" in new copy.

Keyword targets (web searches 03/12/2026, no volumes; recheck on UK Google when GSC has data). SERP picture: templated quiz
sites with invented formats ("45 questions, 90 minutes, 80%"), iOS apps and spam PDFs; no page says where an answer comes
from or that the format is not published. Play-side research: `~/Code/burnerwise/store/burnerwise/aso.md`.

| Page | Primary target | Secondary |
| --- | --- | --- |
| `/` | CCN1 revision app | ACS gas revision app, gas engineer exam app |
| `/ccn1-mock-exam/` | CCN1 mock exam | CCN1 practice test, ACS gas mock test |
| `/ccn1-questions-and-answers/` | CCN1 questions and answers | ACS gas exam questions, gas safe exam questions, "... pdf" |
| `/practice/` and the 11 topic pages | free CCN1 practice questions | "<topic> questions": gas ventilation, tightness testing and purging, unsafe situations, chimney and flue, landlord gas safety check (`BW_TITLES` in `tools/build.py`) |
| `/ccn1-exam/` | CCN1 exam, CCN1 assessment | what is CCN1, CCN1 assessment criteria, is CCN1 open book |
| `/acs-reassessment/` | ACS gas reassessment | ACS renewal, how long does ACS last, ACS expired |
| `/gas-safety-regulations-1998/` | gas safety installation and use regulations 1998 summary | GSIUR regulation 26(9), 34, 36, 37 |

Play referrer positions on Burnerwise pages: `hero`, `sticky`, `footer`, `after-questions`, `free-pro`, `home-screens`,
`top-topic`, `top-practice`, `top-mock`, `top-questions`, `top-guide`, `top-faq`, `inline-guide`, `inline-mock`,
`inline-topic`, `inline-practice`.

Next runs (Burnerwise): request indexing for the remaining URLs, 3 per run, high intent first
(`/practice/`, `/ccn1-exam/`, `/acs-reassessment/`, then the topic pages; `/`, `/ccn1-mock-exam/` and
`/ccn1-questions-and-answers/` were requested 03/12/2026); then one page per run only where free sources carry
it: ventilation sizing from Approved Document J Diagram 32, flue outlet positions from Diagram 34, the landlord's gas
safety record (regulation 36), CO alarms in rented homes. Each ends in the matching topic practice and the Play CTA.

## FareBack (owner decision 28/11/2026)

Brief: `~/Code/fareback/AGENTS.md`, "FareBack becomes the best commuter app, and fareback.co.uk a full rights site".
The site is a UK rail passenger-rights site built, like sparkwiseapp.co.uk, to send visitors to the Play listing; the
target user is the commuter (season ticket, hybrid 2-3 days a week) on the often-late lines (Southern, Thameslink,
Northern, Avanti, TransPennine, GWR, SWR, Southeastern). Pay-off line: Pro £1.99 a month pays for itself with one claim.
Layout, data file and the domain switch: `docs/deployment.md`, "FareBack: rights site and the move to fareback.co.uk".

Rules for any run that touches FareBack:
- Facts per train company live in `src/fareback/operators.json` (checked on each company's own pages, 28/11/2026). Change
  a fact only after reading the company's page; update that entry's sources. Never publish a fact the source does not
  state: say the company does not publish it.
- The app copy describes only what the Google Play version does today; `docs/fareback-pending-features.md` holds the
  lines that wait for 1.1.0.
- `id="delete"` must stay on the home page (Play Data safety URL `/#delete`) and on `/support/`.
- `tools/linkcheck.py fareback` must pass before a commit.

Search intents per page (high intent first): "<company> delay repay" / "how to claim delay repay <company>"
(the 26 `/train-companies/` pages: the main traffic pages), "delay repay calculator / how much" (`/delay-repay/`),
"season ticket delay repay" (`/season-tickets/`), "delay repay rejected / appeal" (`/rejected-claim/`), "rail ombudsman"
(`/rail-ombudsman/`), "train cancelled refund" (`/cancelled-trains/`), "split ticket delay repay" (`/split-tickets/`),
"missed connection compensation" (`/missed-connections/`), "train strike refund season ticket" (`/strikes/`).
Play referrer campaigns: the page slug (`train-companies-southern--sticky` etc.); in-content positions on FareBack pages
are `inline-top`, `inline-commuter` / `inline-operator`, `inline-fareback`, `inline-<topic>`, `footer`, `sticky`, `hero`.

Educated guesses (28/11/2026, FareBack site session):
- Search Console since 29/11/2026: Domain property `sc-domain:fareback.co.uk` (DNS TXT in the Cloudflare zone; keep it),
  sitemap `https://fareback.co.uk/sitemap.xml` submitted, Change of Address from `https://fareback.kodfu.com/` started
  29/11/2026 (keep the old property and its verification file for at least 180 days).
- The daily routine keeps FareBack at "Occasional" weight until GSC shows impressions on the train company pages; the
  first FareBack work then is CTR on those pages.

### Keyword targets (research 29/11/2026)

Owner 29/11/2026: "domaini al, SEO ve ASO'ya yüklen, dönüşüm odaklı site yap". Method: web searches for each query
(no paid tool, no volumes; the search engine was not google.co.uk, so recheck the top 5 on UK Google when GSC data
arrives). Notes: scratch research of 29/11/2026 summarised here.

SERP picture: Which?, GOV.UK, MoneySavingExpert, Citizens Advice and Trainline hold the head terms ("delay repay",
"train delay compensation (uk)"); each operator's own claim page is #1 for "<operator> delay repay", with uk.trip.com's
templated operator pages at #2 to #4. Forums own the problem queries. No route page exists for any route query.

| Page | Primary target | Secondary | Why |
| --- | --- | --- | --- |
| `/` | delay repay app | train delay claim app, train late compensation | Commercial intent; competitors are a few small apps (Railiable iOS, Delay Repay Wizard) and operator auto schemes. |
| `/delay-repay/` | delay repay calculator | how much delay repay, how is delay repay calculated, delay repay rules 2026 | Only single-operator calculators rank; a static calculator table is allowed by the CSP. Head term "delay repay" is secondary (Which?/GOV.UK). |
| `/train-companies/<op>/` (26) | <operator> delay repay | how to claim delay repay <operator>, <operator> delay repay calculator / season ticket / rejected | Aim for #2 to #4 behind the operator; the per-operator calculator table and 2026 details (TPE portal and Payit since 18/10/2026, LNER/CrossCountry/ScotRail 30 minutes, c2c eVouchers) beat trip.com. Fastest: CrossCountry, c2c, Avanti, TPE. |
| `/routes/<a>-to-<b>/` (18) | <a> to <b> delay repay | <a> delay repay, <a> season ticket delay repay | No dedicated page ranks for any route; low volume each but near-zero competition and the most commuter-intent traffic, which is who Pro is for. |
| `/season-tickets/` | season ticket delay repay | flexi season delay repay | Only operator FAQs rank. |
| `/automatic-delay-repay/` (01/12/2026) | automatic delay repay | which train companies pay delay repay automatically, auto delay repay season ticket, one click delay repay | Generated from `operators.json` (`auto`): one table of all 26 companies, what the schemes leave out, "no email? what to do". Conversion angle: the automatic schemes cover only some tickets, FareBack checks the rest. |
| `/rejected-claim/` | delay repay rejected | delay repay appeal | Forums own it; strong buyer intent for the free challenge flow. |
| `/rail-ombudsman/` | rail ombudsman delay repay | when can I go to the rail ombudsman | Head term "rail ombudsman" is navigational; the Delay Repay long tail is winnable. |
| `/split-tickets/` | split ticket delay repay | delay repay split tickets which operator | 100% forums: best content gap. |
| `/missed-connections/` | missed connection delay repay | missed train connection compensation uk | EU pages dominate the unqualified query. |
| `/cancelled-trains/` | train cancelled refund or delay repay | | Hard (Trainline, Citizens Advice); kept for completeness and internal links. |
| `/strikes/` | train strike season ticket refund | strike delay repay | Stale 2022 content ranks; refresh when a strike is announced. |

Routes built (operators from the National Rail journey planner, timetable 02/12/2026): Brighton, Reading, Woking,
Guildford, Basingstoke, Sevenoaks, Tonbridge, Bedford, Luton, St Albans, Cambridge, Milton Keynes, Birmingham and
Manchester to London; Leeds to Manchester; Manchester to Liverpool; Oxford and Bristol to London. Data:
`src/fareback/routes.json`. Season amounts are given per £1,000 of an annual and per £100 of a monthly season, because
published season fares could not be sourced for every route; never type a fare without a source.

Next runs (FareBack): add routes when GSC shows queries for them; per-operator long tail ("<operator> delay repay
rejected", "<operator> delay repay season ticket") as sections on the operator pages first, separate pages only if GSC
shows demand; ASO copy matches these terms (coordinator / app agent).

### Rejection pages (01/12/2026)

Claim Coach (app 1.2.0, owner 01/12/2026) answers the reason a train company gives; the site meets the same searches.
Searches on 01/12/2026 for "delay repay rejected / refused" with "train was on time", "no proof of ticket / ticket not
valid", "after 28 days" and "underpaid / wrong amount" returned railforums.co.uk and MoneySavingExpert forum threads,
uk.trip.com and Which?: no page answers one reason in depth, so these are beatable long-tail targets.
ORR: 1.9 million claims closed in January to March 2026, 80.4% approved (one in five not), 99.3% within 20 working days.

| Page | Target | Secondary |
| --- | --- | --- |
| `/rejected-claim/` | delay repay rejected | delay repay appeal, delay repay refused reasons |
| `/rejected-claim/train-on-time/` | delay repay rejected train on time | delay repay no qualifying delay |
| `/rejected-claim/no-proof-of-ticket/` | delay repay no proof of ticket | delay repay ticket not valid, booking confirmation not accepted |
| `/rejected-claim/out-of-time/` | delay repay after 28 days | delay repay claim out of time, late claim |
| `/rejected-claim/underpaid/` | delay repay underpaid | delay repay wrong amount, season ticket delay repay amount |
| `/check-before-you-claim/` | delay repay checklist | why delay repay rejected, how to avoid delay repay rejection |

Every train company page links to these from "Why <company> claims get rejected". The app's reason picker is
described only behind the 1.2.0 gate (`docs/fareback-pending-features.md`).

### Flight guides and "More rights" (03/12/2026)

Owner 03/12/2026 (`~/Code/fareback/AGENTS.md`, top entry): FareBack grows beyond Delay Repay to flights, London travel
(TfL refunds) and parking ticket appeals, all "do it yourself"; the site grows with it ("buna göre sitede de içerikleri
geliştirelim"). Bus and coach refunds stay out (owner, same day). The home page stays commuter-first; the nav item
"More rights" (`/more-rights/`) is the one way into the wider content. Its sections come from `RIGHTS_SECTIONS` in
`tools/build.py`: trains and flights live, `tfl` (`/london-travel/`) and `parking` (`/parking-tickets/`) waiting
(`live=False`). Flight facts only from CONFIRMED rows of `~/Code/fareback/docs/flight-rights-facts.md`; the row behind
each figure: `docs/fareback-flight-pages-sources.md`. The app copy for flights waits behind `FAREBACK_FLIGHTS_LIVE`
(`docs/fareback-pending-features.md`); until then flight pages say the app is for trains and their Play links carry the
page's own campaign (`flights-…--hero/sticky/footer`), so installs from flight readers can be told apart.

SERP picture (web searches 03/12/2026, US index; recheck on UK Google): the head term "flight delay compensation (uk)"
is held by the CAA, Which? and claims firms (AirHelp, Bott & Co, AirAdvisor) whose pages push their fee service;
"flight delay compensation letter template" is Which? letters and an old (2018, EU-wording) Travelsupermarket template;
"claim rejected / extraordinary circumstances" is the CAA and Which?. Angle: free, sourced, UK261-specific, no fee, with
the 2023 amendments (3-hour "or more", one-booking connections, the legal definition of extraordinary circumstances) and
Lipton (2024) that older pages miss.

| Page | Primary target | Secondary |
| --- | --- | --- |
| `/flights/` | flight delay compensation uk | uk261 compensation, how much flight delay compensation, flight delayed 3 hours compensation |
| `/flights/cancelled-flight/` | cancelled flight compensation uk | flight cancelled refund or compensation, cancelled 14 days before |
| `/flights/denied-boarding/` | denied boarding compensation | overbooked flight compensation uk, bumped off flight |
| `/flights/missed-connection/` | missed connecting flight compensation | missed connection separate bookings |
| `/flights/downgraded/` | flight downgrade compensation | downgraded business to economy refund |
| `/flights/extraordinary-circumstances/` | extraordinary circumstances flight delay | is a technical fault extraordinary, crew sickness flight delay compensation |
| `/flights/time-limit/` | how long to claim flight delay compensation | flight delay compensation time limit scotland, 6 years |
| `/flights/claim-letter/` | flight delay compensation letter template | uk261 claim letter, cancelled flight compensation letter |
| `/flights/claim-rejected/` | flight delay compensation rejected | aviationadr, caa pact complaint, small claims court airline |
| `/flights/evidence/` | flight delay compensation evidence | arrival time doors open, no boarding pass |
| `/flights/uk261-or-eu261/` | uk261 vs eu261 | which applies |
| `/flights/examples/` | flight delay compensation examples | short haul / long haul amounts |
| `/flights/airlines/<airline>/` (12) | <airline> delay compensation | how to claim from <airline>, <airline> uk261 |

London guides (03/12/2026; fact source `~/Code/fareback/docs/tfl-bus-refund-facts.md` Part A at `3622738`; rows per figure in
`docs/fareback-london-pages-sources.md`; app copy behind `FAREBACK_LONDON_LIVE`). TfL brand rules: no roundel, no line
colours, no "official", "TfL" kept out of page titles. `/london-travel/refund-or-delay-repay/` is the page closest to the
commuters the app serves today: it keeps the train pitch and closing card and links the 12 London train company pages.

| Page | Primary target | Secondary |
| --- | --- | --- |
| `/london-travel/` | tube delay refund / tfl delay refund | london delay refund, tfl refund 15 minutes, tfl refund 28 days |
| `/london-travel/tube-delay-refund/` | tube delay refund | underground delay refund 15 minutes, how to claim tube refund |
| `/london-travel/dlr-delay-refund/` | dlr delay refund | dlr delay compensation |
| `/london-travel/overground-delay-refund/` | london overground delay refund | overground delay repay, overground refund 30 minutes |
| `/london-travel/elizabeth-line-delay-refund/` | elizabeth line delay refund | elizabeth line delay repay, elizabeth line compensation |
| `/london-travel/maximum-fare-refund/` | maximum fare refund | forgot to touch out refund, card clash refund, incomplete journey refund |
| `/london-travel/refund-or-delay-repay/` | thameslink / southern / southeastern delay repay or tfl | delay repay contactless, delay repay oyster |
| `/london-travel/claim-refused/` | tfl delay refund rejected | london travelwatch appeal, elizabeth line complaint ombudsman |
| `/london-travel/examples/` | tube delay refund examples | |

Parking guides (03/12/2026; fact source `~/Code/fareback/docs/parking-appeal-facts.md`, CONFIRMED rows only; rows per
figure in `docs/fareback-parking-pages-sources.md`; app copy behind `FAREBACK_PARKING_LIVE`). Never link the look-alike
POPLA domain; only popla.co.uk and theias.org. `/parking-tickets/station-car-park/` keeps the train pitch and closing
card (closest to the commuters the app serves today).

| Page | Primary target | Secondary |
| --- | --- | --- |
| `/parking-tickets/` | parking ticket appeal uk | penalty charge notice vs parking charge notice, which parking ticket |
| `/parking-tickets/council-pcn-appeal/` | how to appeal a pcn | pcn appeal deadline, traffic penalty tribunal, london tribunals parking |
| `/parking-tickets/private-parking-charge-appeal/` | private parking charge appeal | popla appeal, ias appeal, parking charge notice appeal |
| `/parking-tickets/code-of-practice/` | private parking code of practice 2026 | parking charge cap £100, parking appeals charter |
| `/parking-tickets/station-car-park/` | station car park fine | train station parking charge appeal, apcoa station parking |
| `/parking-tickets/keeper-liability/` | parking charge keeper liability | notice to keeper 14 days, do I have to name the driver |
| `/parking-tickets/appeal-grounds/` | parking ticket appeal grounds | wrong number plate parking appeal, broken parking machine, parking grace period |
| `/parking-tickets/appeal-letters/` | parking appeal letter template | pcn appeal letter, private parking appeal letter |
| `/parking-tickets/ignored-parking-charge/` | ignore private parking ticket | parking charge letter of claim, parking ccj |
| `/parking-tickets/examples/` | parking ticket examples | |

Next runs: add an airline page whenever the fact sheet confirms its row (`src/fareback/airlines.json`); watch GSC for
which flight queries arrive before writing more.

### Search Console baseline and appeal targets (03/12/2026)

Owner 03/12/2026: "bu değişikliklere göre SEO sayfasını düzenleyelim ve güçlendirelim" (rework and strengthen FareBack's
SEO around what the app now does: 1.2.2 on Play, the rejection reader live, reason-based replies, Before you send,
ticket reader, delay evidence, challenge path). This section replaces the rejection-page table of 01/12 where they differ. Baselines: 06/12 and 08/12 below.

**SERPs** (research 03/12/2026, US index; recheck on UK Google): "delay repay appeal letter / template / complaint
letter": no result has a letter (a paid template site and an unrelated GOV.UK letter lead). "<operator> delay repay
rejected / appeal": the operator's own Delay Repay page (only Greater Anglia and TPE explain appeals), trip.com
boilerplate and forums; demand signals strongest for Avanti, Northern, GWR and Southern/Thameslink. "how to prove
train was late": no UK page answers it. "was my train late" / "check if my train was late yesterday": Realtime Trains
and Recent Train Times own them (secondary only). "train delay evidence": statistics reports (not targeted).

| Page | Primary target | Secondary | Why |
| --- | --- | --- | --- |
| `/rejected-claim/` (the appeal landing page; no separate `/delay-repay-appeal/`, so two pages never chase one query) | delay repay rejected | delay repay claim rejected what to do, delay repay appeal, delay repay app | The hub already ranks for appeal queries; now carries the app's reader flow (screens), privacy in two lines, free vs Pro, FAQ, ORR national figure and every company's appeal route |
| `/rejected-claim/appeal-letter/` | delay repay appeal letter | appeal template, delay repay complaint letter, train delay complaint letter template uk | Nobody ranking has a letter; one per reason, an appeal-box version, a complaint and an Ombudsman summary |
| `/train-companies/<op>/rejected/` (22 pages) | <operator> delay repay rejected | <operator> delay repay appeal, <operator> complaints | Each company's own appeal route, complaints contacts, stated reply times, its published refusal reasons and its ORR 2025-26 claims figures. Gatwick Express, Great Northern, Island Line and Heathrow Express keep it as a section on their main page (nothing distinct beyond their group's page) |
| `/prove-train-was-late/` | how to prove your train was late | was my train late, check if my train was late yesterday | Unanswered in UK results; leads to the delay evidence PDF |
| Reason pages (4) | unchanged (01/12 table) | underpaid page adds "delay repay wrong amount" | Each now lists the commuter companies' appeal pages |
| `/` | delay repay app | train delay claim app | featureList JSON-LD lists what 1.2.2 does |

ORR figures per company: Table 4410 (4410a annual, April 2025 to March 2026, published 15/10/2026,
https://dataportal.orr.gov.uk/media/1496/4410-delay-compensation-claims.ods): claims closed, approved (share
approved = approved ÷ closed) and % closed within 20 working days. ORR reports GTR (Southern, Thameslink, Great
Northern, Gatwick Express) and West Midlands Trains (WMR + LNR) as one company each and Island Line inside SWR; the
pages say so. Update the figures when ORR publishes (next 14/01/2027; `orr` and `appeal.orr_fy` in
`src/fareback/operators.json`).

Next runs: watch impressions on the 22 appeal pages and the letter page; CTR on "<operator> complaints" queries; a
"how long does delay repay take / no response" page only if GSC shows those queries (the appeal pages already carry
reply times).

### Search Console baseline and the company page pass (06/12/2026)

Why: the ASO review of 06/12/2026 (`~/Code/fareback/docs/progress/aso-opportunities-2026-12-06.md`, action 1) found the
Play listing converts the few people who see it; the lever is Google traffic through this site. This pass is the
"08/12 operator page check" of the December review, done early; the 08/12 run should not redo it, only read it.

**Baseline** (`sc-domain:fareback.co.uk`, read 06/12/2026 13:00 UTC, account `info.kodfu@gmail.com` in the owner's
Chrome, which is signed in as `/u/1/`; data 28/11 to 04/12/2026, which is also "since launch"): 9 clicks, about 3,910
impressions, CTR 0.2%, average position 15.8, 459 queries. Index: 58 indexed, 3 not indexed (2 page with redirect, 1
crawled not indexed; report not refreshed since about 03/12), sitemap read 05/12 (Success, 148 URLs). Manual actions:
none.

| Page | Clicks / impressions | Position |
| --- | --- | --- |
| `/train-companies/northern/` | 0 / 344 | 10.8 |
| `/train-companies/transpennine-express/` | 0 / 297 | 12.4 |
| `/train-companies/avanti-west-coast/` | 1 / 243 | 15.3 |
| `/train-companies/east-midlands-railway/` | 0 / 218 | 14.2 |
| `/train-companies/west-midlands-railway/` | 0 / 215 | 13.6 |
| `/train-companies/great-western-railway/` | 1 / 210 | 13.8 |
| `/split-tickets/` | 1 / 194 | 9.5 |
| `/train-companies/southeastern/` | 0 / 161 | 15.6 |
| `/train-companies/transport-for-wales/` | 1 / 160 | 10.5 |
| `/cancelled-trains/` | 0 / 153 | 26.7 |
| `/delay-repay/` | 0 / 132 | 24.5 |
| `/train-companies/southern/` | 0 / 130 | 14.9 |
| `/train-companies/greater-anglia/` | 1 / 104 | 15.0 |
| `/rail-ombudsman/` | 1 / 94 | 8.9 |

Top queries: "lnr delay repay" 50 at 9.3, "back rail" 39 at 64, "delay repay" 26 at 28.7, "gatwick express delay repay" 24
at 9.6, "delay repay tpe" 23 at 6.2, "tpe complaints" 18 at 8.8, "heathrow express delay repay" 17, "transpennine
complaints" 17, "tpe refunds" 16, "greater anglia delay repay" 15 at 22.5, "avanti west coast delay repay" 13 at 10,
"delay repay calculator" 13 at 27.1, "tfw delay repay amount" 11, "delay repay checker" 11 at 12.9. What the company
pages are searched for, beyond "<company> delay repay": the name people type ("northern rail", "tfw", "ga", "tpe"),
"claim form" / "claims portal" (Avanti 9 + 9 + 5), "complaints", "refunds", "email address", "compensation",
"calculator" (GWR) and "how long does ... take".

**What changed** (template `fb_operator_page`, so all 26 company pages; titles for six):
- Titles (`FB_TITLES`): Northern "Northern Rail Delay Repay: Claim Form, Amounts From 15 Mins"; TPE "TransPennine (TPE)
  Delay Repay, Refunds and Complaints"; Avanti "... Claim Form, Amounts, Appeals"; GWR "GWR Delay Repay Calculator:
  Amounts and How to Claim"; TfW "TfW Delay Repay: Transport for Wales Compensation Amounts"; Greater Anglia "... Claim
  Form, Amounts From 15 Mins". Descriptions lead with the typed name (`FB_DESC_NAME`: Northern Rail, TfW, GA) and hooks
  for Avanti (claim form) and GWR (calculator). Lead names "Northern (often called Northern Rail)", "Greater Anglia (GA)".
- At a glance card: "Claim form" row, new "How long it takes" row (the company's ORR 2025-26 share of claims closed within
  20 working days, already on the appeal pages), "Complaints and appeals" row with the company's appeal guide.
- One honest line under the top Play button: free on Google Play, checks the train, you send the claim yourself.
- Four more FAQ items (FAQPage JSON-LD): where is the claim form, how long it takes, refund or Delay Repay, how to complain.
- "Other delays and tickets on <company>" links: calculator, cancelled trains, split tickets, missed connections, prove
  your train was late (these pages sit at 15 to 27 and get links from all 26 company pages now).
- Sitemap `lastmod` of the company pages is 06/12/2026 (`FB_OP_PAGE_UPDATED`); the facts keep their 28/11 checked date.
No new facts: everything comes from `src/fareback/operators.json` (company pages read 28/11/2026 and the ORR table 4410).

**Compare on or after 20/12/2026** (two weeks of data after the change): clicks, CTR and position for the 14 pages above
and for the queries "northern rail delay repay", "tpe complaints", "avanti claim form", "gwr delay repay calculator", "tfw
delay repay amount", "greater anglia delay repay". Success = company pages under position 10 and CTR above 1%; then
Play referrer rows `train-companies-*--inline-top`. If titles hurt (CTR down at the same position), revert the six
`FB_TITLES` lines only. Next lever if positions do not move: `/cancelled-trains/` and `/delay-repay/` (page 3).

### Owner 08/12/2026: the site gets the most effort; calculator, 15-minute and how-long guides

Owner 08/12/2026 (`~/Code/fareback/AGENTS.md`, "Owner 2026-12-08"): fareback.co.uk is the main way people find FareBack
(Play listing: 182 impressions in 6 months), so new visibility work goes here before the store listing. The Play title
becomes "FareBack: Delay Repay Claims"; the watch app is cancelled, so the site never mentions a watch.

**Baseline** (`sc-domain:fareback.co.uk`, read 08/12/2026 about 18:20 UTC in the owner's Chrome `/u/1/`; 28 days, data
28/11 to 06/12/2026): 14 clicks, about 5,890 impressions, CTR 0.2%, average position 19.5, 788 queries; 148 pages
indexed, 2 not indexed (redirects). The 06/12 company page pass went live at 13:13 UTC on 06/12, so this is still its
before picture. Gaps found: "delay repay" 36 at 37.4, "delay repay calculator" 13 at 27.1, "how is delay repay
calculated" 6 at 76, "delay repay season ticket" 8 at 72.6 and "season ticket delay repay" 4 at 75, "delay repay time
limit" 6 at 53, "how long does delay repay take" 4 at 17.5, "delay repay checker" 12 at 12.2, "refund for train
cancellation" 5 at 50, "southern rail delay repay" 10 at 29, "lnwr delay repay" 15 at 56.5, "emt delay repay" 13 at 29.
Pages: `/delay-repay/` 178 at 26.4, `/cancelled-trains/` 182 at 31.1, `/automatic-delay-repay/` 134 at 44.2,
`/season-tickets/` 40 at 34.2, `/strikes/` 31 at 35.5. Many queries are whole questions ("my train was cancelled and I
decided not to travel, what do I do", "how does delay repay work for season ticket holders ..."), so pages now answer
those in a short box under the lead and in FAQ items.

**What changed** (site commit `06a46cb`, live 08/12/2026 18:33 UTC, release `20261208-183316-06a46cbd0220`, 151/151
sitemap URLs 200):
- New `/delay-repay-calculator/` ("delay repay calculator", "how is delay repay calculated", "checker"): static lookup
  tables (the CSP forbids scripts) for singles £2 to £200, returns, annual, monthly, weekly and Flexi seasons, built by
  `FB_CALC` in `tools/build.py` (`<!--calc:single-->` etc.; half-up rounding to the penny), 6 FAQ.
- New `/delay-repay-15-minutes/` ("delay repay 15 minutes", "lner delay repay 30 minutes"): every company's starting
  point and single bands from `operators.json` (`<!--threshold-table-->`, `{{names:DR15}}`, `{{count:DR15}}`), 5 FAQ.
- New `/how-long-does-delay-repay-take/` ("how long does delay repay take", "delay repay time limit", "check status"):
  timeline (NRCoT 33.1, 33.2, 34.1; ORR Complaints Code 1.49; Rail Ombudsman 40 working days), ORR Table 4410 share
  within 20 working days per company and each company's own reply-time wording (`<!--reply-table-->`,
  `{{orr:gb-within20}}`), what to do with no reply, 5 FAQ.
- `/delay-repay/` retitled to the head term ("Delay Repay Explained: How Much You Get and How to Claim (2026)"), short
  answer box, links to the three new pages, 2 more FAQ. `/season-tickets/` new title, short answer, per-company season
  table (`<!--season-table-->`, each company's own wording) and FAQ. `/cancelled-trains/` and `/strikes/` new titles,
  short answers (strikes: a three-row table) and FAQ for the question-style searches.
- Company pages: Southern title "Southern Rail Delay Repay: ...", lead and description name "Southern Rail"; WMR/LNR lead
  adds "sometimes written LNWR"; EMR lead adds "took over from East Midlands Trains, EMT".
- Home "Know your rights" and `/faq/` link the calculator and the how-long page.
- Search Console: indexing requested for the three new pages, `/delay-repay/` and `/season-tickets/`; sitemap resubmitted
  08/12/2026 (151 URLs in the file).

No new facts outside `src/fareback/operators.json` (company pages read 28/11/2026, appeal pages 03/12/2026, ORR 4410
published 15/10/2026) and the CONFIRMED rows of `~/Code/fareback/docs/passenger-rights-facts.md` (1.6, 1.10, 1.11, 4.2,
4.6, 5.1 to 5.7, 6.3, 6.5, 6.7). One general fact added without a facts-file row: EMR took over from East Midlands Trains.

**Compare on or after 22/12/2026** (two weeks of data; GSC lags about two days): site totals against the baseline above;
pages `/delay-repay-calculator/`, `/delay-repay-15-minutes/`, `/how-long-does-delay-repay-take/` (indexed? impressions?),
`/delay-repay/`, `/season-tickets/`, `/cancelled-trains/`, `/strikes/`, Southern, WMR, EMR; queries "delay repay",
"delay repay calculator", "delay repay season ticket", "how long does delay repay take", "delay repay time limit",
"southern rail delay repay", "lnwr delay repay", "emt delay repay". Success = the new pages indexed with impressions,
`/delay-repay/` and `/season-tickets/` under position 20, site CTR above 0.5%. Then Play referrer rows
`delay-repay-calculator--*`, `how-long-does-delay-repay-take--*`, `delay-repay-15-minutes--*`. The 06/12 company page
check (20/12) is read first; do not revert its six titles because of this pass. If `/delay-repay/` loses its calculator
impressions without the calculator page picking them up by 22/12, put "Calculator" back in its title.

**Read 23/12/2026** (data to 21/12; 28 days: 37 clicks, about 20,300 impressions, 0.2%, 18.4; last 7 days: 14, 6,850, 0.2%, 13.1).
The three new pages are indexed and shown: calculator 243 impressions at 15.0 (7 days 14.8), 15 minutes 95 at 11.5 (9.4), how
long 141 at 17.7 (5.6). `/delay-repay/` 24.5 to 15.2 in the last 7 days and the site's best page (5 clicks): under 20, reached.
`/season-tickets/` 34.2 to 24.8 and `/cancelled-trains/` 31.1 to 21.2: better, not under 20. `/strikes/` 35.5 to 20.2. Company pages
of 06/12, last 7 days: Northern 10.8 to 6.9, TPE 12.4 to 8.6, Avanti 15.3 to 9.6, GWR 13.8 to 9.1, TfW 10.5 to 8.8, EMR 14.2 to 9.3,
Greater Anglia 15.0 to 10.6. CTR stays 0.2%, so the goal of 0.5% is missed. **Verdict: keep everything**, no title goes back (the
positions rose, CTR did not fall). Why page 1 brings no clicks: answered on 01/01/2027, `docs/seo-reviews/2027-01.md`.

**01/01/2027:** the six titles of 06/12 had their last reading: CTR still under 0.2%, goal of 1% missed, **verdict keep**, because the results page is the
cause (the company's own portal first, then Google's AI summary with the percentages), not the words. 24 company pages now open with a fare picker
(`fb_pick()`, CSS only, `assets/pick.css`); Heathrow Express and Merseyrail do not, their schemes are not a plain share of the fare.
