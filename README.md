# kodfu-apps-site

Websites for the Kodfu UK apps (owner decision 26/11/2026):

| App | Site |
| --- | --- |
| Sparkwise | https://sparkwiseapp.co.uk |
| Bluebell | https://bluebell.kodfu.com |
| HiVis | https://hivis.kodfu.com |
| Tickover | https://tickover.kodfu.com |
| Burnerwise | https://burnerwise.kodfu.com |
| FareBack | https://fareback.co.uk (www and fareback.kodfu.com 301 here since 29/11/2026) |

Each has `/` (about the app), `/privacy/`, `/terms/` and content pages (guides, free practice). FareBack is a full
rail passenger-rights site (one page per train company and per right, built from `src/fareback/operators.json`).
The same generated files are also served by GitHub Pages at
`https://gurkanbirer.github.io/kodfu-apps-site/<app>/` (temporary; canonical links point to the new hosts).

One page of the Sparkwise site, `/am2-practical/`, presents Sparkwise AM2, a separate 3D app of Granta Intella Ltd (22/12/2026;
`docs/deployment.md`, "Sparkwise AM2").

Edit `src/<app>/` and run `python3 tools/build.py`; never edit the generated `<app>/` folders by hand.
`python3 tools/linkcheck.py <app>` checks every internal link and anchor (`--live` also every sitemap URL on the host).
Hosting, DNS, certificates and how to deploy: `docs/deployment.md`.
Plain static HTML/CSS, en-GB, light/dark, no cookies. No scripts, analytics or trackers, with one exception: the Sparkwise site carries
its own counter for Kodfu's Vantage (owner decision 20/12/2026; `docs/deployment.md`, "Site tracking"), and since 26/12/2026 a tool page
may carry one small script of its own (`docs/seo-strategy.md`, "Hard rules").
Goal: Google Play installs and Pro purchases (owner decision 27/11/2026); for Sparkwise since 14/12/2026 also the
browser version and its web shop (two routes, browser button first; `docs/seo-strategy.md`). Every Play and browser link
names the page and the button; the scheme and where to read it: `docs/deployment.md`.
