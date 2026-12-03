# FareBack flight pages: where every figure comes from

Accuracy pass of 03/12/2026 (site agent) for the flight guides on fareback.co.uk. Fact source:
`~/Code/fareback/docs/flight-rights-facts.md` at commit `308ba6b` (rows cited by number). Only CONFIRMED rows are used
for anything a reader sees; worked-example distances come from section 11 (the research agent's great-circle estimates,
shown on the pages as "about … km, our own estimate"). Anything without a row was taken off the page. Re-check this
file whenever the fact sheet changes, and before `FAREBACK_FLIGHTS_LIVE` is turned on.

## Update 03/12/2026 (later): licence classes from section 13

Fact sheet commit `68b4130` added section 13 (machine-friendly airline table, 56 rows, 16 CONFIRMED) and re-checked
section 10 (UK licences from the CAA licence holder and AOC lists; EU/other by the operating company's country). The 16
CONFIRMED rows are all brands already built: easyJet (UK Limited `UK`, Europe GmbH `EU`, Switzerland S.A. `EEA-CH`),
TUI Airways `UK`, Loganair `UK`, Wizz Air (UK `UK`, Hungary `EU`, Malta `EU`), Aer Lingus `EU`, TAP `EU`, Volotea `EU`,
Pegasus, Delta, Air Canada, WestJet and Singapore Airlines `other`. Each airline page now states the operating company's
licence class and what follows from it: `UK` → departing UK, into the UK, into the EU (1.1 to 1.3); `EU` → departing UK and
into the UK (1.1, 1.2); `other` → departing UK only, not into the UK (1.1, 1.4). `EEA-CH` (easyJet Switzerland): no
conclusion for flights into the UK, because 1.22's result is the agent's reading; 1.23 and 1.24 (Channel Islands, Isle of
Man, Gibraltar) likewise stay off the pages. No new airline pages: every other row is PARTIAL.

## Update 03/12/2026 (last): claim pages confirmed at 165b74f

Section 13 at `165b74f`: 28 of 56 rows CONFIRMED. New airline pages for every brand whose row is now fully CONFIRMED:
British Airways (rows 1 and 2: British Airways plc and BA Cityflyer, both `UK`; AviationADR for new cases since
01/12/2026, older CEDR cases stay there, 7.8, 10.E; "high demand" holding page on the form portal), Jet2 (#7, `UK`, PACT,
form on the page), Virgin Atlantic (#9, `UK`, AviationADR for any airport worldwide, 10.D), Ryanair (#17, Ryanair DAC
`EU`, form needs a myRyanair login), Vueling (#26, `EU`, compensation page is an AI chat assistant), Iberia (#27, `EU`),
Air France (#28, `EU`, log in or continue), KLM (#29, `EU`, log in or continue), Norwegian (#34, Norwegian Air Shuttle
AOC `EEA-CH`: no conclusion for flights into the UK, as for easyJet Switzerland, because 1.22's result is the agent's
reading), LOT (#44, `EU`), Air India (#55, `other`; its one-year window is airline policy, not the legal limit, 6.1).
Updated claim URLs: Aer Lingus (#22, flight disruption compensation form), Volotea (#40, claims page; the "no claim form"
note removed). Complaints body for each from the CAA list (7.7, 7.11).

Left out at 165b74f: sister companies that share a claim page but stay PARTIAL (BA Euroflyer: ADR not named; Ryanair UK,
Malta Air, Buzz, Lauda; Aer Lingus Regional / Emerald; Norwegian D8 and DH; Iberia Express); claim pages still blocked
(Lufthansa, SWISS, SAS, Eurowings, Transavia, Brussels Airlines, ITA); only a general form or rights page (Emirates,
Qatar Airways, Turkish Airlines, Etihad, United, American, Aegean); Aurigny, Skybus, Titan (PARTIAL).

## Left out on purpose (no CONFIRMED row on 03/12/2026)

- Airline pages for every directory row not marked CONFIRMED (British Airways, BA CityFlyer, BA Euroflyer, easyJet Europe
  as a separate page, Jet2, Virgin Atlantic, Ryanair, Vueling, Iberia, Air France, KLM, Lufthansa, SWISS, SAS, Norwegian,
  Eurowings, Transavia, Brussels Airlines, ITA, Aegean, LOT, Emirates, Qatar, Etihad, Turkish, American, United, Air India,
  Aurigny, Wizz Air UK / Malta). Their ADR body is still shown in the CAA list table on `/flights/claim-rejected/` (7.7 to 7.10).
- Licence country of every airline (section 10 header: UNCONFIRMED for every row). Airline pages state the departure rule
  (1.1) and the licence rule (1.2, 1.4) without naming the airline's licence.
- IATA/ICAO codes (UNCONFIRMED). Scottish simple procedure fees (7.21 UNCONFIRMED: the page says "not confirmed").
  Small claims track limit (7.17 note). Infants on lap tickets (1.16). EU261 reform and the UK Bill (open questions; rule 12.8).
- Channel Islands, Isle of Man, Gibraltar, Norwegian/Swiss carriers (1.22 to 1.24): the text is CONFIRMED but the
  result is the agent's reading; left for a later pass.
- Double claims under UK261 and EU261 (1.19 is an agent's guess): the page says no primary source was found.
- The £260 for exactly 4h00m (2.6 guess): pages say "3 to 4 hours" / "more than 4 hours", the CAA's words.

## Shared figures

| Figure on the pages | Row |
| --- | --- |
| Covered: departing UK any airline; into UK on UK/EU airline; into EU on UK airline; third-country airline into UK not covered | 1.1, 1.2, 1.3, 1.4, 1.6, 1.7 |
| "UK or EU airline" = operating licence from the CAA / an EU state, not the brand | 1.5 |
| One booking = one flight from the first airport (since 14/12/2023); London–Dubai–Bangkok example | 1.8 |
| Final destination = last flight's destination; distance first to last airport; connecting-airport lateness ignored | 1.9, 2.9 |
| Separate bookings: no care, compensation or onward transport for the missed connection; each flight keeps its rights | 1.10 |
| Confirmed booking and on-time check-in (not for cancellations); reward tickets in, free/non-public fares out | 1.11, 1.12 |
| Codeshare: operating airline owes it | 1.14 |
| 3 hours or more at final destination ("three hours or more") | 2.1 |
| Extraordinary circumstances defence, burden on the airline | 2.2, 5.2 |
| Arrival = when passengers may exit the aircraft; scheduled arrival = time on the booking | 2.3, 2.4 |
| £220 / £350 / £520 by 1,500 / 3,500 km; per passenger; not linked to ticket price | 2.5, 2.7 |
| Over 3,500 km: £260 for 3 to 4 hours, £520 for more than 4 hours | 2.6 |
| Great-circle distance to last destination | 2.8 |
| Airline "may" halve when rerouted within 2 / 3 / 4 hours | 2.10 |
| Money, vouchers only with signed agreement | 2.11 |
| Care from 2 / 3 / 4 hours at departure; meals, two calls/emails, hotel and transport; whatever the cause | 2.12, 2.13, 2.14 |
| Buy reasonable items, itemised receipts; no alcohol / luxury | 2.15, 8.3 |
| 5 hours: refund option, "don't choose it if you still want to travel" | 2.16 |
| Not automatic; claim from the airline, use its form | 7.1 |
| Some airlines refuse claims via Resolver / claims firms; claim in your own name | 7.2 |
| Escalate after final response or 8 weeks | 7.3 |
| No claims firm needed; ADR free; claims firms keep a significant share | 9.3 |

## Per page

| Page | Figures and their rows |
| --- | --- |
| `/flights/` | shared rows above; Gatwick–Lisbon about 1,543 km in the £350 band (11.14); technical faults and crew illness not extraordinary (5.3, 5.5); weather and ATC can be (5.10, 5.11); 6 years E&W / 5 Scotland (6.1, 6.2) |
| `/flights/cancelled-flight/` | definition (3.1); refund within 7 days or reroute (3.2); full return refund (3.9); other airline / transport, CAA view (3.10); 14 days, 14 to 7 days with 2 h / 4 h, under 7 days with 1 h / 2 h (3.3 to 3.5); defence (3.6); airline proves notice (3.7); £110 / £175 / £260 halving (3.8, 2.10); examples (11.8, 11.9, 11.10) |
| `/flights/denied-boarding/` | volunteers first (4.1); compensation immediately + Art. 8, 9 (4.2); reasonable grounds (4.3); £110 / £175 / £260 under 2 / 3 / 4 h (4.4); no extraordinary circumstances defence (4.5); Stansted–Dublin example (11.15) |
| `/flights/missed-connection/` | 1.8, 1.9, 1.10, 2.9; mixed carriers not settled (open question, stated as such); examples (11.11, 11.12) |
| `/flights/downgraded/` | 30% / 50% / 75%, within 7 days, upgrade at no charge, CAA "only the portion downgraded" (4.6) |
| `/flights/extraordinary-circumstances/` | definition (5.1); strict reading, burden (5.2); Huzar (5.3); van der Lans (5.4); Lipton 10/07/2024 and quote (5.5); retained / post-Brexit rulings (5.6); Pešková C-315/15 (5.7); Siewert C-394/14, Moens C-159/18 (5.8); Krüsemann 2018, Airhelp v SAS C-28/20 2021 (5.9); CAA list (5.10); ATC (5.11); TAP v LE C-74/19 2020, direct causal link, rerouting (5.12); reply wording (5.13); care regardless (2.14); ADR no new points (7.6) |
| `/flights/time-limit/` | E&W 6 years, Art. 3(9), Limitation Act s.9, Montreal limit does not apply (6.1); Scotland 5 years (6.2); NI 6 years with the CAA 2015 note (6.3); ADR 6/5 years and 12 months (6.4); PACT one year left (6.5); examples (11.16) |
| `/flights/evidence/` | Art. 2(n), 2(p) (2.3, 2.4); CAA list of what to send (8.1); other proof and free subject access request (8.2); receipts (8.3); "note the door-opening time" is a tip (8.4, agent's guess, worded as a tip); Flightradar24 free plan 7 days, personal use, gate/landing times only (8.5); PACT asks for (7.14) |
| `/flights/uk261-or-eu261/` | scope rows (1.1 to 1.6, 1.17, 1.19); EU261 €250 / €400 / €600, 3 hours, intra-EU over 1,500 km in the middle band (1.18); "no primary source on claiming under both" (1.19 guess not used) |
| `/flights/claim-letter/` | Articles cited: 2(n) (2.3), 3(1A) (1.8), 4(3) (4.2), 5(1)(c) (3.3 to 3.5), 5(3) (3.6), 5(4) (3.7), 6(3) (2.1), 6(4) (2.2), 6 and 9 care (2.13), 7 and 7(3) (2.5, 2.11), 10(2) (4.6); Huzar and Lipton citations (5.3, 5.5, 5.13); 8 weeks (7.3); own name, airline's form (7.1, 7.2); no new points at ADR (7.6) |
| `/flights/claim-rejected/` | order and 8 weeks (7.3); CAA list of ADR members (7.7, 7.8, 7.9, 7.10, 10.E); PACT for the rest (7.11); ADR free, about 3 months, binding if accepted (7.5); no investigation, no new points (7.6); 12 months, 6/5 years (6.4, 10.B); AviationADR 60 days, 30 days (10.C); CEDR 90 days, 6 weeks, 20 working days (10.F); Schlichtung free, two months first (10.H); PACT powers, no appeal, scope, contacts (7.12); PACT timing (7.13); PACT documents (7.14); one year left (6.5); NI Consumer Council (7.15); court advice (7.23); MCOL (7.17); E&W issue fees (7.18); hearing fees (7.19); interest 8% (7.20); Scotland £5,000 simple procedure, fees not confirmed (7.21); NI £5,000 and fees (7.22) |
| `/flights/examples/` | section 11 (11.1 to 11.16), each with its own rows as listed there |
| `/flights/airlines/` and the 12 airline pages | directory rows with status CONFIRMED: Aer Lingus (#17), Air Canada (#42; AviationADR for flights departing the UK, 10.D), Delta (#40), easyJet (#4; also Switzerland, 10.D), Loganair (#9), Pegasus (#38), Singapore Airlines (#45, rights page), TAP Air Portugal (#24), TUI Airways (#7), Volotea (#29, no claim form page), WestJet (#43), Wizz Air (#13; also Hungary and Germany, 10.D). ADR body per CAA list (7.7, 7.11); AviationADR "flight involves a UK airport" (10.D); AviationADR text (10.A to 10.C); PACT text (7.12, 6.5). Wizz Air page is built on the Wizz Air Hungary row; the CAA lists "Wizz Air" without the company, so the page is named for the brand. easyJet likewise ("easyJet" on the CAA list; row #4 is the UK company). |
| `/more-rights/` | no figures beyond the flights summary (2.5) |
| Home (`/#more-rights`) | £220 / £350 / £520 (2.5) |
