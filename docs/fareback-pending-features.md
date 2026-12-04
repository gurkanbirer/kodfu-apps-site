# FareBack: site lines waiting for an app release

The FareBack site describes only what the version on Google Play does today (owner rule "every feature we sell must
visibly work", 28/11/2026). Lines for features that are not on Play yet wait here until the release is live and its
listing names the feature.

## Done

- 29/11/2026: FareBack 1.1.0 (versionCode 3634611) live on Google Play production at 100% (coordinator, Play API; listing
  `~/Code/fareback/store/listing/en-GB/android/full_description.txt`). Added to the site the same day: delay evidence and
  the Delay evidence PDF, the dated claim record, challenge letters with the 20 working day / 40 working day / 12-month
  dates and reminders (free), journeys with up to 2 changes, split tickets and missed connections (Pro), the monthly
  reliability report with a PDF (Pro), strike-day notes for season ticket holders, the refund route for cancelled trains,
  the free 28-day look-back preview. Pages: home, closing card, train company pages, `/delay-repay/`, `/rejected-claim/`,
  `/rail-ombudsman/`, `/split-tickets/`, `/missed-connections/`, `/season-tickets/`, `/cancelled-trains/`, `/strikes/`,
  `/commuters/`, `/faq/`, `/support/`.

## 1.2.0 (Claim Coach without AI): live on the site since 02/12/2026

Reason-based replies to a rejected or underpaid claim, "Before you send" and the ticket reader are written into the
fragments inside `<!--v12-->…<!--/v12-->` (the 1.1.0 wording they replace sits in `<!--v11-->…<!--/v11-->`). They go
live with one setting: `FAREBACK_PLAY_VERSION = "1.2"` in `tools/build.py`, after Google Play production shows 1.2.0
(read only: open an edit, `GET tracks/production`, delete the edit; `~/Code/fareback/tool/release/play.py` has the
`Play` class). Pages with gated lines: home, `/commuters/`, `/faq/`, `/support/`, `/privacy/` (ticket reader paragraph,
on-phone list, Last updated 01/12/2026), `/rejected-claim/` and its four reason pages, `/check-before-you-claim/`, every
train company page (button under "Why claims get rejected"). Status: see the log at the end of this file.

## AI rejection reader (Claim Coach C1): live 03/12/2026 (privacy and site copy)

Owner decision 03/12/2026 (`~/Code/fareback/AGENTS.md`): the model is DeepSeek V4.1 Flash (`deepseek-4-1-flash-1017`),
hosted and run by Verda (Verda Cloud Oy, Finland) on `inference.verda.com`; nothing goes to Anthropic or to DeepSeek the
company. The Anthropic-based draft that stood here (01/12/2026) is withdrawn.

**Privacy policy: live since 03/12/2026** (`/privacy/#rejection-reader`, worded "when you choose to use the rejection
reader", true before and after the switch). What it states about Verda, and where each point comes from (read
03/12/2026):
- Entity: "Verda (Verda Cloud Oy)" is the Supplier (Terms and Conditions, preamble); Verda Cloud Oy (Finland) is the
  primary controller of its own customer data (Privacy Policy, last updated 30/10/2026); Helsinki office address in the
  site's structured data. Business ID: not found on Verda's pages, so not stated.
- Processor: Schedule 2 Data Processing Terms ("The Supplier shall act as a Processor on behalf of the Customer"); AI
  Terms (Schedule 5) cl. 4.7; Trust Center FAQ "Do I need to sign a separate DPA?": no, the Data Processing Terms are
  part of the Terms and Conditions (https://verda.com/terms-and-conditions#schedule-2-data-processing-terms).
- Training: Schedule 5 cl. 4.5 "The Supplier does not use Input, Output or Customer Models to train any AI Model";
  Trust Center FAQ says the same.
- Retention: Trust Center FAQ "Prompts and outputs are not stored … Request context is held briefly in an in-memory cache
  and evicted within 2 hours … operational metadata … 60 days for inference logs and 90 days for the central log
  database"; Schedule 5 cl. 4.3 allows retention "where required by applicable law or enforcement authorities".
- Location: Trust Center FAQ "Verda inference is provided from Germany (Europe)." The model page itself
  (verda.com/models/deepseek-v4-1-flash) names no location.
- Third parties: Trust Center FAQ: no request data is sent to the model developer or any other third party; no
  sub-processors for inference.
Sources: https://verda.com/terms-and-conditions (last updated 30/10/2026), https://verda.com/privacy-policy,
https://trust.verda.com/faq#ai-inference-and-models. Re-read them if Verda changes its terms; the policy quotes them.

**Site copy: written, off.** `FAREBACK_COACH_LIVE` in `tools/build.py` (the line ends `"FAREBACK_COACH_LIVE", "0") == "1"`; change the `"0"` to `"1"`, or build with `FAREBACK_COACH_LIVE=1` to preview). Fragments wrap the copy in
`<!--coach-->…<!--/coach-->` (shown only when on) and the wording it replaces in `<!--nocoach-->…<!--/nocoach-->`.
Turn on when the coordinator says the coach is live on prod (`COACH_PROD=on`, app 1.2.2 on Play): flip it,
build, link check, commit, deploy, push. Pages: home, `/rejected-claim/` and its four reason pages, `/commuters/`,
`/faq/`, `/support/`. Money (architecture §1): reading the reply is free (3 a month), the first drafted reply is free,
then Pro; the copy says only "free to try" and "Pro" where it names a price rule.
Also still for the coordinator: Play Data safety for the shared text (processed ephemerally).

## Flights in the app (UK261, owner decision 03/12/2026): written, off

Owner 03/12/2026 (`~/Code/fareback/AGENTS.md`, top entry): FareBack grows to flights, "claim it yourself" (the app works
out the right and the amount, writes the letter, keeps the record, the dates and the next step; the user sends it; no share
of the money). The **free flight guides** under `/flights/` and the `/more-rights/` hub are live since 03/12/2026 and say
plainly that the app does train claims only. The copy that presents the app's flight feature is written and **off**:

- Switch: `FAREBACK_FLIGHTS_LIVE` in `tools/build.py` (the line ends `"FAREBACK_FLIGHTS_LIVE", "0") == "1"`; change the
  `"0"` to `"1"`, or build with `FAREBACK_FLIGHTS_LIVE=1` to preview).
- Fragments: `<!--flights-->…<!--/flights-->` (shown only when on: an app box per page, positions `inline-flights`,
  `inline-cancelled`, `inline-connection`, `inline-extraordinary`, `inline-evidence`, `inline-letter`, `inline-rejected`,
  `inline-flight` on airline pages) and `<!--noflights-->…<!--/noflights-->` (the "the app does not handle flights" lines
  they replace). The chrome of every page under `/flights/` and `/more-rights/` (header pitch, sticky bar, notice, footer
  disclaimer, closing card) comes from `FB_FLIGHT_CHROME[FAREBACK_FLIGHTS_LIVE]` in `tools/build.py`.
- **Condition to flip it:** a FareBack release whose flight feature is live on **Google Play production** (Play Developer
  API, read only: `GET tracks/production` shows that version at 100% or completed) **and** the Play listing names flights.
  Then re-read the "on" copy against what that release actually does (free vs Pro, which steps it covers, whether it keeps
  receipts and reminds at eight weeks) and correct it before flipping; then build, link check, commit, deploy, push.
- Gated since 04/12/2026: home `#more-rights` and Pro list, `feature_list` JSON-LD, `/faq/`. Still not gated: the site
  `pitch`, the train closing card (`cta`) on train pages and `/support/`.
- Facts behind every figure: `docs/fareback-flight-pages-sources.md`.

## TfL refunds in the app (London, owner decision 03/12/2026): written, off

The **free London guides** under `/london-travel/` are live since 03/12/2026 and say the app does not claim TfL refunds.
The copy that presents the app's TfL feature is written and **off**:

- Switch: `FAREBACK_LONDON_LIVE` in `tools/build.py` (the line ends `"FAREBACK_LONDON_LIVE", "0") == "1"`; build with
  `FAREBACK_LONDON_LIVE=1` to preview).
- Fragments: `<!--london-->…<!--/london-->` (app boxes, positions `inline-london`, `inline-tube`, `inline-dlr`,
  `inline-overground`, `inline-elizabeth`, `inline-maxfare`, `inline-refused`) and `<!--nolondon-->…<!--/nolondon-->`
  (the "does not claim TfL refunds" lines). Chrome of London pages: `FB_LONDON_CHROME[FAREBACK_LONDON_LIVE]`;
  `/london-travel/refund-or-delay-repay/` (meta `chrome: train`) keeps the train pitch, sticky bar and closing card in
  both states, because train company Delay Repay is what the app does today.
- **Condition to flip it:** a FareBack release whose TfL refund feature is live on **Google Play production** (Play
  Developer API, read only: `GET tracks/production` shows that version at 100% or completed) **and** the Play listing
  names it. Re-read the "on" copy against that release first (it must never sign in to the user's TfL account: TfL's
  open data terms forbid scraping the Oyster site; reminders at 48 hours and before 28 days / 8 weeks only if the app
  really sends them; free vs Pro), then build, link check, commit, deploy, push.
- Gated since 04/12/2026: home `#more-rights` paragraph and Pro list, `feature_list` JSON-LD, `/faq/`. Still not gated: `/support/`.
- Facts behind every figure: `docs/fareback-london-pages-sources.md`.

## Parking ticket appeals in the app (owner decision 03/12/2026): written, off

The **free parking guides** under `/parking-tickets/` are live since 03/12/2026 and say the app does not handle parking
tickets. The copy that presents the app's parking feature is written and **off**:

- Switch: `FAREBACK_PARKING_LIVE` in `tools/build.py` (the line ends `"FAREBACK_PARKING_LIVE", "0") == "1"`; build with
  `FAREBACK_PARKING_LIVE=1` to preview).
- Fragments: `<!--parking-->…<!--/parking-->` (app boxes, positions `inline-parking`, `inline-pcn`, `inline-private`,
  `inline-code`, `inline-keeper`, `inline-grounds`, `inline-letters`, `inline-ignored`) and `<!--noparking-->…<!--/noparking-->`.
  Chrome of parking pages: `FB_PARKING_CHROME[FAREBACK_PARKING_LIVE]`; `/parking-tickets/station-car-park/` (meta
  `chrome: train`) keeps the train pitch, sticky bar, closing card and its train app box in both states.
- **Condition to flip it:** a FareBack release whose parking appeal feature is live on **Google Play production** (Play
  Developer API, read only: `GET tracks/production` shows that version at 100% or completed) **and** the Play listing
  names it. Re-read the "on" copy against that release first (which ticket types and nations it handles, whether it
  reminds before each deadline, free vs Pro; it must never file or sign anything for the user or suggest a false
  statement), then build, link check, commit, deploy, push.
- Gated since 04/12/2026: home `#more-rights` paragraph and Pro list, `feature_list` JSON-LD, `/faq/`. Still not gated: `/support/`.
- Facts behind every figure: `docs/fareback-parking-pages-sources.md`.

## FareBack 1.3.0 train features: written, off (04/12/2026)

Claim form filling ("Fill in this page": Pro, the first filled claim free; the copy drawer stays free) and booking e-mail
import (share, open with or paste; read on the phone; free) are in `<!--v13-->…<!--/v13-->` (shown only when
`FAREBACK_PLAY_VERSION` is "1.3" or later; `<!--pre13-->…<!--/pre13-->` is the counterpart, unused so far). Pages: home
(steps 1 and 4, Free and Pro lists), `/faq/` (two questions, "claim for me", "cost"), `/support/` (How FareBack works,
"Does FareBack claim for me?"), `feature_list` JSON-LD. **Condition:** Play production shows 1.3.0 (read only, as for
1.2.0) and its listing names the features; then set `FAREBACK_PLAY_VERSION = "1.3"`, build, link check, commit, deploy,
push. Facts: `~/Code/fareback/docs/architecture/more-claims-form-fill.md`, `more-claims-email-import.md`.
The watch app is not on the site anywhere (not on Play yet).

## Yearly-only Pro price: written, off (04/12/2026)

Owner decision 03/12/2026 (`~/Code/fareback/AGENTS.md`, "FareBack Pro is sold yearly only"): £12.99 a year, renews every
year at the same price, 7-day free trial; the £1.99 monthly plan goes; monthly subscribers keep Pro until they cancel.

- Switch: `FAREBACK_YEARLY_PRICE_LIVE` in `tools/build.py` (the line ends `"FAREBACK_YEARLY_PRICE_LIVE", "0") == "1"`;
  change the `"0"` to `"1"`, or build with `FAREBACK_YEARLY_PRICE_LIVE=1` to preview).
- Fragments: `<!--monthly-->…<!--/monthly-->` (today's wording) and `<!--yearly-->…<!--/yearly-->`; meta lines
  `sticky-yearly:` and `description-yearly:` replace `sticky:` / `description:` when on; in `tools/build.py` the
  `appcta_sub`, `pro_line`, the train closing card and `FB_PRO_PAYS` (the "one delay pays £2.50 …" line in operator and
  route app boxes, which cannot hold tags because app boxes are comments). Pages: home, `/commuters/` (the table's last
  column becomes "claims like it to cover a year of Pro": 6, 3, 3, 2), `/faq/`, `/rejected-claim/`, `/support/`,
  `/terms/`, and every app box and closing card. Off builds byte-identical to the output before the switch existed
  (checked 04/12/2026); on leaves no "£1.99" in any FareBack page.
- **Condition to flip it:** the FareBack release with the yearly-only paywall is live on Google Play production and
  the monthly base plan is off sale. When flipping, also move `/terms/` "Last updated" and its `updated:` meta to that
  day (the price text changes), then build, link check, commit, deploy, push.

## Live since 04/12/2026 (FareBack 1.3.0 on Google Play production, 16:48 Console time)

The coordinator confirmed 1.3.0 on Play production; the committed defaults in `tools/build.py` are now
`FAREBACK_PLAY_VERSION = "1.3"`, `FAREBACK_FLIGHTS_LIVE`, `FAREBACK_LONDON_LIVE`, `FAREBACK_PARKING_LIVE` and
`FAREBACK_YEARLY_PRICE_LIVE` on (`"1"`), so every later build keeps them. The sections below describe how each was
gated; they stay for reference and for switching one off again (set its default back to `"0"`, build, deploy).
Terms "Last updated" stays 4 December 2026 (the yearly price went live the same day as the 1.3.0 terms text).
Added at go-live: the train header pitch and the train closing card name the live kinds (`FB_MORE_KINDS` in
`tools/build.py`, built from the three switches) and the closing card's small line and the train footer disclaimer
cover flights, London travel and parking; `/support/` has a "Flights, London travel and parking tickets" section
(`#more-claims`, gated per kind; its heading follows the flights switch). The watch app is still not mentioned.

## Log

- 04/12/2026: privacy policy and terms updated and deployed for the 1.3.0 features (wording "in versions of the app that
  have them", true before and after the release): My details in secure storage, booking e-mail import and claim form
  filling on the phone, flight / London / parking claims kept on the phone (the server only serves their rules files),
  terms: form filling is not submitting, flights / TfL / parking "not a law firm, not legal advice", affiliations,
  OurAirports. Yearly price and the v13 gate written, off. Kind copy (switches still off) corrected against the 1.3.0
  build: flight evidence box no longer says FareBack keeps receipts (it lists them in letters), the connection box no
  longer asks for each leg (first and last airport only), each "on" closing card names the money rule (check free, first
  claim of the kind free, later ones Pro); new gated lines in home `#more-rights` and the Pro list, `/faq/` (one question
  per kind) and `feature_list`. Still ungated for the kinds: the site `pitch`, the train closing card and `/support/` (done at go-live the same day).

- 01/12/2026: 1.2.0 lines prepared behind the gate; Play production polled read-only every 15 minutes.
- 03/12/2026: coach live in prod since 03:42 UTC (server `2f96fbe`, app 1.2.2 on Play, Verda/Germany; coordinator checked
  `/health` and the manifest). `FAREBACK_COACH_LIVE` turned on and deployed the same morning.
- 02/12/2026 00:06 UTC: Play production shows 1.2.0 (versionCode 3638875, status completed; Play Developer API, read
  only). `FAREBACK_PLAY_VERSION` set to "1.2" and deployed the same night; privacy policy Last updated 02/12/2026.
- 03/12/2026: parking guides live (`/parking-tickets/`, 10 pages); `FAREBACK_PARKING_LIVE` written and off (no FareBack release with parking appeals on Play). Airline pages state licence classes from the flight sheet's section 13.
- 03/12/2026: London guides live (`/london-travel/`, 9 pages); `FAREBACK_LONDON_LIVE` written and off (no FareBack release with TfL refunds on Play).
- 03/12/2026: flight guides live (`/flights/`, 12 guide pages, 12 airline pages, `/more-rights/`); `FAREBACK_FLIGHTS_LIVE` written and off (no FareBack release with flights on Play).

## Other

Add rows here (feature, page, line to add) when the app agent builds something not yet on Play.
