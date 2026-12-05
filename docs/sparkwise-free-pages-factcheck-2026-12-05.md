# Sparkwise free pages: independent fact check (05/12/2026)

Checker: an agent that wrote none of the pages. Scope: the uncommitted fragments under `src/sparkwise/` (17 new pages, the
guide hub and its 5 pages, 6 existing exam pages that gained a mini mock) plus `am2-knowledge-test.html` (older page, AM2E v1
row). Every official source below was opened on 05/12/2026 (web pages read as text, PDFs downloaded and read with
`pdftotext`). Fixes are small edits in the fragments; `tools/build.py` and the generated `sparkwise/` folder were not touched.
Build and link check were run in a private copy (see the end).

## Settled wording (used the same way on every page)

1. **AM2E v1 Section E.** NET's AM2E page (netservices.org.uk/am2e/) says 30 multiple-choice questions, maximum 1 hour, and does
   not split by version. NET's AM2E v1 Full Candidate Checklist (dated October 2026, "10.26") says "40 questions", "1.5 hours".
   Every page now gives both figures, names where each comes from and says to ask NET or the centre. AM2, original AM2S and
   original AM2E: 30 in 1 hour (NET pages). AM2S v1: 45 in 1 hour 30 minutes (NET page and pre-assessment manual v2025.03).
2. **ECS HS&E.** 50 questions, 30 minutes, 43 to pass, closed book, drawn at random from 300+ questions all printed with answers
   in the free revision guide (Preparation and Revision page; revision guide "for assessments from 6 May 2024", four answers, order
   may differ). Validity: "valid for two years" for a card application (HS&E page); once the card is issued it counts for the
   life of the card and is retaken at renewal (ECS FAQ). Review and change answers on the summary screen until Finish; Finish
   locks it (Remote Invigilation "What to expect", delegate guide). Remote sitting: desk or laptop computer, Chrome or Edge,
   webcam, plain background, alone in the room, passport or UK photo driving licence or existing ECS card (RIS pages; the online
   assessment page asks for up-to-date Windows, the 2022 delegate guide also lists Mac). Fee: the only fee list the ECS links is
   "ECS-Card-Payment-Details-Feb-2024.pdf": £46.50 + VAT (£55.80) standard, £31 + VAT (£37.20) for JIB member staff, "fees valid
   from 1st March 2024". Every page that gives the fee dates it.
3. **ECS Electrical Safety Unit.** 30 questions, 30 minutes, 21 (70%) to pass (ESU guide 06-2023). The ECS publishes no validity
   or retake rule for the ESU (ESU page, guide, card pages, FAQ, renewal page): no page says it is "taken once". Book rule: the
   guide lists no materials; the RIS Do's and Don'ts and the delegate guide forbid any reference material in a remote sitting;
   nothing is published for a centre sitting. Pages now say exactly that.
4. **18th Edition.** Exam only, five named centres read today: £125 (VAT not stated), £150 + VAT, £189 inc VAT, £196 inc VAT,
   £169 / £195 (VAT not stated). The page now states £125 to £196 and that not every centre says whether VAT is included.
   "Resit for Amendment 4": not automatically. NICEIC: "If you've already got this, we're not requiring you to upgrade to the
   latest amendment" (its page has a typo, "an this"); C&G, IET, NAPIT and ECS pages say nothing requiring existing holders to
   resit; employer, client or scheme decides.
5. **2391-52.** C&G publishes: online test 052, 60 questions, 120 minutes, open book and invigilated, pass mark approx. 75%
   (handbook v2.4); Task A visual inspection 30 minutes, no reference materials; Task B practical 2 hours 30 minutes, books for
   confirming test results only; Task C written paper 80 minutes, BS 7671, OSG, GN3 (permitted materials v3.1). C&G does not
   publish the Task A format or task pass marks: "photo coding" and resit arrangements are worded as candidate reports.
6. **EWA.** TESP: 5 years (Installation/Maintenance) or 3 years (Domestic), working solely as an electrician, not training; a
   recognised Level 2, or the entry test with typically 10+ years. The National Careers Service today gives the same 3 and 5
   years, so the two do not differ any more; the Installation eligibility page says "over five years". 18 months from enrolment
   up to the gateway submission, AM2E can be sat later (TESP FAQ). Fees: providers set their own (TESP); NAPIT entry test £140 +
   VAT (£168); C&G 2346-03 £245 (VAT may apply); NET AM2E £965, AM2E v1 £1,235 (VAT not stated).

## Per page

Format: claims checked / corrections (before → after) / reworded or cut / sources opened.

### am2-online-test.html (A4)
- Checked: Section E counts and times for AM2, AM2S, AM2S v1, AM2E, AM2E v1; registration cut-offs; four books supplied, no other
  documentation; no published pass mark, results five days after marking, general feedback statement, criteria confidential;
  "common errors"; phones and devices banned; 5 minutes reading; resit fees £190 / £280; "letters after AM2" quote.
- Corrections: none. Already gave both AM2E v1 figures.
- Sources: NET am2, am2s, am2s-v1, am2e, am2-versions pages; AM2S v1 pre-assessment manual v2025.03 (PDF); AM2E v1 checklist (PDF).

### am2-knowledge-test.html (older page, not `offer: open`)
- Correction: AM2E row "30 questions, 1 hour on the older AM2E; v1 is aligned with the revised standard, so expect the AM2S v1
  format and check with NET" → "AM2E: 30 questions, 1 hour. AM2E v1: NET's AM2E page gives 30 questions in 1 hour, but its AM2E
  v1 candidate checklist (October 2026, read 05/12/2026, linked) says 40 questions in 1 hour 30 minutes, so ask NET or your
  centre which applies". FAQ "How many questions" gained the same AM2E v1 sentence.
- Not changed: its pack sources card comes from `PACKS["am2"]` in `tools/build.py`, which lacks the checklist; the checklist is
  linked inline instead (see "Needs a decision").

### electrician-exams-guide/how-to-prepare.html
- Checked: pace table for every exam; C&G permitted materials (tabs, highlighting, shorthand cross-references allowed; notes,
  formulae, extra pages, handwritten procedures not; paper only in e-volve tests; non-programmable calculator); ECS revision
  guide, 300+ bank, ten working days, fire 9 of 50; C&G 2382 on-screen sample test link; 18th-edition.org.uk named neutrally.
- Corrections: AM2E v1 row "40 in 1 hour 30 minutes" → both NET figures, ask NET or centre. ESU book rule "The ECS guide lists no
  materials: ask your provider" → "No reference material in a remote sitting (ECS); the ECS guide says nothing for a centre
  sitting, so ask your provider".
- Sources: C&G permitted materials v3.1, 2382-26 handbook v1.0, 2382 page, 2391-52 handbook v2.4, 2377-77 handbook, 2921/2922/
  2923 handbooks; ECS Preparation and Revision, ESU guide; NET am2, am2s-v1, am2e, checklist, pre-assessment manual page; TESP
  entry test.

### electrician-exams-guide/all-exams.html
- Checked: every table row (formats, pass marks, entry rules, books); validity table (ECS cards 3 years, renew in last 6 months,
  Experienced Worker 18 months, Pre-apprentice 12 months, both not renewable); C&G fees 2382 £69, 2391-52 £157, -50 £103.20,
  -51 £106.80, 2377 £107, 2921-34 £90, 2922/2923 not published; NET recommended prices; ECS fees; TESP quarterly windows;
  Scotland and SECTT.
- Corrections: AM2E v1 row "Section E: 40 multiple choice, 1 hour 30 minutes" → both NET figures. "City & Guilds says the BS 7671
  parts of its 2391, 2922 and 2923 assessments will be aligned with Amendment 4 in due course" → only the 2391 and 2922 pages say
  it; the 2923 page says nothing. HS&E validity row gained "counts for the life of the card" (source: ECS FAQ). ESU book rule as
  above.
- Sources: all C&G, ECS, NET, TESP and NCS pages listed in its card, all opened.

### electrician-exams-guide.html (hub)
- Corrections: "A pass is valid for two years, and you apply for your card within that time" → adds "once the card is issued, the
  ECS says the pass counts for the life of the card and you take the test again when you renew". "The ECS tests are closed book"
  → "The ECS HS&E is closed book ...; for the Electrical Safety Unit the ECS bans reference material in remote sittings".
  Sources card: added ECS FAQ, RIS Do's and Don'ts, NET AM2 (the "Level 3 + AM2" route claim).

### electrician-exams-guide/apprentice.html
- Checked: Apprentice card (training agreement, no exemptions for direct applications, JIB registration recommended); 2382-26
  format and book rules; AM2S/AM2S v1 split and section times; readiness checklist signed by employer and provider before booking
  (NET pre-assessment manual page); NET prices; Skills England revised assessment plan from 17/12/2026; Gold card criteria;
  apprenticeship exemption within three years.
- Corrections: "The ECS fee list ... shows the initial grade card after a JIB registered apprenticeship as free" → it is in the
  JIB member discount table, so now "free for employees of JIB member companies listed on the ECS Employer Portal; ask your
  employer" and the document is dated (February 2024). HS&E validity line extended as in point 2 (ECS FAQ added to sources).
- Reworded: "Fault diagnosis is the section candidates most often describe re-sitting" → "a section candidates often describe
  re-sitting" (a report, not a statistic).

### electrician-exams-guide/new-to-electrical-work.html
- Checked: NCS routes (college, apprenticeship, EWA, direct application), "you will still need practical experience", GCSEs,
  3 and 5 years; GOV.UK apprentice rules (16+, not in full-time education, wage, 20% training, 8 months to 6 years); Labourer card
  routes and wording; BS 7671 award not accepted for Labourer card; ECS fee (dated); ESU not a route into training.
- Corrections: "Letting the pass run out. It is valid for two years; after that you sit it again." → two years to apply for the
  card, then life of the card, retaken at renewal. Same for the "Validity" bullet. ECS FAQ added to sources.

### electrician-exams-guide/qualified-electrician.html
- Checked: every row of the table; 2382-22 dates; 2391 audiences; fees; 2377 audience ("for practising electricians who want to
  progress"); 2921 audience; 2921/2922/2923 entry lists; last registration dates 31/08/2028 and 31/12/2027.
- Corrections: "HSE says the law does not make inspection or testing of electrical appliances a legal requirement" → HSE says the
  law requires equipment to be maintained to prevent danger but does not say what, by whom or how often, so yearly PAT is not a
  legal requirement; tester must be competent. "says the BS 7671 parts will be aligned with Amendment 4 in due course" (both
  2922 and 2923) → only the 2922 page says this.

### 18th-edition-exam-only.html (B1)
- Checked each centre page today. Corrections:
  - All Electrical Training: "Remote, £189" → "Harlow, Essex (at the centre only), £189 inc. VAT" (its page: "this exam is NOT
    taken online").
  - Sparky Training: "£202.80 / £234 (£169 / £195 + VAT)" → "£169 / £195 (VAT not stated)": the page shows £169.00 and £195.00
    with no VAT wording, so the VAT uplift was an assumption.
  - New City College: "London centres" → "Hackney (London) or Rainham (Essex)".
  - Table header "Price inc. VAT" → "Price shown"; prices now exactly as each page shows them.
  - Short answer and meta description "£125 to about £235 including VAT, most between £168 and £203" → "£125 to £196 at the five
    centres we read on 05/12/2026 (not every centre says whether VAT is included)".
  - "Across the eight centres we read ..." (three unnamed, not in the sources card) → cut; kept only what the named pages show.
- Confirmed: C&G audience wording, 16/04/2026, 60 items 120 minutes, paper copy only, permitted marks, calculator.

### amendment-4-resit.html (B2)
- Checked: publication 15/04/2026 and withdrawal of the previous version on 15/10/2026 (NICEIC page; IET says A2 transition ended
  15/10/2026 and A4 is the current edition); C&G 2382 page (16/04/2026, 2382-22 last registration 31/07/2026, last certification
  31/12/2026, "one-day refresher course or a full qualification"); NICEIC quote and expectations; NAPIT 1-day update ending in the
  2382-26 exam and CPD course with no C&G exam; ECS "current edition of BS7671" and MyECS criteria wording; NICEIC change list.
- Corrections: none. Note: the NICEIC quote silently fixes its typo ("an this"); meaning unchanged.

### 2391-52-assessment.html (B3) and 2391-52-mock-exam.html (A1)
- Checked: all four parts, times, books (permitted materials v3.1), 052 spec 13/3/11/33, pass mark approx. 75% "may be adjusted",
  18+, not for new entrants, practical test list and forms (handbook v2.4).
- Correction: NICEIC EAS sentence "asks anyone who carries out or is responsible for EICRs to hold the 2391-51 or 2391-52" →
  "the 2391-51, the 2391-52 or another acceptable qualification" (NICEIC page wording).
- Already worded as reports: photo coding format, what candidates find hard, resitting only the failed part.

### which-ecs-test.html (B4)
- Checked every card row against its card page today (Installation, Apprentice, Trainee, Labourer, Related Discipline, Building
  Controls Associate, AVIXA, CEDIA, KNX, ISCVE, Site Support Occupation), the exemptions page (3-year rule, apprenticeship
  exemption, IOSH not accepted after 31/08/2023, no partner card exemptions), CITB (CSCS) test not accepted, ESU booking by email.
- Corrections: none.

### ecs-hse-vs-electrical-safety-unit.html (B5)
- Checked side-by-side table, renewal section (wording matches point 2 and 3), same-day sitting, ESU booking routes.
- Correction: sources card gained the ECS HS&E revision guide (source of "four options each").

### is-the-ecs-test-hard.html (B6)
- Checked: 43/50, 36 seconds, random from 300+, fire 9, 2024 fire update, ten working days, "adequate preparation time", no
  refunds (FAQ), fee dated.
- Reworded: "The most common complaint is the online test itself" → "A frequent complaint is ..." (report, not statistic).
- Sources card gained the revision guide.

### ecs-test-online-at-home.html (B7)
- Checked every checklist item against the RIS pages, the online assessment page and the delegate guide (2022): artificial
  intelligence monitoring software (RIS page says "artificial intelligence program"), webcam/microphone/keyboard/mouse, Windows
  plus Chrome or Edge, delegate guide lists Mac, ID list, attention prompts, review screen, Finish locks, final validation photo,
  moderation 2 to 3 days (RIS) and 3 to 4 (delegate guide), ESU booked by email to the JIB online team (ESU page), fee dated.
- Reworded: "the problems candidates report most are with the software" → "many of the problems candidates report are with the
  software".

### ecs-health-and-safety-test-questions.html (A2)
- Corrections: table row "How long a pass lasts: Two years" → "Two years to apply for your card; once the card is issued, it
  counts for the life of the card and you take it again when you renew". FAQ "How long does a pass last" rewritten the same way.
  ECS FAQ added to sources.

### ecs-electrical-safety-unit.html (U4, existing page)
- Correction for consistency (point 3): "Books or notes: None are listed as allowed; Sparkwise treats it as closed book" → "The ECS
  guide lists none, and the ECS bans reference material in remote sittings; for a centre sitting, ask your provider. Sparkwise
  treats it as closed book, like the HS&E". No "taken once" wording anywhere.

### experienced-worker-assessment.html (B9)
- Checked against TESP are-you-eligible, Installation and Domestic eligibility, FAQs (Scotland/SECTT, Ecctis, documented or
  recorded technical discussion, registration only when evidence is possible, six and five performance units, underpinning
  qualifications, 18 months to gateway, 6 to 18 months typical, EW card 18 months, Gold card after AM2E, CPS sentence, live
  observation, October 2026 deadline myth, "not a short cut"), entry test page (10 years, 50 in 100 minutes, in person, quarterly
  windows, two resits same window, 12-month bar, 6 months to enrol), NAPIT (£140 + VAT, open book, 60% both sections), C&G 2346
  (£245, VAT may apply, 2346-04 MCQ, up to 2 resits within 12 months of first test), NET AM2E (£965 / £1,235, booked only after
  EWQ), NICEIC (free application, AM2E booked and paid separately).
- Correction: "2346-04 ...: a multiple-choice diagnostic test, up to two resits within 12 months. Its format is set out in City &
  Guilds' test guidance" → "multiple choice, with up to two resits within 12 months of the first test. City & Guilds' page gives
  no more of the format, so check it with your centre".

### pat-testing-course-2377.html (B8)
- Checked: handbook (18+, 35 GLH / 40 TQT, 701 and 702, Class I and Class II tasks, outcome split 4/6/3/8/8/18/3, 80%, CoP 5th
  edition, calculator, no entry requirements), C&G page ("2377-22/32 have now been replaced", £107), HSE PAT FAQ (law, competence,
  visual checks by staff, combined testing needs more, labels and records not legally required).
- Correction: Tradeskills4u row "£397.60 to £497 inc VAT by date; Code of Practice £66 extra" → "From £327 inc VAT on the page;
  £397.60 to £497 inc VAT on the dates listed" (the £66 Code of Practice price is not on the page; the page headline is £327).
- Reworded: "Candidates who post about the test mostly say" → "often say".
- Confirmed: Gen2 £250 (VAT not stated), Arena £324 / £450 inc VAT with exam fee, Able Skills £345 inc VAT.

### ev-charging-course-2921.html (B10)
- Checked: handbook v1.3 entry list, 5-year rule, 18+, registration one year, no RPL, 15/19 hours, content, 305 spec 2/8/12/4/4,
  approx. 75%, CoP 5th edition, BS 7671 2022 printing named, ECS CPD and card reverse; Ofqual 610/4640/1 (15/19), 603/3929/9
  (7/8), 610/3908/1 (10/12, from 01/08/2025); prices (Tradeskills4u £398.40 to £498 by date and eLearning £399, Arena £420, Learn
  Technique £450, NAPIT from £312, all inc VAT); the no-refund warning is on the Tradeskills4u page; C&G fee £90.
- Corrections: none.

### solar-pv-battery-course-2922-2923.html (B11)
- Checked: both handbooks (entry list, 12-month registration, no RPL, 301 e-volve externally set and marked, 302 externally set,
  internally marked, specs 2/9/16/3 and 2/10/15/3, approx. 75%, CoP 2nd and 3rd editions, BS 7671 2022 + A3 for 2922, "latest
  amendment" for 2923), C&G pages (CPD for qualified electricians, fees via account manager, 31/12/2027, A4 "in due course" on
  the 2922 page only), Ofqual 610/4841/0 and 610/4840/9, Tradeskills4u prices by date (4, 3 and 5 days, in centre), WVR £1,500.
- Corrections: none (this page already credits the A4 sentence to the 2922 page only).

### find-it-in-bs-7671.html (A3)
- Checked: 2382-26 60 items 120 minutes BS 7671 (permitted materials v3.1), allowed and not allowed marks, paper only, current
  edition, calculator, AM2 books.
- Corrections: none.

### free-mock-tests.html (A0)
- Correction: "None is a real exam question; no website or app can show you those." was false for the ECS HS&E (the ECS publishes
  every question) → "None is a real exam question. Most exam bodies do not publish their papers; the ECS is the exception, with
  every HS&E question in its free revision guide."

### W-U pages: 18th-edition-mock-test, pat-testing-exam-2377, ev-charging-exam-2921, ewa-entry-test, solar-pv-battery-exam-2922-2923
- Only a mini mock, a ghost button and a toc line were added; the new sentences make no exam claims beyond the existing pages.
  No changes.

### Checked on every page
- Independence: the `offer: open` chrome prints "Sparkwise is an independent study app ... not affiliated with or endorsed by ..."
  on every page (checked in the generated HTML); guide pages also have the byline.
- No app price, "pay once", "one-off", "lifetime", "no subscription", "subscription" or "per year" on any new page (the older
  `am2-knowledge-test.html` and `ecs-electrical-safety-unit.html` keep their pack wording, as the plan says). App claims match the
  live 1.2.2 (practice by topic, explanation and source, worked solutions, one free full mock per exam, results by topic,
  spaced review, A4 hub); checked the "By topic" mock result in the app at commit 3087973.
- No pass promises (pages say practice cannot promise a pass), no reviews or testimonials, no logos; rivals and centres named
  only as examples, not rated.
- No em or en dashes in any fragment; en-GB.

## Needs a decision (not changed: `tools/build.py` is off limits)

1. **Mini mock book-rule sentence** (`tools/build.py` line 792): for `openBook: false` it prints "Closed book: no notes, as in the
   real test." This is right for the ECS HS&E but claims more than the ECS says for the ESU (only remote sittings are covered).
   Suggested: when the exam is `ecs-esu`, print "No notes: the ECS bans reference material in remote sittings; for a centre
   sitting, ask your provider." Shows on `/ecs-electrical-safety-unit/` and `/ecs-hse-vs-electrical-safety-unit/`.
2. Same line for `openBook: true` prints "Have your copy of the book open, as you would in the exam." For the AM2 the centre
   supplies the books (suggest "Have BS 7671 and the On-Site Guide open: the centre supplies the books in the real test"); for the
   EWA entry test TESP says nothing about books and only NAPIT (EAL) says open book (suggest "NAPIT says the EAL entry test is open
   book; ask your provider"). Shows on `/am2-online-test/`, `/experienced-worker-assessment/`, `/ewa-entry-test/` and the guide.
3. `PACKS["am2"]["sources"]` should gain the NET AM2E v1 Full Candidate Checklist (October 2026), so the sources card of
   `/am2-knowledge-test/` matches its corrected AM2E v1 row (linked inline for now).
4. `am2-mock-exam.html` (left alone until about 10/12/2026 by plan) mentions only "the older AM2E" at 30 questions; it says
   nothing wrong, but when the routine edits it, add the AM2E v1 sentence from point 1.
5. `free-mock-tests.html` "Pick your exam" list still lacks the new practice pages (W-Z work).

## Educated guesses

- Where a centre page shows a price with no VAT wording, the page says "VAT not stated" rather than assuming VAT is extra.
- The ESU "four options each" and the HS&E "four answers" are from the ESU guide and the HS&E revision guide; both are in the
  sources cards now.
- The fee list dated February 2024 is still the one the ECS links today; pages say so and give the date.
- NCS and TESP agree on 3 and 5 years today; "over five years" (TESP Installation page) and "at least 5 years" (TESP FAQ) are
  treated as the same rule.

## Build and link check (private copy)

`rsync` of the repo to `.../scratchpad/site-factcheck/`, v13 export of app commit `3087973`, then
`SPARKWISE=<export> python3 tools/build.py sparkwise` → 77 pages, lint passed; `python3 tools/linkcheck.py sparkwise` → 81 HTML
files, 3,861 links, 0 broken internal, 0 orphan pages. Nothing committed, deployed or pushed.
