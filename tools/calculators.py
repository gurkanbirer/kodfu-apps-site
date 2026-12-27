"""Sparkwise's two calculators (27/12/2026): maximum Zs on /max-zs/ and voltage drop on /cable-sizing-voltage-drop/. No dependencies.

    python3 tools/calculators.py check     # the table on /max-zs/ against the formula, rounded as the app rounds (the build runs it too)

The forms stand in the two pages in src/sparkwise/, the sums in tools/max-zs.js and tools/voltage-drop.js (TOOL_JS in tools/build.py). The
rounding of maximum Zs is the app's own (~/Code/sparkwise, app/lib/features/tools/logic/max_zs.dart): Zs = 230 x 0.95 / Ia to two decimals,
half up, and the figure for a cold reading is 0.8 x that ROUNDED Zs. Change it in the app first, then in limits(), max-zs.js and the table.
No value from a table of BS 7671 is in here: mV/A/m is typed by the visitor, from their own book, and fuses are left out."""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JS = {"max-zs/": "max-zs.js", "cable-sizing-voltage-drop/": "voltage-drop.js"}


def limits(k, rating):
    """(Ia, maximum Zs, the same at 80%) for Ia = k x In, as text; whole hundredths, so nothing is lost in binary."""
    ia = k * rating
    h = (2 * 230 * 95 + ia) // (2 * ia)
    return ia, f"{h / 100:.2f}", f"{(8 * h + 5) // 10 / 100:.2f}"


def check():
    src = open(os.path.join(ROOT, "src", "sparkwise", "max-zs.html"), encoding="utf-8").read()
    rows = re.findall(r"<tr><td>(\d+) A</td>((?:<td>[\d.]+(?: A|&nbsp;&Omega;)</td>){6})</tr>", src)
    bad = [] if len(rows) == 8 else [f"{len(rows)} rows found, not 8"]
    for rating, cells in rows:
        got = re.findall(r"<td>([\d.]+)", cells)
        want = [str(x) for k in (5, 10) for x in limits(k, int(rating))]
        if got != want:
            bad.append(f"{rating} A: the page has {got}, the formula gives {want}")
    if bad:
        raise SystemExit("calculators: the table on /max-zs/ is not what the calculator says:\n  " + "\n  ".join(bad))


def css():
    """The stylesheet of the two pages, assets/calculators.css."""
    return """/* the calculators on /max-zs/ and /cable-sizing-voltage-drop/, from tools/calculators.py */
.calc [hidden]{display:none}
.calc form{display:grid;gap:12px;max-width:560px;margin:8px 0 12px}
.calc-2{display:grid;grid-template-columns:1fr 1fr;gap:12px;align-items:end}
.calc label,.calc legend{font-weight:600;font-size:.9375rem;line-height:1.35}
.calc fieldset{border:0;margin:0;padding:0;min-width:0}
.calc legend{padding:0;margin:0 0 4px}
.calc input[type=text],.calc select{display:block;width:100%;min-height:48px;margin-top:4px;padding:8px 12px;border:1.5px solid var(--line);border-radius:12px;background:var(--card);color:var(--fg);font:inherit;font-size:1.0625rem;font-weight:400;font-variant-numeric:tabular-nums}
.calc input[aria-invalid]{border-color:var(--bad)}
.calc .pick label{display:flex;align-items:center;gap:8px;min-height:48px;padding:4px 12px;border:1.5px solid var(--line);border-radius:12px;background:var(--card);cursor:pointer}
.calc .pick label:has(input:checked){border-color:var(--accent);background:var(--chip)}
.calc .tick{display:flex;align-items:center;gap:10px;min-height:44px;font-weight:400;cursor:pointer}
.calc input:is([type=radio],[type=checkbox]){flex:none;width:20px;height:20px;margin:0;accent-color:var(--accent)}
.calc :is(input,select,button):focus-visible,.calc-out h3:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
.calc-msg{margin:0;padding:10px 14px;border-radius:12px;background:var(--warnbg);line-height:1.45}
.calc-out{max-width:560px;margin:16px 0;padding:14px 16px 6px;border:2px solid var(--accent);border-radius:16px;background:var(--card);scroll-margin-top:12px}
.calc-out h3{display:inline-block;margin:0 0 8px;padding:3px 12px;border-radius:99px;font-size:1rem;background:var(--chip)}
.calc-out h3:focus{outline:none}
.calc-out h3.ok{background:var(--okbg)}.calc-out h3.ask{background:var(--warnbg)}.calc-out h3.no{background:var(--badbg)}
.calc-big{margin:0 0 4px;line-height:1.2}.calc-big strong{font-size:2rem;font-variant-numeric:tabular-nums;margin-right:8px}
.calc-out p{margin:0 0 10px}
.calc-out ol{margin:0 0 10px;padding-left:22px;font-variant-numeric:tabular-nums}.calc-out li{margin:0 0 8px}.calc-out li b{display:block}
.calc-note{max-width:560px;margin:8px 0 16px;color:var(--muted);font-size:.9375rem}
body:has(.calc form :is(input,select):focus) .sticky{display:none}
@media (forced-colors:active){.calc .pick label:has(input:checked){outline:2px solid Highlight}}
@media print{.calc form{display:none}}
"""


if __name__ == "__main__":
    check()
    print("calculators: the 8 rows of the table on /max-zs/ agree with the formula")
