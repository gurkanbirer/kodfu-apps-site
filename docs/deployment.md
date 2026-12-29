# Deployment: the Kodfu app sites

Single source of truth for how the five app websites are built and published. Fix it here if a step
is wrong. Owner decision 26/11/2026 (recorded in `~/Code/exam-apps/AGENTS.md`): Sparkwise gets its own
domain, the other four apps get `kodfu.com` subdomains, and these sites replace the GitHub Pages pages.

## What runs where

| Site | URL | DNS | TLS |
| --- | --- | --- | --- |
| Sparkwise | https://sparkwiseapp.co.uk (www → apex 301) | Cloudflare zone `ccac39aafcbfd2a9317712d2fe649314` (Registrar, bought 26/11/2026, NS `mariah`/`phil.ns.cloudflare.com`): proxied `A` apex + `www` → 65.108.102.251 | Cloudflare edge; origin: Cloudflare Origin CA cert (apex + `*.sparkwiseapp.co.uk`, RSA, to 22/11/2041) + Authenticated Origin Pulls |
| Bluebell | https://bluebell.kodfu.com | GoDaddy `A bluebell` → 65.108.102.251, TTL 600 | box `*.kodfu.com` wildcard (Let's Encrypt, certbot + GoDaddy DNS-01, renews itself) |
| HiVis | https://hivis.kodfu.com | GoDaddy `A hivis` → 65.108.102.251 | same wildcard |
| Tickover | https://tickover.kodfu.com | GoDaddy `A tickover` → 65.108.102.251 | same wildcard |
| Burnerwise | https://burnerwise.kodfu.com (since 02/12/2026; conversion site since 03/12/2026; Android only, not yet on Play: `on_play=False`, see `docs/seo-strategy.md`, "Burnerwise") | GoDaddy `A burnerwise` → 65.108.102.251 | same wildcard |
| FareBack | https://fareback.co.uk (www → apex 301; fareback.kodfu.com → 301 to the same path, since 29/11/2026) | Cloudflare zone `be4ffacf61aa0ec5cab6a0852817648a` (Registrar, bought 29/11/2026, NS `mariah`/`phil.ns.cloudflare.com`): proxied `A` apex + `www` → 65.108.102.251. Old name: GoDaddy `A fareback` → 65.108.102.251 (keep: it serves the 301) | Cloudflare edge; origin: Cloudflare Origin CA cert (apex + `*.fareback.co.uk`, RSA, to 25/11/2041) in `/etc/nginx/fareback/` + Authenticated Origin Pulls. fareback.kodfu.com: the `*.kodfu.com` wildcard |

| Piece | Where |
| --- | --- |
| Source | `src/<app>/` page fragments (+ `*.questions.json`, `mark.svg`) and `tools/build.py` (layout, CSS, nav, footer, practice pages, sitemap, robots, 404, JSON-LD). Practice questions for Sparkwise, HiVis and Burnerwise come from the shipped bundles `~/Code/sparkwise/app/assets/content/sparkwise.json`, `~/Code/exam-apps/app/assets/content/hivis.json` and `~/Code/burnerwise/app/assets/content/burnerwise.json` (own repo since 29/12/2026); ids marked `verify: true` in those repos' `content/` are dropped again by the build. |
| Output | `<app>/` folders (generated, committed). Never edit them by hand: `python3 tools/build.py` deletes and rewrites every `index.html` in them. |
| Server | `kodfu-box` (Hetzner 65.108.102.251, SSH alias, port 2244, root). Files in `/srv/kodfu-apps-site/<app>/releases/<utc>-<sha>`, `/srv/kodfu-apps-site/<app>/current` → latest; last 5 releases kept. Nothing is built on the server. |
| nginx | `/etc/nginx/sites-available/{sparkwiseapp.co.uk,bluebell.kodfu.com,hivis.kodfu.com,tickover.kodfu.com,fareback.kodfu.com,burnerwise.kodfu.com}` (+ `sites-enabled` links) ← `deploy/nginx/*.conf`. Static files only, `error_page 404 /404.html`, `access_log off` (no visitor logs on any site; Sparkwise's visits are counted by Vantage instead), error logs `/var/log/nginx/kodfu-apps-<app>.error.log`. Security headers incl. a CSP with no scripts (`default-src 'none'; style-src 'self'`): the pages must stay script-free (JSON-LD data blocks are fine), except Sparkwise's own counter, which its CSP allows by exact path ("Site tracking" below); `script_guard()` in `tools/build.py` stops the build on any other script tag or a CSP that does not match. Shared nginx (~30 sites): only `nginx -t && nginx -s reload`, never restart, never touch another vhost. |
| Origin cert (Sparkwise) | `/etc/nginx/sparkwiseapp/cf-origin.{pem,key}` + `cf-origin-pull-ca.pem` (root 0600, dir 0700). Mac copy `~/.config/sparkwiseapp/origin/` (0600). Made by `deploy/cloudflare.py origin-cert`. |
| Cloudflare settings | SSL Full (Strict), Always Use HTTPS, min TLS 1.2, Authenticated Origin Pulls (`tls_client_auth` on), Network Error Logging off, dynamic redirect `www` → apex 301 (path + query kept). All by `deploy/cloudflare.py`; token `~/.cf-registrar-token`, account `dcb9230736f5416b025beb759bd5eebb`. |
| GoDaddy | API key on the box (`/root/.secrets/godaddy.ini`); `deploy/godaddy-a.sh` runs there. The `*.kodfu.com` wildcard points at another server (159.69.203.206, answers 200 for any name), so **never delete these A records**; to retire a host, replace its A with a TXT (see cambridgecitytaxi in `~/Code/cambridge-city-taxi/docs/deployment.md`). |
| GitHub Pages | Still on (`gurkanbirer/kodfu-apps-site`, branch `main`, root): the live apps still link `https://gurkanbirer.github.io/kodfu-apps-site/<app>/`. It serves the same generated files; every page's `<link rel="canonical">` points at the new host, so search engines move there. Switch Pages off only after the apps, store listings and Data safety point to the new hosts (owner decision 26/11/2026). |

## Publish a change

```bash
python3 tools/build.py            # regenerate the <app>/ folders from src/
git add -A && git commit -m "..." # a release ships the committed HEAD, never the working tree
deploy/deploy.sh                  # all five (or: deploy/deploy.sh sparkwise hivis)
                                  # sparkwise also sends its changed pages to IndexNow (see "IndexNow")
deploy/deploy.sh check            # 200 + ssl_verify=0 for /, /privacy/, /terms/, sitemap, robots; www 301;
                                  # FareBack /guide/ 301 and every FareBack sitemap URL (tools/linkcheck.py --live)
git push                          # GitHub Pages copy (and backup)
deploy/deploy.sh rollback <app>   # back to that app's previous release
```

Before committing a FareBack change, `python3 tools/linkcheck.py fareback` checks that every internal link and
#anchor in the generated folder resolves (`--external` also tries every outside link; several train company sites
refuse scripts with 403 or 404, so check those in a browser before changing a URL).

Links inside a site are written `~/path/` in fragments; the build makes them relative, so the same
files work at `https://<host>/` and at `https://gurkanbirer.github.io/kodfu-apps-site/<app>/`.
Placeholders: `<!--cta-->` (store card), `<!--sources-->` (official sources), `<!--questions-->`
(renders `<page>.questions.json`). FAQ items `<h3 class="faq-q">…</h3><div class="faq-a">…</div>`
become FAQPage JSON-LD. Home pages carry SoftwareApplication + WebSite JSON-LD, other pages a
BreadcrumbList.
The conversion placeholders (`~play:<position>`, `<!--appcta-->`, `<!--after-questions:…-->`,
`<!--shots:…-->`, `<!--hero-->`, `{{count:…}}`) are listed at the top of `tools/build.py`.

**Sitemap `lastmod` (owner 12/12/2026).** Each URL's `lastmod` is the day its content last changed, not a fixed date.
`src/lastmod.json` (committed; the build updates it) keeps `url -> {hash, date}`; the hash covers the page's title,
description and `<main>`, so the shared header, footer, stylesheet version and sticky bar do not count. A changed hash
gets the build day (UTC); a URL missing from the file gets the date of the commit that first published its current
content (from git history). Commit `src/lastmod.json` with the generated folders. FareBack keeps its own per-page
`updated` dates.

**Printable questions and answers (12/12/2026).** `<!--qa:<exam>` with lines `Heading | id,id,…` then `-->` renders
pinned shipped questions grouped under headings and one answer key (answer, explanation, where to look). Wrap it in
`<section class="qa-print">`: on Sparkwise, printing such a page (or "Save as PDF" in the browser) prints only that
section and the footer disclaimer (`@media print` in `SW_OPEN_CSS`). Used on `/ewa-entry-test/` and
`/18th-edition-exam-questions/`. The 18th Edition page never promises a downloadable PDF: it offers the browser's print. The EWA
page has a real one since 26/12/2026 (owner): its section is also a printable sheet, see below.

**Printable sheets (22/12/2026, link earning).** `/safe-isolation-sheet/`, `/ecs-test-day-checklist/` and
`/am2-preparation-checklist/` each hold one `<section class="qa-print sheet">` (styles `SW_SHEET_CSS`; `large` = bigger type):
on screen a white page, printed it is the only thing on one A4 page, with the address and the sources in its foot. The same sheet is
a PDF at `/assets/sheets/<page>.pdf`, made by `tools/sheets_pdf.py` (Playwright's headless Chromium, no network, no person's
browser) into `src/sparkwise/sheets/`, committed, and copied by the build. The site build needs no Playwright. `sheets.json`
keeps what each PDF was made from: **if a sheet or its styles change, the build stops until
`SPARKWISE=<export> python3 tools/sheets_pdf.py` has run** (it also refuses a sheet longer than one page, unless the section says
how many with `data-pages="5"`, as the questions and answers on `/ewa-entry-test/` do: the page tells people that number, so the two must
agree; and it keeps the PDFs whose sheet did not change). The print rules of `.qa-q` and `.qa-key` in `SW_OPEN_CSS` are not part of that
check: after changing them delete `src/sparkwise/sheets/ewa-entry-test.pdf` and run the tool again. The address in a
PDF carries `utm_source=sheet-pdf`, so visits from it can be told apart in Vantage. Never hard-code a question count in a sheet:
it would make the PDF stale at every content release. PDFs are not in the sitemap; the page is what we want found. Cloudflare and browsers keep a PDF for 7
days: when one changes, raise the `?v=` on the links to it (`/ewa-entry-test/` is at `?v=3`, `/am2-preparation-checklist/` at `?v=2` since 26/12/2026).

**The AM2 fault trainer (26/12/2026).** `/am2-fault-finding/` comes from `tools/am2_fault.py`: a small circuit model, the faults
(`CASES`), the HTML and the page's own stylesheet `assets/am2-fault.css`. No reading is typed: change a length or a fault and every
reading follows. `python3 tools/am2_fault.py check` (the build runs it too and stops on a failure) compares the model with a ring worked
out by the IET, each route step with the words beside it, and stops when the printed route and the complaint (`told`) leave another
answer of the page's own lists open: every type on every set of conductors in every cable, a reversal at a point or at one end of a
length, an extra cable. It tries one fault at a time and a spread of values, not every value: a hard test, not a proof for a real
circuit. The same sets let the page say when a right answer was named before the readings proved it; it then names another fault that
still fits. `python3 tools/am2_fault.py sheet <dir>` writes `checker.md`
(all readings, no answers) and `answers.md` for a blind check: do that for every new or changed fault. The check takes about 10 seconds
of each Sparkwise build. Since the evening of 26/12/2026 (owner: the page was far too long) the HTML is the simple version for scripts off: one fault
at a time by its address (`#fault-3`), each kind of test a fold with its readings in a table, the answer a fold. `tools/am2-fault.js` (`TOOL_JS` in
`tools/build.py`) turns that same HTML into the game, one step on the screen: pick a test, take readings, name the fault, result, share. What only
the game needs (answer lists, right answers, the sets that prove the fault) is in `data-game` on each fault, from `game()`. Today's fault is open by
itself (date in Europe/London; a page left open overnight looks again when somebody comes back to it, never in the middle of a fault). The
script sends and stores nothing. The CSP names the file, so a tool with a new file name needs `deploy/deploy.sh nginx sparkwise` before the site.
In Vantage: `click` on the buttons "Name the fault", "Check my answer to fault N", "Copy result" and "Share", and to `#fault-N` and `wa.me`. The keys
that take a reading or choose an answer stand in a `form.mm`, which the counter leaves alone: readings and answers are never sent.

**The route checker (26/12/2026).** `/which-electrician-route/` comes from `tools/route_checker.py`, the one file with everything it
knows: the source pages with the day they were read (`SOURCES`, `READ`), a short quote for each rule (`FACTS`), the questions, the
answers (`CARDS`) and which answers lead to which card (`RULES`, first match wins). `python3 tools/route_checker.py check` (the build runs
it too and stops on a failure) goes through every different person the questions can describe and refuses a dead end, a rule that is never
reached, more or less than one "missing" and one "next step" line, a long line in the short part, a NET fact without "check with", a next
step that costs money with no free step before it, a warning that a person has only in a fold (`VISIBLE`: the folded line and the words the
visible part must have; a new folded line with a warning word stops the build until it stands there or in `PLAIN`), and the
answers nobody may get: the EWA without the years, without current work or in Scotland, 5357 in Wales, the closed NVQ for a new starter.
`python3 tools/route_checker.py quotes` opens the sources again and names each quote that is gone. It never opens the sites in `BY_HAND`
(NET, Ofqual, the Welsh register, SJIB, SECTT: closed to AI tools or robots, or not answering); it lists their quotes for a person to read in
a browser. **Run it once a month, and when TESP, the ECS or NET change a rule**; then correct the quote, the cards that use it and `READ`.
`say n=e r=none q=l2 w=emp y=y5 m=wide` prints one person's answer. With scripts off the page is four tables and every route in full, folded.
`tools/route-checker.js` shows one question at a time and copies the matching route out of the page's own text, without the lines for
others; it also copies or shares it. It sends and stores nothing. **Its first release needs `deploy/deploy.sh nginx sparkwise` before the
site**, as above. In Vantage: compare page views with `click` "Show my route" (finished); copied and shared are "Copy this answer" and
"Share". Answers and results are never sent, so every fold and button inside an answer keeps a label that is the same for everybody. The page
has `quiet: yes`: no app buttons in the header and no sticky bar, the app is offered once, under the answer (position `answer`, with the
`exam=` of that answer), and not at all under an answer that says "do not pay yet" (`HOLD`).

**The two calculators (27/12/2026).** `/max-zs/` (`tools/max-zs.js`) and `/cable-sizing-voltage-drop/` (`tools/voltage-drop.js`); the forms stand
in the two fragments, the stylesheet `assets/calculators.css` and the list of files in `tools/calculators.py`. Maximum Zs rounds as the app does
(`max_zs.dart`): two decimals, half up, and the 80% figure is 0.8 x that rounded maximum. `python3 tools/calculators.py check` (the build runs it too)
stops when the table on `/max-zs/` says anything else. The 0.8 is the only temperature step: never add the 1.2 on the reading beside it. No table value of
BS 7671 is in them: mV/A/m is typed by the visitor, fuses are left out. They send and store nothing. **The first release needs
`deploy/deploy.sh nginx sparkwise` before the site**, as above. In Vantage: `click` on "Work it out" by page; the numbers typed are never sent.

**Ohm's law and calculation practice (28/12/2026).** `/ohms-law-calculator/` (`tools/ohms-law.js`) and `/18th-edition-calculations/`
(`tools/calc-practice.js`), with the same stylesheet, list and check in `tools/calculators.py`. The practice page makes up a question of one of seven
kinds; an answer is right when it is less than 0.01 from the exact one or within 0.5% of it. The mV/A/m figures are random, never table values.
**After any change to the two scripts run `python3 tools/calculators.py practice`** (needs node, a few seconds): it works out thousands of questions of each
kind again from their words and refuses numbers that no real circuit has. The build does not run it. Both files are new in the CSP: `deploy/deploy.sh nginx sparkwise` before the site.
In Vantage: `click` on "Check my answer", "Show the working" and "Next question"; answers and scores are never sent.

**The app's Mock 1 on a page (check at every new content version).** `/18th-edition-mock-test/`, `/2391-52-mock-exam/`,
`/am2-mock-exam/`, `/ev-charging-exam-2921/`, `/2391-51-exam/`, `/ecs-electrical-safety-unit/` (these four since 23/12/2026),
`/ecs-hse-mock-test/` and `/ewa-entry-test/` (since 26/12/2026) show the app's own free Mock 1 (`appmock=1`; the EWA page adds
`parts=60`: every question names its part and the end line scores Part 1 and Part 2, because the real test needs 60% in each; and `steps=1`, one question at a time by `:target`, the pattern for short pages: hidden questions keep
`visibility:hidden`, never `display:none`, or the score forgets them), so the site never gives more than the app gives free. `app_mock1_ids()` in `tools/build.py`
copies the app's mock rules, and on 22/12/2026 it had drifted: the app's rules had changed on 20/12 (`7f9dfb3`) and 22/12 (`9c1d447`),
so one 2391-52 question on the site was not in the app's free mock, and with content v18 it would have been 20 of the 60 18th
Edition questions too. Check: put the app's own `content/models*.dart`,
`content/content_pack.dart`, `content/content_loader.dart`, `engine/mock_assembler.dart` and `engine/prng.dart` (from the commit you
build from) in a small Dart package, copy `mockPools`, `mockTopicOf`, `mockEligible` (`state/providers.dart`) and `bookGroups`
(`mock_controller.dart`) into its `main`, print `MockAssembler.numbered(seedKey: 'sparkwise/<exam>/v1', mockNumber: 1, ...)` for every
exam, and compare with `app_mock1_ids()`: same ids, same order, all 12 exams. Then look at the eight pages: the title counts itself, but
`min=` is typed (the exam's own pace, over 60 minutes to the nearest 5; the EV and ESU pages need none).
The ten sample questions of `/18th-edition-exam-questions/` promise to be on
no other page: after a new content version check them against Mock 1 and the topic pages, whose ten questions move when a topic
gains or loses one. The 8 sample questions and the 22 printed ones of `/ewa-entry-test/` are pinned outside Mock 1 of content v18 and v19;
the build stops if a printed one repeats, so check the 8 sample ids by hand.

**Moved Sparkwise pages (301).** A merged page keeps a `redirect: <new>/` fragment (noindex stub for the GitHub Pages
copy) and gets a `location` line with `return 301` in `deploy/nginx/sparkwiseapp.co.uk.conf`, installed with
`deploy/deploy.sh nginx sparkwise` (nginx -t, reload, restore on failure; touches only that vhost). Since 12/12/2026:
`/ecs-health-and-safety-test-questions/` → `/ecs-hse-mock-test/`; `deploy/deploy.sh check` prints it.

Every page body is wrapped in `<!--email_off-->…<!--/email_off-->` (30/11/2026): Cloudflare's Email
Obfuscation on sparkwiseapp.co.uk otherwise rewrote `mailto:` links to `/cdn-cgi/l/email-protection`
(404 in Search Console) and injected its `email-decode.min.js`, breaking the no-scripts rule. Keep it.

## Conversion system and Play install referrer (27/11/2026)

Owner decision 27/11/2026 (`~/Code/exam-apps/AGENTS.md`): the only goal is Google Play installs and Pro
purchases (for Sparkwise since 14/12/2026 also browser starts and web purchases, `docs/seo-strategy.md`). Every page has the app's colours and mark in the header, a one-line pitch and a Play button
above the fold (on phones a sticky bottom bar, CSS only, hidden from 760px up), CTAs inside and after
the content, and app screenshots (`src/<app>/screens/*.webp`, 480×853, made from
`~/Code/sparkwise/store/sparkwise/screenshots/android/`, `~/Code/burnerwise/store/burnerwise/screenshots/android/`, `~/Code/exam-apps/store/<app>/screenshots/android/`). Question counts in CTAs come from the shipped
bundles at build time (`{{count:…}}` tokens), never typed by hand. The other brands have no App Store links:
their iOS release is on hold and their pages say "Android now; iPhone version not yet available." **Sparkwise sells two routes (owner
decision 14/12/2026, replaces the 13/12/2026 secondary link):** the browser version (`https://app.sparkwiseapp.co.uk/`, on
sale through Stripe since 13/12/2026, `~/Code/sparkwise/docs/web-sales.md`) and Google Play. `sw_two_routes()` in
`tools/build.py` turns every `btn play` button in a Sparkwise page into a pair, "Start in your browser" first and the Play
button second, and puts the browser route beside every Play text link; the header pitch (760px and up) and the mobile
sticky bar ("Use in browser", "Google Play") carry both. The browser link is made by `web_link()` (`~web:<position>` in
fragments) with the same page and position names as the Play referrer:
`?utm_source=sparkwiseapp.co.uk&utm_medium=site&utm_campaign=<page>--<position>&utm_content=<position>`. No
script changes the page. `<!--ios[:<position>]-->` is a plain line under the buttons (`sw_ios_line()`). Prices: one price per unlock for both routes; `sw_price_guard()` stops the build if
`PRO_PRICE`, `ALL_EXAMS_PRICE` or `PACKS` differ from `~/Code/sparkwise/config/sparkwise.json` (Play `1y`) or
`~/Code/sparkwise/web/shop/shop.json` (the shop). 

**App Store (Sparkwise since 26/12/2026; replaces "no App Store links while the iOS release is on hold").** Sparkwise for
iPhone: https://apps.apple.com/gb/app/18th-edition-exam-sparkwise/id6830720033 (1.6.0). The site promises only what the public version has.
**`SW_IOS` in `tools/build.py` is the one place for that:** version, exam ids, date.

- **After every iPhone release:** change `SW_IOS`, read `/faq/#iphone`, build, deploy. New exams that come to the browser first: leave them out of
  `SW_IOS["exams"]` until the public iPhone version has them. "No end date" (earlier unlocks) is a fact in an answer, never a selling point.
- **Buttons:** `sw_app_store()` puts "App Store" beside every "Google Play" button on the finished page; fragments keep writing the Play
  button only (`~ios:<position>` is for a text link). No App Store button where the browser button names an exam (`exam=`) that `SW_IOS`
  does not have; `<!--ios-->` says so there. The build stops when a Play button has no browser button before it.
- **Order:** browser first everywhere. On phones the two stores share one row. On an iPhone or iPad the App Store stands before Google Play
  and takes its place in the bottom bar: `SW_IOS_CSS`, `@supports (-webkit-touch-callout:none)`, which only WebKit on iOS knows; no script.
- **Look:** our own text button like the Play one. Apple's logo and badge are not used (the logo is allowed only inside Apple's own badge).
- **Smart App Banner** (`apple-itunes-app`): only on pages about the app or about no single exam, without questions, tool or sheet
  (`sw_app_banner()`); elsewhere it would push the first question and the browser button down.
- **iPhone 1.6.0** (public since 27/12/2026, 01:48 UTC) has what the browser version has: 14 exams, all questions, short mocks, one year of access at
  the same prices. Before a claim about it: Apple's lookup for GB (`https://itunes.apple.com/lookup?id=6830720033&country=gb`; add `&cb=<number>`, the
  plain address answered the old version for hours) and the in-app list on the store page. `/terms/`, `/privacy/` and `/support/` name version numbers.
- **Pages the iPhone app opens** (meta `chrome: plain`): `/privacy/`, `/terms/` and `/support/` have a short menu (Home, Support, Privacy, Terms)
  and no store or browser button, no price, no bottom bar, no Smart App Banner, for all visitors: Apple's review does not like an app that
  opens a page selling the same thing elsewhere. `lint_plain()` stops the build. The home page sells, so it is not a support page: the App
  Store listing (`support_url.txt`) and the app's `SUPPORT_URL` should name `/support/` (the share link uses only the host, it stays right).
- **The 2366 switch** (`tools/sw_live.py`; C&G 2366, exams 350 and 351). Browser first, Google Play and iPhone later, so one switch per
  platform. All off: no page, no rows, no count, no line in the route checker, even when the app repo already has the exams.
  1. **Browser:** when `https://app.sparkwiseapp.co.uk/api/shop` lists `cg2366` and `cg2366-350` and `~/Code/sparkwise` stands on that release:
     `SW_2366_WEB` to `"1"`. The page then has browser buttons only, and lists say "browser only for now".
  2. **Google Play:** when the public Android version has both exams: `SW_2366_PLAY` to `"1"`. On since 29/12/2026 (1.6.0 in production at 100%, the GB listing names both exams).
  3. **iPhone:** `SW_IOS["exams"]` in `tools/build.py`, on since 27/12/2026. The notes disappear by themselves once Google Play has the exams too.
  `lint_2366()` stops the build when the page names a platform that lacks the exams. Test build: `SW_2366_WEB=1 SPARKWISE=<app checkout> python3 tools/build.py sparkwise`,
  and `SW_2366_WEB=1 python3 tools/route_checker.py check`. Text in fragments: `<!--2366-->...<!--/2366-->`, `<!--no2366-->...`, `{{2366:where}}`, `{{2366:note}}`.
- **Tags:** `ct=<page>--<position>` (at most 40 characters) and `mt=8`. Apple shows campaigns only with the provider token as well: App Store
  Connect, App Analytics, Acquisition, Campaigns, "Generate Campaign Link", the number after `pt=`; put it in `SW_IOS["pt"]`.
- **Vantage:** a press is a `click` with `to` = `apps.apple.com` and the area (hero, sticky, closing card). It is not a `cta_click`: the
  server accepts only the routes `web` and `play` (`~/Code/vantage/server/src/site.js`, `ROUTES`).

Every Play link is made by `play_link()` in `tools/build.py`. Never type a store URL in a fragment:
write `href="~play:<position>"` (a plain store URL is rewritten with position `inline`).

```
https://play.google.com/store/apps/details?id=<pkg>&referrer=utm_source%3D<host>%26utm_medium%3Dsite%26utm_campaign%3D<page>%26utm_content%3D<position>
```

| Field | Value |
| --- | --- |
| `utm_source` | the site's host: `sparkwiseapp.co.uk`, `bluebell.kodfu.com`, `hivis.kodfu.com`, `fareback.kodfu.com`, `tickover.kodfu.com` (the GitHub Pages copy reports the same source) |
| `utm_medium` | `site` |
| `utm_campaign` | the page: `home`, `18th-edition-exam`, `practice-18th-edition-shock-protection`, `guide`, `404` … (URL path, `/` → `-`) |
| `utm_content` | the button: `hero` (top of page / home hero), `sticky` (mobile bar), `inline-<topic>` (box inside a guide or index), `after-questions` (practice pages), `footer` (closing card), `free-pro` and `home-screens` (home page), `faq-answer` |

Where to read it: Play Console → the app → **Grow users → Store performance → Store listing
acquisition** (older menus: Statistics / User acquisition → Acquisition reports), traffic source
**Third-party referrals**, broken down by **UTM source** and **UTM campaign**: store listing visitors,
installers and conversion rate per site and page. Play Console shows source and campaign but not
`utm_content`, so `UTM_POSITION_IN_CAMPAIGN = True` in `tools/build.py` (since 27/11/2026) makes the
campaign `<page>--<position>` (e.g. `home--hero`); add up the rows with the same `<page>` prefix for
a page total. Play does not report Pro
purchases per source; compare installers per page with total Pro sales. On Sparkwise the same position names are also
read by the site's own counter ("Site tracking" below); the other sites have no analytics, cookies or trackers.

## Site tracking (owner decision 20/12/2026, Sparkwise only)

Recorded in `~/Code/sparkwise/AGENTS.md` (2026-12-20 rows). The Sparkwise site counts page views, landing pages,
referrers, UTM tags on arrival, device class, button presses (route, page, position) and free practice use in Vantage,
Kodfu's own analytics (`~/Code/vantage`, app `sparkwise-site`, wire format `docs/events.md` "Sites" there).

- **Switch:** `track=True` in `SITES` in `tools/build.py`. It puts `<script defer src="assets/v.js?v=<hash>"
  data-host=<host> data-web=<browser version host>>` in every page head, copies `tools/vantage-site.js` to
  `<app>/assets/v.js` and changes the footer line. Another brand later: set its `track`, give its vhost the same CSP and
  `/v/` block (and its own Vantage app id in `X-Vantage-Site`, plus a `site` block in Vantage's `apps.json`), update its
  privacy page in the same release. `script_guard()` refuses any other script tag (but a tool page's own, `TOOL_JS`) and checks
  each vhost's CSP: a tracked site must allow exactly `https://<host>/assets/v.js`, the files in its `TOOL_JS` and
  `connect-src 'self'`; an untracked one no script at all.
- **The script** (`tools/vantage-site.js`): no cookie, nothing in local or session storage; sends nothing on another host
  (the GitHub Pages copy) or with Global Privacy Control or Do Not Track; `sendBeacon` (else `fetch` keepalive) to
  `/v/e`, so an outbound press is counted. Pages work fully without it (deferred, changes nothing on the page).
  Events: `pageview` (`entry`, `ref` host, `utm_*`), `cta_click` (`route` web or play, `pos` and `camp` read from the
  link's own tags: `utm_content`/`utm_campaign` of a browser link or of a Play link's `referrer`), `question_reveal` and
  `mock_answer` (`q`, never the option), `nudge_view`. Since 20/12/2026 sample questions react to a chosen option
  (`render_pick_questions()`): `question_reveal` is sent once per question when its answer appears, by "Show the answer"
  or by choosing an option, with the same `q` and nothing else. Browser links on exam pages also carry `exam=<app exam id>`
  (not read by the counter; the browser version reads it).
  Since 22/12/2026 (owner: see where visitors click and what they do, anonymously): `click` for every other link or
  button press and every details block opened (`area` from the page structure: the `AREAS` list in the script, first
  match wins, so a new page needs no work; `to` = path, `#anchor`, outside host or `mailto`; `label` = the visible
  words; `kind` link, button or open; nothing inside a sample question or mini mock except links), `read` once per page
  view when it is hidden or left (`depth` in quarters, engaged `secs`, `act` when a person scrolled, pointed, touched or
  typed at all; at most three per view), and `hop` on a browser press: 16 random hex characters added to that one link
  address for that press only (the `href` is put back at once, nothing kept) and sent on the `cta_click`; the browser
  version sends it back, so Vantage follows the visit into the app. `cta_click` now means links to the browser
  version's start page only (its legal pages are a `click`). Size of the shipped file: 5.7 KB (2.4 KB gzip) before,
  10.7 KB (4.3 KB gzip) after; it still loads with `defer`, after the page is drawn.
- **The vhost** (`deploy/nginx/sparkwiseapp.co.uk.conf`): CSP `script-src https://sparkwiseapp.co.uk/assets/v.js
  https://sparkwiseapp.co.uk/assets/am2-fault.js https://sparkwiseapp.co.uk/assets/route-checker.js https://sparkwiseapp.co.uk/assets/max-zs.js
  https://sparkwiseapp.co.uk/assets/voltage-drop.js https://sparkwiseapp.co.uk/assets/ohms-law.js
  https://sparkwiseapp.co.uk/assets/calc-practice.js; connect-src 'self'`; `location = /v/e` and `= /v/own` proxy to Vantage on the box (`127.0.0.1:8821/site/*`) with
  `X-Vantage-Site: sparkwise-site` and `X-Real-IP: $http_cf_connecting_ip` (only Cloudflare reaches the origin). Access
  logs stay off. Install with `deploy/deploy.sh nginx sparkwise`.
- **Visitors, bots, our own visits:** Vantage counts a visitor per UTC day as a salted hash (salt in memory, never
  stored; no IP kept), refuses robots by user agent, marks crawlers (over 40 pages a day) and our own visits as test
  installs. Mark this Mac: `cd ~/Code/vantage && node collector/own.js` (the daily store collector run renews it);
  automation browsers add `KodfuQA` to their user agent (`~/Code/vantage/docs/deployment.md`, "Own visits").
- **Where to read it:** https://vantage.kodfu.com/app/sparkwise-site (signed in; 1, 7, 30 or 90 days): visitors and
  page views per day, landing pages, sources, UTM on arrival, presses by route, page and position, devices, practice use,
  and site press to browser start to web sale by `utm_campaign` (the browser version sends the link's `utm_*` tags with its
  events). Numbers start 20/12/2026. Since 22/12/2026 on top: three answers for today, yesterday and 7 days, a funnel
  from landing to purchase, every click by page and area, recent visits as lines of steps with what followed in the
  app (filters: reached the app, browser, Play, no click, probably robots), common paths, reading per page.
- **Cloudflare** injects its own Web Analytics beacon (`static.cloudflareinsights.com`) into the pages; the CSP blocks it
  and must keep blocking it (no third party). Switching it off in Cloudflare is the owner's call.

## Sparkwise AM2: the 3D practical app's page (owner 22/12/2026)

`/am2-practical/` (`src/sparkwise/am2-practical.html`) presents **Sparkwise AM2**, a separate app sold by **Granta Intella Ltd**
(repo `~/Code/sparkwise-am2`; support `https://grantaintella.com/sparkwise-am2`, privacy
`https://grantaintella.com/sparkwise-am2/privacy`, both in the `granta-intella-website` repo). It keeps this site's header and look, but meta
`chrome: am2` gives it its own notice, footer, share card, structured data (publisher Granta Intella Ltd) and phone bar.
**Kodfu's name must not appear on it** (owner: "kodfu geçmesin"); `am2_guard()` stops the build if it does. The other pages
keep their publisher facts: Sparkwise itself is Kodfu's app in the stores.

- **Three switches**, at the top of the "Sparkwise AM2" block in `tools/build.py` (default `"0"` off, `"1"` on):

  | Switch | On means | State |
  |---|---|---|
  | `AM2_WEB_LIVE` | button "Start in your browser" to `https://am2.sparkwiseapp.co.uk/` | **on** |
  | `AM2_WEB_SALE` | the browser version sells: prices, "One payment ...", the link to the terms of sale (`AM2_TERMS_OF_SALE`) | **on** since 23/12/2026; back to `"0"` the same day if `/api/shop` there ever says `"sale_enabled": false` |
  | `AM2_PLAY_LIVE` | button "Get it on Google Play" to `uk.co.sparkwiseapp.am2` (before: "Coming soon to Google Play") | **on** since 27/12/2026 |

  Turn a button on only when its target answers 200, and the sale only when `/api/shop` says `"sale_enabled": true`: change the
  default, then `python3 tools/build.py sparkwise`, commit, `deploy/deploy.sh sparkwise`, `deploy/deploy.sh check` (it asks every
  button's target and compares the page with the shop). **While neither the browser nor Google Play sells, no sentence may read as if
  full access can be bought today**: the page says "Full access cannot be bought yet" and `am2_guard()` stops a build that says otherwise. The copy,
  answers, structured data, phone bar and the lines on the other pages all follow the switches (`<!--am2:nobuy-->` and its kind,
  `am2_expand()`). Try a state without changing the file: `AM2_WEB_SALE=1 python3 tools/build.py sparkwise` (build again without it
  before you commit).
  Build from an export of the Sparkwise content that is live, never from `~/Code/sparkwise` as it stands, or the question counts of
  newer, unreleased content reach every page: `d=$(mktemp -d) && git -C ~/Code/sparkwise archive <commit> content app/assets/content
  config web/shop store | tar -x -C "$d" && SPARKWISE="$d" python3 tools/build.py sparkwise`. `<commit>`: see `docs/seo-strategy.md`,
  "Build Sparkwise against the bundle" (`9c1d447`, content v18, since 22/12/2026). Run it once before your change: `git status` must stay clean.
- **Numbers and price** (`AM2_FACTS`, written `{{am2:<fact>}}`) come from the app's own files; every build compares them with
  `~/Code/sparkwise-am2` and prints a warning if they differ. Pictures (final app, 22/12/2026): the screens inside the
  Google Play pictures (`store/play/screenshots/en-GB/`, cut at 119,411 to 961,2069 of 1080 x 2160, 480 x 945 here) as `src/sparkwise/screens/6?-am2p-*.webp`;
  `docs/screens/web-desktop-home.png` as `src/sparkwise/am2/browser.webp`; the Play feature graphic as `am2/og.png`.
- **The film** (YouTube, unlisted, `Rd_T_UBROG8`) is a picture that links there (`src/sparkwise/am2/film.webp`, a frame of the app repo's
  `store/play/video/promo-1920x1080.mp4` at 5 s). Never embed the player: it sets cookies and the site's CSP allows no frame or script for
  it. A new cut is a new address: `store/play/metadata/en-GB/video_url.txt` in the app repo.
- **Links to it:** the home page (box under the exam chooser, guide list, one answer), the AM2 knowledge, mock, online test and
  checklist pages, safe isolation, `/exams/`, `/faq/`, the experienced worker page, and the footer of every page. The box is
  `<!--am2box-->`: the knowledge pack is for Section E, the practical app is a separate app, sold on its own.
- **Counting:** the page carries the site's own counter like every page. A press on its Play button is a `cta_click` (route play,
  campaign `am2-practical--<position>`), on its browser button a `click` to `am2.sparkwiseapp.co.uk`. No App Store words until it is live there.

## Instant start (Sparkwise, owner 20/12/2026: the browser version must come up at once)

Most first visits to the browser version start from a page of this site. While the visitor reads, the counter
(`tools/vantage-site.js`, function `warm`) gets the browser version's files into the browser's cache, so "Start in your
browser" opens it like a repeat visit. It counts nothing and sends nothing; it runs even with GPC or Do Not Track (it is
not tracking), but only on this host (not on the GitHub Pages copy).

- **How:** a hidden frame with `https://app.sparkwiseapp.co.uk/warm.html` (the app repo: `app/web/warm.html` and
  `warm.js`, made by its `tool/web/build.sh`, runbook `~/Code/sparkwise/docs/web-sales.md` "Speed"). That page always
  names the current release's files, so an app release never needs a site rebuild. Its script fetches them from its own
  host, which the browser caches exactly as the app's own requests (same site, same request type); a frame is used
  because a prefetch or fetch made by this page itself did not warm WebKit (measured, see below).
- **When:** only on a page with a browser button, after the page's load event, while the page is on screen: 3 s on screen
  and half a screen scrolled or a sample question answered or revealed, or 12 s on screen. Never with Save-Data (the
  script checks `navigator.connection.saveData`, and the app host answers `warm.html` with an empty 204 to a `Save-Data:
  on` request, for browsers without the connection API) and never on 2G or 3G (`effectiveType`). Not on a press of
  the button itself: the press leaves the page and stops any unfinished download, so it would cost data and save nothing.
- **Cost:** a visitor who triggers it downloads about 3.9 MB (Chrome, Edge) or 4.5 MB (Safari, CanvasKit's full build) once;
  a visitor who leaves within 3 s, or does not scroll or answer and leaves within 12 s, downloads nothing extra. The page
  itself is unchanged (about 30 KB; the script grew by about 0.5 KB compressed, deferred, after the first paint).
- **CSP:** `frame-src https://app.sparkwiseapp.co.uk/warm.html` (nothing else may be framed); `script_guard()` refuses any
  other `frame-src`, and any `frame-src` on the other brands. The app host lets only this site frame that one page
  (`frame-ancestors https://sparkwiseapp.co.uk`).
- **Privacy page:** says so under "This website" ("A faster start for the browser version").
- **Turn it off:** remove the `warm(...)` call in `tools/vantage-site.js` (and the `frame-src`), build, commit, deploy;
  or, with no site release, delete `warm.html` from the app's build (the frame then gets a 404 and downloads nothing).

Measured 20/12/2026 from the UK, from a cold browser profile: open `/pat-testing-exam-2377/`, read about 10 s (scroll,
answer one sample question), press "Start in your browser". Times from the press; bytes over the wire after it.
Phone = 9 Mbit/s down, 150 ms; Chromium also 4x slower CPU (WebKit: network shaped by a local proxy, CPU not slowed).
Usable = the app's first screen drawn with the question pack (`sparkwise-ready`). Before: 2 to 3 runs; after: 3 runs.

| | before: boot screen / first frame / usable / bytes | after |
|---|---|---|
| Chromium, phone | 0.28-0.37 s / 4.0-4.1 s / 4.6-4.7 s / 3.9 MB | 0.19-0.25 s / 1.15-1.33 s / 1.7-1.95 s / 3 KB |
| Chromium, fast | 0.29-0.38 s / 0.74-0.82 s / 1.0-1.1 s / 3.9 MB | 0.11-0.14 s / 0.39-0.42 s / 0.68-0.72 s / 3 KB |
| WebKit, phone network | 0.53-0.70 s / 4.2-4.3 s / 5.0-5.2 s / 4.6 MB | 0.25-0.27 s / 0.52-0.57 s / 0.62-0.68 s / 4 KB |
| WebKit, fast | 0.21-0.41 s / 0.88-1.05 s / 1.0-1.15 s / 4.6 MB | 0.10-0.14 s / 0.39-0.42 s / 0.48-0.52 s / 4 KB |

The storefront page itself: load 0.55-0.66 s (Chromium phone) and 0.31-0.52 s (fast), 29 to 31 KB, before and after.
The frame opened 3.0 s after the load in every run. With Save-Data (Chromium) no frame, nothing extra; with the
`Save-Data` header only (WebKit) the frame got the empty answer, about 6 KB extra (one connection); on a 3G-like
connection (Chromium, `effectiveType` 3g) no frame. The counter's events were the same (`pageview`,
`question_reveal`, `cta_click`, at the same moments), nothing reached Vantage from the frame, and the browser version
sent `app_open` (with the link's `utm_*` tags) only after the press. Tried and dropped: `<link rel=prefetch>` and
`fetch(no-cors)` from this page itself. Chromium reused both, but WebKit downloaded nothing with either (no prefetch;
the fetch did not go out in the test), and both would need the release's file names on this site (a rebuild per app
release) and, for fetch, `connect-src` to the app host.
Harness (not in the repo): a local proxy counting every byte, Playwright persistent profiles (a throwaway WebKit
context has no disk cache and reuses nothing, which would hide the effect).

## From nothing (order matters)

```bash
python3 deploy/cloudflare.py dns           # Sparkwise: proxied A apex + www
python3 deploy/cloudflare.py origin-cert   # Origin CA cert -> kodfu-box
deploy/godaddy-a.sh                        # A bluebell|hivis|tickover|fareback -> 65.108.102.251
deploy/deploy.sh                           # releases (dirs must exist before the vhosts serve)
deploy/deploy.sh nginx                     # five vhosts, one nginx -t + reload
python3 deploy/cloudflare.py settings      # Full (Strict), Always HTTPS, TLS 1.2, AOP
python3 deploy/cloudflare.py redirect      # www -> apex 301
deploy/deploy.sh check
```

## Content rules (owner conventions)

- Privacy policies and terms stay legally identical in substance; only factual errors are fixed, and
  the page's "Last updated" date moves when its text changes.
- Exam sites: never imply official status, no logos, never copy BS 7671 / handbook / official
  question-bank text, never promise a pass; only shipped (verified) questions are published; every
  page carries the brand disclaimer (Sparkwise, since 28/11/2026: "Not affiliated with or endorsed
  by the IET, BSI, City & Guilds, EAL, NET, the ECS, the JIB, NICEIC, NAPIT, MCS, HSE or OZEV", the
  bodies the 1.2.0 paywall names). Tickover must not promise plate lookup or MOT history (plate lookup is
  unavailable, `~/Code/tickover/docs/api-access.md`). FareBack's `/#delete` section is linked from
  Google Play's data-deletion field: keep the id.
- No cookies anywhere. No analytics or trackers, except the Sparkwise site's own counter ("Site tracking", owner decision
  20/12/2026); support email gurkancaner@kodfu.com everywhere.

## Search Console

Sparkwise: Domain property `sparkwiseapp.co.uk`, verified by a DNS TXT record on the apex
(`python3 deploy/cloudflare.py txt 'google-site-verification=…'`). The kodfu.com subdomains: URL-prefix
properties (or the `kodfu.com` Domain property, verified by a GoDaddy TXT). The token comes from the
Search Console UI (owner's Google account). Submit each `https://<host>/sitemap.xml`.

## IndexNow (Sparkwise only, SEO pass 2, 20/12/2026)

IndexNow tells Bing (and Yandex, Seznam and the other engines that share it; Google does not use it) which pages
changed, without a Bing account. How it works here:
- **Key:** `indexnow_key` in the Sparkwise config in `tools/build.py` (32 hex characters, public by design). The build
  writes it as `sparkwise/<key>.txt`, served at `https://sparkwiseapp.co.uk/<key>.txt`. Changing the key: new value,
  build, commit, deploy; the old file disappears with the release.
- **Send:** `deploy/deploy.sh sparkwise` reads the release it replaces (the `current` link on kodfu-box names its commit),
  then runs `python3 tools/indexnow.py <previous commit> HEAD`: every Sparkwise URL whose content hash in
  `src/lastmod.json` changed or is new, and is in the sitemap, at most 100, in one POST to `https://api.indexnow.org/indexnow`.
  HTTP 200 or 202 is success; 403 means the key file was not reachable. The step never fails or holds up a deploy (10 s
  timeout, every error printed and ignored) and never runs for the other brands.
- **Try it without sending:** `python3 tools/indexnow.py <old commit> HEAD --dry-run`.
- Bing Webmaster Tools: set up 22/12/2026 (`docs/seo-strategy.md`, "Bing Webmaster Tools").

## History

- 04/11/2026: support, privacy and terms pages on GitHub Pages (`gurkanbirer.github.io/kodfu-apps-site`).
- 26/11/2026: Pages switched off, then back on the same day as a temporary host.
- 27/11/2026: the five sites go live on kodfu-box (this runbook); Pages kept, with canonical links to the new hosts.
- 02/12/2026: Burnerwise (CCN1 gas revision, Android only) added at burnerwise.kodfu.com: home, privacy and terms only, no Play link until the listing is live (then set `promote` and `on_play` to True in `tools/build.py` and add the buttons).
- 03/12/2026: Burnerwise became a conversion site (owner: "siteyi seo ve convertiona dönük yap"): 21 pages (home, guide, re-assessment, mock exam, questions and answers, GSIUR regulation finder, FAQ, practice hub and 11 topic pages from the shipped pack), share card, screenshots. One switch for the Play launch: `on_play` in `SITES["burnerwise"]` (False: every Play button is a "Coming soon to Google Play" label, no sticky bar; True: live buttons with install referrers). `css_extra` in a site's config adds CSS for that site only, so the shared stylesheet and the other sites' files stay byte-identical.

## Google Search Console (27/11/2026)

Account `info.kodfu@gmail.com`. Domain property `sc-domain:sparkwiseapp.co.uk`, verified by a DNS TXT record in the
Cloudflare zone (`deploy/cloudflare.py txt …`; keep the record). URL-prefix properties `https://bluebell.kodfu.com/`,
`https://hivis.kodfu.com/`, `https://fareback.kodfu.com/`, `https://tickover.kodfu.com/`, verified by the HTML file
`googleea66026b8981bf38.html`: it lives at the repo root and `tools/build.py` copies it to every host's root. Do not delete
it, or those properties lose verification. Every host's `sitemap.xml` is submitted.

## Sparkwise exam pages (1.2.0, 28/11/2026)

Sparkwise 1.2.0 sells each new exam on its own inside the one app (owner decision 27/11/2026 in
`~/Code/exam-apps/AGENTS.md`; product ids and prices in `~/Code/sparkwise/config/sparkwise.json` `PRODUCTS`):
PAT 2377 £7.99, EV 2921-34 £7.99, 2391-52 + 2391-50 + 2391-51 £9.99, ECS ESU £7.99, AM2 knowledge £9.99,
EWA entry test £7.99, solar PV 2922 + battery 2923 £7.99; Pro £12.99 still covers 18th Edition + ECS HS&E;
All exams £24.99. `PACKS` in `tools/build.py` holds each pack's page, price, sources and screenshots, and a
fragment with `pack: <key>` gets that pack's sticky bar, app boxes, closing card and sources. Counts are
unique question ids (`{{count:a|b}}`), never sums of shared topic files. The pages went live with 1.2.0 on Play
(28/11/2026) and are deployed like any other page.

Educated guesses (28/11/2026, site session; the owner can override):
- URLs name the exam and its code: `/pat-testing-exam-2377/`, `/ev-charging-exam-2921/`,
  `/inspection-testing-exam-2391/` (one page for all three 2391 exams, as they are one unlock),
  `/ecs-electrical-safety-unit/`, `/am2-knowledge-test/`, `/ewa-entry-test/`,
  `/solar-pv-battery-exam-2922-2923/` (one page, one unlock), and a hub `/exams/` ("All 12 exams" in the nav).
- Each page: crumb, h1 for the search, Play button + "try free questions" anchor, the real format (with the
  awarding body's page linked), what the exam covers (real question split where published + app counts),
  a free sample of 8 to 10 shipped questions (one per topic, picked by the build; `ids=` pins them), the
  "You've seen N of M" card, how to prepare, 4 to 5 FAQ (FAQPage JSON-LD), the pack's closing card and a
  sources card headed "Where the exam facts come from" (the copy rule for these pages bans the word
  "official"; older pages keep their "Official sources" card).
- Screenshots: real 1.2.0 emulator screens (`/private/tmp/claude-501/sparkwise-test/`, 1080×2400) resized
  to 480×1067 WebP (`src/sparkwise/screens/11-*`, `2x-pat-*`, `3x-am2-*`, `4x-ewa-*`, `50-2391-paywall`);
  `screens` entries carry their size. EV, ESU, 2391 and solar have no screens of their own yet, so they show
  the exam switcher, a PAT or AM2 answered question and the PAT/2391 unlock screen, with honest alt text.
  Replace them with exam-specific shots when the store screenshots for those exams exist.
- Pass marks that the awarding body gives only as "about 75%" (2921, 2391, 2922/2923) are written that way;
  the app's mock cut-off is named as Sparkwise's. AM2 Section E: NET does not publish a pass mark, so the
  page says so and calls the app's 32/45 a working figure.
- Mobile layout: tables of 3 columns at most; the exam list on `/exams/` is a link list, not a table.

## FareBack: rights site and the move to fareback.co.uk (28/11/2026)

Owner decision 28/11/2026 (`~/Code/fareback/AGENTS.md`, "FareBack becomes the best commuter app, and fareback.co.uk a
full rights site"): the FareBack site becomes a full UK rail passenger-rights site, like sparkwiseapp.co.uk for the exams,
on its own domain `fareback.co.uk`, and `fareback.kodfu.com` then redirects there. The coordinator buys the name on
Cloudflare Registrar after the owner confirms the price; the site agent switches nothing until the zone exists.

**Pages** (`src/fareback/`): `/` (commuter-first home; keeps `id="delete"`), `/delay-repay/` (the old `/guide/` merged in;
`/guide/` is a noindex stub with a meta refresh and nginx 301s it), `/train-companies/` + one page per train company,
`/season-tickets/`, `/split-tickets/`, `/missed-connections/`, `/cancelled-trains/`, `/strikes/`, `/rejected-claim/`
(template letter), `/rail-ombudsman/`, `/commuters/`, `/faq/`, `/support/` (the old home: contact, app help, `#delete`
again), `/privacy/`, `/terms/`.

**Train company pages** are generated by `fareback_operators()` in `tools/build.py` from `src/fareback/operators.json`
(26 companies, the same set as `~/Code/fareback/shared/rules/operators.v1.json`). Every fact in that file was read on the
company's own pages on 28/11/2026 (`checked`; sources per company, shown on each page). To update a company: edit its entry
(and `checked` if you re-read all of them), rebuild. Where a company does not publish something (season divisors,
postal option, payout list) the page says so instead of guessing. Facts for the rights pages: National Rail Conditions of
Travel (edition from 30/07/2026), ORR, Rail Ombudsman and the research in `~/Code/fareback/docs/passenger-rights-facts.md`.

**Copy rules** (FareBack): describe only what the app on Google Play does today (the live-data listing,
`~/Code/fareback/store/listing/en-GB/android/full_description.txt`); features still being built are listed in
`docs/fareback-pending-features.md` with the lines to add once 1.1.0 is live. No operator logos or colours, never
"official", never imply FareBack is a train company or National Rail; footer keeps the "not affiliated" line; the
sources card on FareBack pages is headed "Where these facts come from".

### The one setting

`FAREBACK_HOST` in `tools/build.py` (default `fareback.kodfu.com`; the environment variable of the same name overrides it
for a test build) sets canonical links, `og:url`, JSON-LD, `sitemap.xml`, `robots.txt` and the Play referrer's
`utm_source`. `deploy/deploy.sh` reads the same line: `host fareback`, the vhosts it installs and `check`. With
`fareback.co.uk`, `deploy/deploy.sh nginx fareback` installs `deploy/nginx/fareback.co.uk.conf` and replaces the
`fareback.kodfu.com` vhost with `deploy/nginx/fareback.kodfu.com.redirect.conf` (every path 301 to
`https://fareback.co.uk$request_uri`; the Search Console verification file is still served so the old property stays
verified). Browsers keep the `#fragment` across a redirect, so the Play Data safety URL `https://fareback.kodfu.com/#delete`
lands on `https://fareback.co.uk/#delete`.

`deploy/cloudflare.py` takes `--domain fareback.co.uk` (or `CF_DOMAIN`); without it everything is exactly the Sparkwise
behaviour. For fareback.co.uk the box files are `/etc/nginx/fareback/cf-origin.{pem,key}` + `cf-origin-pull-ca.pem` and the
Mac copy is `~/.config/fareback/origin/`.

### Switch-over, in order (done 29/11/2026)

Done 29/11/2026 (commit `7801165`): all steps below ran as written. The Cloudflare edge certificate took about two
minutes to validate after `dns` (HTTPS handshakes fail until then). Search Console: `sc-domain:fareback.co.uk` verified
by DNS TXT, sitemap submitted (read OK), Change of Address from `https://fareback.kodfu.com/` started 29/11/2026.
Still open for the coordinator / app agent: Play Console URLs and the app's in-app links (old URLs keep working via 301).

```bash
cd ~/Code/kodfu-apps-site && git pull --rebase
python3 deploy/cloudflare.py --domain fareback.co.uk status        # zone active, Cloudflare name servers
python3 deploy/cloudflare.py --domain fareback.co.uk dns           # proxied A apex + www -> 65.108.102.251
python3 deploy/cloudflare.py --domain fareback.co.uk origin-cert   # Origin CA cert + key -> /etc/nginx/fareback/
python3 deploy/cloudflare.py --domain fareback.co.uk settings      # Full (Strict), Always HTTPS, TLS 1.2, AOP, NEL off
python3 deploy/cloudflare.py --domain fareback.co.uk redirect      # www -> apex 301
# 1. tools/build.py: FAREBACK_HOST = os.environ.get("FAREBACK_HOST", "fareback.co.uk")
# 2. src/fareback/privacy.html: the "These web pages are served from ..." item becomes
#    "These web pages are served from our own server at fareback.co.uk (hosted by Hetzner) through <strong>Cloudflare</strong>,
#    which delivers the pages and protects the site and so processes visitors' IP addresses; a copy is also on
#    <strong>GitHub</strong> Pages for now. The pages use no cookies, trackers or third-party scripts."
#    and "Last updated" moves to the switch date (a factual change: the host and Cloudflare).
# 3. README.md table, the "What runs where" row above and docs/seo-strategy.md "Sites and goals": fareback.co.uk.
python3 tools/build.py fareback && python3 tools/linkcheck.py fareback
git add -A && git commit -m "FareBack: move to fareback.co.uk"
deploy/deploy.sh fareback            # release first (same files, new canonical host)
deploy/deploy.sh nginx fareback      # fareback.co.uk vhost + fareback.kodfu.com 301, one nginx -t + reload
deploy/deploy.sh check               # incl. www.fareback.co.uk 301 and fareback.kodfu.com 301, all sitemap URLs 200
curl -sI https://fareback.kodfu.com/privacy/ | grep -i '^location'   # https://fareback.co.uk/privacy/
git push origin main
```

Then, outside this repo (coordinator / app agent; each needs the owner's accounts):
- Search Console (`info.kodfu@gmail.com`): add the Domain property `sc-domain:fareback.co.uk`, verified with
  `python3 deploy/cloudflare.py --domain fareback.co.uk txt 'google-site-verification=…'` (token from the Search Console
  UI); submit `https://fareback.co.uk/sitemap.xml`; on the old `https://fareback.kodfu.com/` property run **Change of
  Address** to fareback.co.uk. Keep the old property and `googleea66026b8981bf38.html`.
- Play Console: privacy policy URL `https://fareback.co.uk/privacy/`, Data safety deletion URL
  `https://fareback.co.uk/#delete`, website `https://fareback.co.uk/` (the old URLs keep working through the 301, so
  this is not urgent). The app's in-app links (`~/Code/fareback`) move in its next release.
- Leave GoDaddy's `A fareback` record and the `*.kodfu.com` wildcard cert in place: the 301 needs them. Never delete
  the A record (the wildcard points elsewhere and would answer 200 for the name).
- Rollback: set `FAREBACK_HOST` back to `fareback.kodfu.com`, rebuild, commit, `deploy/deploy.sh fareback`,
  `deploy/deploy.sh nginx fareback` (reinstalls the normal fareback.kodfu.com vhost; the fareback.co.uk vhost stays
  installed and harmless).

Educated guesses (28/11/2026, FareBack site session; the owner can override):
- One page per company in `operators.v1.json` (26), URL `/train-companies/<name>/`; West Midlands Railway and London
  Northwestern Railway share one page (`/train-companies/west-midlands-railway/`), as in the app's rules file; Stansted
  Express is covered on the Greater Anglia page.
- The old support home moved to `/support/`; the home page is the commuter landing and repeats the full `#delete`
  section so the Play deletion URL stays on `/`.
- `/guide/` is merged into `/delay-repay/` (301 on nginx + a noindex stub for the GitHub Pages copy and bookmarks).
- No calculator page: the CSP forbids scripts, so `/delay-repay/` and `/season-tickets/` carry static worked-example
  tables instead.
- The brand mark is an SVG redrawn from the Play icon (ticket with a return arrow, Refund Green); the font stays the
  system stack (Figtree is not bundled on the sites).
- Screenshots: the seven framed Play screenshots (`~/Code/fareback/store/screenshots/android/`, 1080×1920) resized to
  480×853 WebP in `src/fareback/screens/`.
