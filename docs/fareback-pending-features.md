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

## Waiting: AI rejection reader (Claim Coach C1), switched off

Built in the app but off (`coach: "off"`) until the owner's API key exists and the quality check passes
(`~/Code/fareback/docs/architecture/claim-coach.md` §7). **Do not mention it or AI anywhere on the site until the
coordinator says it is live.** On that day:

1. **Privacy policy** (`src/fareback/privacy.html`): add this section after "Data stored on our server", add Anthropic to
   the list of service providers, and move "Last updated" to that day.

```html
<h2 id="claim-coach">Rejection reader (optional)</h2>
<p>If a train company rejects or underpays your claim, you can ask FareBack to read its reply. This is optional and
happens only when you tap <strong>Send and check</strong>, each time.</p>
<ul>
<li><strong>What is sent:</strong> the text of the train company&#8217;s reply, after FareBack has replaced the personal
details it finds on your phone (your name, email address, phone number, address, booking and claim references,
smartcard and card numbers) with placeholders, plus the facts of the journey and the claim (stations, times, train
company, ticket type and price, claim dates and amounts) and the delay evidence. Before you send, FareBack shows you
exactly what will be sent, with the replaced details highlighted, and you can edit it.</li>
<li><strong>Pictures never leave your phone:</strong> if you use a screenshot or photo of the reply, the text is read on
your phone and only the text, with your details replaced, is sent.</li>
<li><strong>Who receives it:</strong> our server, which sends it to <strong>Anthropic</strong> (Anthropic, PBC), the
provider of the Claude AI model, acting as our processor, to name the reason given and draft a reply. Anthropic handles
it under its commercial API terms and standard data retention; it is not used to train its models.</li>
<li><strong>What we keep:</strong> nothing of the text. Our server does not store the train company&#8217;s reply, the
reply FareBack writes or the placeholder list; it keeps only counts (how many checks you used this month, to apply the
free limit) and anonymous totals by train company and reason. The result is kept on your phone with the claim.</li>
<li><strong>Your choice:</strong> you can always pick the reason yourself instead; that works entirely on your phone and
sends nothing.</li>
</ul>
```

   Check every clause against the app and server on that day (architecture §3.6 and §3.2, the consent screen wording)
   and against Anthropic's current commercial terms before publishing; drop any clause that is not true then.
2. Data safety (Play Console, coordinator): name the shared data type (messages / other user-generated content,
   processed ephemerally) to match.
3. Site copy (home, `/rejected-claim/`, its reason pages, `/faq/`, `/support/`): "Paste their reply or a screenshot:
   FareBack swaps out your personal details on your phone, checks their reason against the train data, says honestly
   if it looks right and drafts a reply. You edit and send it." Assessment free (3 a month), first written reply free,
   then Pro (architecture §1). Only with the coordinator's go-ahead.

## Log

- 01/12/2026: 1.2.0 lines prepared behind the gate; Play production polled read-only every 15 minutes.
- 02/12/2026 00:06 UTC: Play production shows 1.2.0 (versionCode 3638875, status completed; Play Developer API, read
  only). `FAREBACK_PLAY_VERSION` set to "1.2" and deployed the same night; privacy policy Last updated 02/12/2026.

## Other

Add rows here (feature, page, line to add) when the app agent builds something not yet on Play.
