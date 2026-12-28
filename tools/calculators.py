"""Sparkwise's calculators: maximum Zs on /max-zs/ and voltage drop on /cable-sizing-voltage-drop/ (27/12/2026), Ohm's law on
/ohms-law-calculator/ and calculation practice on /18th-edition-calculations/ (28/12/2026). No dependencies.

    python3 tools/calculators.py check     # the tables on /max-zs/ and the two pages of 28/12 against the formulas (the build runs it too)
    python3 tools/calculators.py practice [n]   # n (5000) random questions of each kind and every pair of the Ohm's law calculator, worked out
                                           # again from the words of the question; needs node; run it after a change to either script

The forms stand in the two pages in src/sparkwise/, the sums in tools/max-zs.js and tools/voltage-drop.js (TOOL_JS in tools/build.py). The
rounding of maximum Zs is the app's own (~/Code/sparkwise, app/lib/features/tools/logic/max_zs.dart): Zs = 230 x 0.95 / Ia to two decimals,
half up, and the figure for a cold reading is 0.8 x that ROUNDED Zs. Change it in the app first, then in limits(), max-zs.js and the table.
No value from a table of BS 7671 is in here: mV/A/m is typed by the visitor, from their own book, and fuses are left out."""
import json
import os
import re
import subprocess
import sys
from decimal import ROUND_HALF_UP, Decimal as D
from fractions import Fraction as F

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JS = {"max-zs/": "max-zs.js", "cable-sizing-voltage-drop/": "voltage-drop.js", "ohms-law-calculator/": "ohms-law.js", "18th-edition-calculations/": "calc-practice.js"}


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
    for page, name, answers in WORKED:   # the printed examples of the two pages of 28/12/2026
        src = open(os.path.join(ROOT, "src", "sparkwise", page), encoding="utf-8").read()
        row = re.search(rf'<tr data-kind="{name}">.*?</tr>', src, re.S)
        text = re.sub(r"<[^>]+>", "", row.group(0)).replace("&nbsp;", " ").replace("&Omega;", "\u03a9") if row else ""
        bad += [f"{page}, row {name}: the formula gives {a}, which is not there" for a in answers if f"= {a}" not in text]
    if bad:
        raise SystemExit("calculators: a table is not what the formula says:\n  " + "\n  ".join(bad))


def two(x, places=2):
    """Half up, from an exact number."""
    x = D(x.numerator) / D(x.denominator) if isinstance(x, F) else D(x)
    return x.quantize(D(1).scaleb(-places), ROUND_HALF_UP)


ROOT3 = D(3).sqrt()
WORKED = [
    ("ohms-law-calculator.html", "kettle", [f"{two(F(3000, 230))} A", f"{two(F(230 * 230, 3000))} \u03a9"]),
    ("ohms-law-calculator.html", "heater", [f"{two(F(2000, 230))} A", f"{two(F(230 * 230, 2000))} \u03a9"]),
    ("ohms-law-calculator.html", "shower", [f"{two(F(9500, 230))} A", f"{two(F(230 * 230, 9500))} \u03a9"]),
    ("18th-edition-calculations.html", "ohm", [f"{two(F(230, 46))} A"]),
    ("18th-edition-calculations.html", "ib1", [f"{two(F(9500, 230))} A"]),
    ("18th-edition-calculations.html", "ib3", [f"{two(D(20000) / (ROOT3 * 400))} A"]),
    ("18th-edition-calculations.html", "vd", [f"{two(F(76 * 30 * 20, 10000))} V"]),
    ("18th-edition-calculations.html", "zs", [f"{two(F(25 + 48, 100))} \u03a9"]),
    ("18th-edition-calculations.html", "max", [f"{limits(5, 32)[1]} \u03a9"]),
    ("18th-edition-calculations.html", "ring", [f"{two(F(42 + 70, 400))} \u03a9"]),
]


def again(kind, q):
    """The answer to a practice question, worked out from its words alone; also refuses numbers that no real circuit has."""
    n = [F(x) for x in re.findall(r"(?<![\w.])\d+(?:\.\d+)?", re.sub(r"_\d", "", q))]

    def ok(*tests):
        if not all(tests):
            raise SystemExit(f"calculators: not a realistic question: {q}")
    if kind == "ohm":
        if "What current" in q:
            return n[1] / n[0]
        if "in watts" in q:
            return n[0] * n[1]
        if "takes" in q and "resistance" in q:
            return n[1] / n[0]
        if "rated" in q:
            return n[1] ** 2 / n[0]
        ok(n[1] <= 32, n[0] * n[1] < 12)
        return n[0] * n[1] if "How many volts" in q else n[1] ** 2 * n[0]
    if kind == "ib1":
        ok(1 <= n[0] <= F(21, 2), n[1] == 230)
        return n[0] * 1000 / n[1]
    if kind == "ib3":
        ok(5 <= n[0] <= 30, n[1] == 400, F(4, 5) <= n[2] <= 1)
        return D(str(float(n[0]))) * 1000 / (ROOT3 * 400 * D(str(float(n[2]))))
    if kind == "vd":
        length, ib, mv = n[:3]
        v = length * ib * mv / 1000
        ok(6 <= length <= 80, 2 <= ib <= 60, v <= (F(24) if "three-phase" in q else F(69, 10) * F(6, 5) if "lighting" in q else F(23, 2) * F(6, 5)))
        return v
    if kind == "zs":
        ok(F(1, 10) <= n[0] <= F(4, 5), n[1] < 1)
        return n[0] + n[1]
    if kind == "max":
        rating, letter = re.search(r"a (\d+) A Type ([BCD])", q).groups()
        k = {"B": 5, "C": 10, "D": 20}[letter]
        if str(two(F(2185, 10) / (k * int(rating)))) != limits(k, int(rating))[1]:
            raise SystemExit("calculators: two roundings of a maximum Zs disagree")
        return F(2185, 10) / (k * int(rating))
    ok(n[0] <= n[1] <= F(17, 10) * n[0] + F(1, 100))
    return (n[0] + n[1]) / 4


def sums(js):
    code = open(os.path.join(ROOT, "tools", js), encoding="utf-8").read()
    return re.search(r"// sums: start.*?\n(.*?)// sums: end", code, re.S).group(1)


def node(code):
    r = subprocess.run(["node", "-"], input=code, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(r.stderr)
    return json.loads(r.stdout)


def practice(each):
    """Every kind of practice question and every pair of the Ohm's law calculator against sums of our own in whole numbers."""
    made = node(sums("calc-practice.js") + f"""
        var out = []; Object.keys(MAKE).forEach(function (k) {{ for (var i = 0; i < {each}; i++) {{ var q = MAKE[k](); out.push([k, q.q, q.unit, q.v, q.steps.map(function (s) {{ return s[1]; }}),
          near(q.v * 1.004, q.v), near(q.v + 0.0099, q.v), near(q.v * 1.0051 + 0.011, q.v), near(q.v * 0.9949 - 0.011, q.v), near(Number(two(q.v)), q.v), q.slips.filter(function (s) {{ return !(s[0] >= 0); }}).length]); }} }});
        console.log(JSON.stringify(out));""")
    bad, kinds = [], {}
    for kind, q, unit, v, steps, a, b, over, under, shown, slips in made:
        want = again(kind, q)
        text = " | ".join(steps).replace("\u00a0", " ")
        s = str(two(want))
        s = re.sub(r"\.?0+$", "", s) if unit == "W" else s
        kinds[kind] = kinds.get(kind, 0) + 1
        if abs(D(repr(v)) - D(str(two(want, 9)))) > D("0.00000001") or v <= 0 or slips or not re.search(rf"(?:= |so ){re.escape(s)} {unit}", text) or (a, b, over, under, shown) != (True, True, False, False, True):
            bad.append(f"{kind}: {q} -> {v}, {text}; again: {want}")
        if kind == "vd" and ("within" in text) != (want <= {"lighting": F(69, 10), "three": F(20)}.get("lighting" if "lighting" in q else "three" if "three-phase" in q else "", F(23, 2))):
            bad.append(f"wrong side of the limit: {q} {text}")
    pairs = node(sums("ohms-law.js") + f"""
        var out = []; Object.keys(SUMS).forEach(function (k) {{ for (var i = 0; i < {each}; i++) {{ var a = {{}}, n = [1, 1].map(function () {{ return Number((Math.pow(10, Math.random() * 6 - 2)).toFixed(2)) || 1; }});
          a[k[0]] = n[0]; a[k[1]] = n[1]; SUMS[k].forEach(function (s) {{ out.push([k, plain(n[0]), plain(n[1]), s[0], show(s[3](a))]); }}); }} }});
        console.log(JSON.stringify(out));""")
    for k, x, y, find, got in pairs:
        a = {k[0]: D(x), k[1]: D(y)}
        i = a.get("I") or (a["V"] / a["R"] if k == "VR" else a["P"] / a["V"] if k == "VP" else (a["P"] / a["R"]).sqrt())   # by way of the current
        r = a.get("R") or (a["V"] / i if "V" in a else a["P"] / i / i)
        want = {"V": i * r, "I": i, "R": r, "P": i * i * r}[find]
        if not D("0.000001") <= want <= 10**7:   # the page refuses these
            continue
        places = 2 if want >= D("0.1") else 2 - want.adjusted()
        if abs(D(got) - want) > D("0.5000001").scaleb(-places):
            bad.append(f"Ohm {k} {x} {y}: {find} = {got}, again {want}")
        kinds[k] = kinds.get(k, 0) + 1
    if bad:
        raise SystemExit(f"calculators: {len(bad)} wrong:\n  " + "\n  ".join(bad[:10]))
    print("calculators: 0 wrong:", ", ".join(f"{k} {n}" for k, n in kinds.items()))


def css():
    """The stylesheet of these pages, assets/calculators.css."""
    return """/* the calculators on the pages in JS, from tools/calculators.py */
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
.calc-out .btn{margin:2px 0 10px}
.calc-q{margin:0;font-size:1.125rem;font-weight:600;line-height:1.45}.calc-q:focus{outline:none}
.calc-btns{display:flex;flex-wrap:wrap;gap:10px}
.calc-score{max-width:560px;margin:12px 0;font-variant-numeric:tabular-nums}.calc-score ul{margin:4px 0 0;padding-left:22px}
.calc-note{max-width:560px;margin:8px 0 16px;color:var(--muted);font-size:.9375rem}
body:has(.calc form :is(input,select):focus) .sticky{display:none}
@media (forced-colors:active){.calc .pick label:has(input:checked){outline:2px solid Highlight}}
@media print{.calc form{display:none}}
"""


if __name__ == "__main__":
    if sys.argv[1:2] == ["practice"]:
        practice(int((sys.argv + ["5000"])[2]))
    else:
        check()
        print("calculators: the printed tables agree with the formulas")
