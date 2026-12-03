# FareBack London pages: where every figure comes from

Accuracy pass of 03/12/2026 (site agent) for the London guides under `/london-travel/`. Fact source:
`~/Code/fareback/docs/tfl-bus-refund-facts.md` at commit `3622738`, **Part A only** (Part B, bus and coach, is reference
only since the owner's decision of 03/12/2026: nothing from it is on the site). CONFIRMED rows for every rule, number,
deadline, body and URL; DERIVED rows only with the cautious wording the sheet asks for (noted below). Train company facts
on the "refund or Delay Repay" page come from `src/fareback/operators.json` (read on each company's own pages,
28/11/2026). Re-check this file whenever the fact sheet changes, and before `FAREBACK_LONDON_LIVE` is turned on.

## Left out on purpose

- Everything in Part B (buses outside London, coaches, Reg 181/2011, Bus Users UK, operator schemes). London buses and
  trams appear only as "no delay refund" (A1.7, A1.18). Example 5's escalation route for a London bus (B8.2, B8.6) is
  not used.
- Thames Clippers / Uber Boat (A1.19 UNCONFIRMED).
- How long TfL takes to pay after approval (open question). How TfL values a Travelcard or capped journey (A1.21):
  shown only as "up to one single fare", never a £ figure.
- Unused credit, Oyster season ticket refunds, card deposits, forgotten season tickets, weekly cap corrections
  (A3.9 to A3.13): CONFIRMED but not delay refunds; left for a later page if Search Console shows demand.
- TfL open data and API (A4.3, A4.4): not used by the site; no TfL data is shown, so no "Powered by TfL Open Data" line.
- The cable car got a section on the hub (`/london-travel/#cable-car`) and an example, not its own page (low search
  intent for a single fare).

## Brand rules followed (section 5)

No roundel, no Oyster logo or colours, no line colours, no "official" or "in partnership" (A5.1, A5.2). Service names
only to label services (A5.3). "TfL" is kept out of every page `<title>` (agent's guess in A5.3) and used in the body only
to say whose refund it is. Every London page carries the notice "not affiliated with or endorsed by Transport for London
(TfL), London TravelWatch, the Rail Ombudsman or any train company".

## Figures and their rows

| Figure on the pages | Row |
| --- | --- |
| Tube and DLR: 15 minutes or more, within TfL's control | A1.1, A1.20 |
| London Overground and Elizabeth line: 30 minutes or more | A1.2, A1.20 |
| "Exactly 15 / 30 minutes should count" (the conditions say "or more"; one claim page says "more than") | A1.20 (texts CONFIRMED; which governs is DERIVED: worded "should count") |
| Refund = single PAYG fare; paper ticket = cash value of the delayed journey | A1.3 |
| Paid as PAYG credit or bank transfer | A1.4 |
| Claim within 28 days | A1.5 |
| Wait 48 hours, some refunds automatic, no published rule; "check your account, then claim; don't count on it" | A1.6, A1.22 (worded as the sheet asks) |
| No refund for buses or trams | A1.7, A1.18 |
| Exclusions: strikes, security alerts, bad weather, engineering works, customer incidents (passenger falling ill), planned changes; suspended during strikes | A1.8 |
| Free travel excluded: Freedom Pass, 60+, Veterans, under-11s | A1.9 |
| Travelcard on Oyster: online only, phone if no internet, not by email | A1.10 |
| Contactless registered, "Journey and payment history" -> "Service delay refund"; Oyster "Service delay refunds" | A1.11 |
| Photocards: Oyster contact form or 0343 222 1234 option 1 | A1.12 |
| Paper ticket / National Rail smartcard: customerservices@tfl.gov.uk, postal address, details, ticket photos | A1.13 |
| Review up to 10 working days; appeal by phone 0343 222 1234, 08:00 to 20:00, 7 days | A1.14, A3.15 |
| Alternative route: TfL "may" refund the fare difference, case by case; not planned changes or strikes | A1.15 |
| Travelcard / season / capped: can claim, "up to one single fare" | A1.21 (amount DERIVED; worded "up to", as the sheet asks) |
| Cable car: stopped, within control, more than 15 minutes, single fare; ticket office or customer service; weather / high ships discretionary | A1.17 |
| Overground and Elizabeth line listed as train companies in NRCoT Appendix A | A2.1 |
| NRCoT 60 minutes or more, regardless of cause; claim to any train company used, which forwards it | A2.3 (worded "on a National Rail ticket, those conditions give…": the A2.1 note that it binds them is the sheet's reading) |
| Overground / Elizabeth line not Delay Repay companies; their scheme is TfL's | A2.2 (DERIVED "not DR", from the DfT list) |
| Mixed journeys: claim from the scheme covering the late part; not paid twice | A2.5 (DERIVED: introduced as "our reading, not a rule either body states") |
| London TravelWatch for most TfL services, excluding Overground and Elizabeth line, which go to the Rail Ombudsman | A2.6 |
| Maximum fare: not touching in/out, card clash, same station, maximum journey time | A3.1, A3.7 |
| Wait 48 hours (most automatic), claim within 8 weeks | A3.2 |
| Not touching in/out: one online refund per calendar month; phone within 6 weeks | A3.3 |
| Overcharge after touching in and out: amount overpaid, 48 hours to 8 weeks | A3.4 |
| Maximum journey time: two maximum fares; severe delay usually automatic, up to three times a month; else phone | A3.5 |
| Disruption, could not start/finish: automatic completion; online after 48 hours within 28 days | A3.6 |
| Hopper: unlimited bus/tram journeys within one hour, same card; a double charge as an overcharge | A3.8 (the overcharge route is DERIVED: worded "you can ask for it back as an overcharge") |
| Unregistered contactless: last 7 days | A3.14 |
| Oyster history 8 weeks, contactless up to 13 months | A4.1 |
| Signal failure "not on TfL's list of exclusions" (examples) | A1.8 + section 9 example 1 (DERIVED, worded as not being on the list, not as a promise) |
| Worked examples 1 to 4 and 6 to 10 | section 9, items 1-4, 6-10; item 5 (bus) reduced to "no refund" (A1.7) |

## Train company table on `/london-travel/refund-or-delay-repay/`

Generated by `fb_london_ops()` in `tools/build.py` from `operators.json`: the 12 companies with trains in London
(`FB_LONDON_OPS`), each company's scheme line (`fb_scheme`) and whether its `evidence` list names a TfL statement or
journey history for Oyster / contactless (c2c, Chiltern, Gatwick Express, Great Northern, GWR, Greater Anglia,
Southeastern, Southern, SWR, Thameslink, WMR/LNR yes; Heathrow Express "see its page").
