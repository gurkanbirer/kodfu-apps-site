#!/usr/bin/env python3
"""AM2 fault finding trainer on sparkwiseapp.co.uk (/am2-fault-finding/, 26/12/2026). No dependencies.

    python3 tools/am2_fault.py check          # proves every case: model against a published ring, each route step, other faults ruled out
    python3 tools/am2_fault.py sheet <dir>    # writes checker.md (all readings, no answers) and answers.md for a blind check

tools/build.py calls render() for <!--am2fault-->, table() for <!--am2fault:cables--> and css() for assets/am2-fault.css.

Every reading on the page is worked out here from one small circuit model, never typed: conductor lengths and sizes, resistance
per metre (R_PER_KM), insulation resistance per metre (INSULATION) and the one fault of the case. A new case is a new entry in
CASES; `check` stops on a route step whose reading is not what its text says, and on a route that leaves another answer of the page's
own lists open (other_faults(): one fault at a time, a spread of values, not every value; a blind check is still needed). The same
sets (proof()) let the page say when a right answer was named before the readings proved it.

The page works without a script: each kind of test is a fold with its readings in a table, the answer is a fold. tools/am2-fault.js makes
the game out of that same HTML, one step at a time (since 26/12/2026 in the evening, owner: the page was far too long).

The faults are our own. They are not NET's, and nothing here copies its paperwork or assessment material."""
import html
import itertools
import json
import os
import sys

PATH = "am2-fault-finding/"
E = html.escape

# Maximum d.c. resistance of a copper conductor at 20 degrees C, in ohm per km = milliohm per metre, by size in mm2. Read on 26/12/2026 in
# Prysmian's 6242Y datasheet (https://datasheet.prysmian.com/pdf/datasheet/en-GB/312416), which also gives the cpc size of each cable;
# the same figures: Bayka, "Conductor resistance" to EN 60228.
R_PER_KM = {"1": 18.1, "1.5": 12.1, "2.5": 7.41, "4": 4.61, "6": 3.08}
INSULATION = 100_000e6      # ohm metres between any two conductors of a sound cable (assumed: it only has to be far above the display)
OHM_MAX = 99.9              # our made-up tester: continuity range, ohm
IR_MAX = 999e6              # and its insulation range
OL = "OL"

TWIN25, TWIN15, TWIN6, SWA15 = ("2.5", "1.5"), ("1.5", "1"), ("6", "2.5"), ("1.5", "1.5")   # (live size, cpc size)
COND = {"L": "line", "N": "neutral", "E": "cpc", "S": "switched line"}
SHORT = {"L": "L", "N": "N", "E": "cpc", "S": "S/L"}


# ---------- the circuit model ----------

class Net:
    """Resistors between named points; 0 ohm joins two points. between() removes the other points one by one with the star-mesh
    rule, which only adds, multiplies and divides, so 0.01 ohm next to 1,000 megohm loses no accuracy."""

    def __init__(self):
        self.up, self.res = {}, []

    def top(self, a):
        while self.up.get(a, a) != a:
            a = self.up[a]
        return a

    def add(self, a, b, ohm):
        if ohm == 0:
            a, b = self.top(a), self.top(b)
            if a != b:
                self.up[a] = b
        else:
            self.res.append((a, b, ohm))

    def graph(self):
        g = {}
        for x, y, r in self.res:
            x, y = self.top(x), self.top(y)
            if x != y:
                for p, q in ((x, y), (y, x)):
                    g.setdefault(p, {})
                    g[p][q] = g[p].get(q, 0.0) + 1.0 / r
        return g

    @staticmethod
    def reduce(g, keep):
        """Takes every point out of g but those in keep."""
        while True:
            k = min((n for n in g if n not in keep), key=lambda n: len(g[n]), default=None)
            if k is None:
                return g
            star = g.pop(k)
            total = sum(star.values())
            for n in star:
                del g[n][k]
            for x, y in itertools.combinations(star, 2):
                c = star[x] * star[y] / total
                g[x][y] = g[x].get(y, 0.0) + c
                g[y][x] = g[y].get(x, 0.0) + c

    def between(self, *pairs):
        """The resistance between two points; for several pairs (a, b) a list."""
        ends = [(self.top(a), self.top(b)) for a, b in pairs]
        g, out = self.reduce(self.graph(), {x for e in ends for x in e}), []
        for a, b in ends:
            c = self.reduce({n: dict(e) for n, e in g.items()}, {a, b}).get(a, {}).get(b, 0.0) if a != b else 0.0
            out.append(0.0 if a == b else 1.0 / c if c else float("inf"))
        return out


def runs_of(c):
    """[(from, to, metres, conductors)] of a circuit, in order. Ring: leg 1 ... leg 2. Lights: the feed, then the switch drops."""
    pts, m = c["points"], c["metres"]
    if c["kind"] == "ring":
        chain = ["B1", *pts, "B2"]
    else:
        chain = ["B", *pts]
    runs = [(chain[i], chain[i + 1], m[i], "LNE") for i in range(len(chain) - 1)]
    if c["kind"] == "lights":
        runs += [(p, "W" + p, d, "LSE") for p, d in zip(pts, c["drops"])]
    return runs


def network(c, fault, join=(), split=None, on=()):
    """The circuit with its fault, set up for one test: `join` links at the board, `split` the point whose cables are out of the
    terminals, `on` the light switches that are closed. Points: ("end", place, run, conductor) and ("term", place, terminal)."""
    n = Net()
    f = fault or {"t": None}
    runs = runs_of(c)
    if f["t"] == "link":
        runs.append((f["between"][0], f["between"][1], f["metres"], f["c"]))
    for i, (a, b, metres, conds) in enumerate(runs):
        hit = f.get("run") == i
        for k in conds:
            ohm = R_PER_KM[c["size"][1 if k == "E" else 0]] * metres / 1000
            x, y, mid = ("end", a, i, k), ("end", b, i, k), ("mid", i, k)
            if hit and f["t"] == "open" and k in f["c"]:
                pass   # broken: no path along this conductor
            elif hit and f["t"] in ("short", "low") and k in f["c"]:
                n.add(x, mid, ohm * f["at"])
                n.add(mid, y, ohm * (1 - f["at"]))
            else:
                n.add(x, y, ohm)
            for place, end in ((a, x), (b, y)):
                if place in ("B", "B1", "B2") or place == split:
                    continue   # board ends are out of the terminals in every test; so are the cables of the split point
                t = k
                if f["t"] == "swap" and k in f["c"] and (f.get("point") == place or hit and f["side"] == place):
                    t = f["c"][1 - f["c"].index(k)]
                loose = f["ohm"] if hit and f["t"] == "high" and k in f["c"] and f["side"] == place else 0
                n.add(end, ("term", place, t), loose)
        for p, q in itertools.combinations(conds, 2):   # sound insulation, half of it at each end of the cable
            for place in (a, b):
                n.add(("end", place, i, p), ("end", place, i, q), 2 * INSULATION / metres)
        if hit and f["t"] in ("short", "low"):   # hit: along this cable
            if len(f["c"]) == 2:
                n.add(("mid", i, f["c"][0]), ("mid", i, f["c"][1]), f["ohm"])
            else:   # all three conductors leak to one wet spot
                for k, r in zip(f["c"], f["ohms"]):
                    n.add(("mid", i, k), ("wet", i), r)
    if f["t"] in ("short", "low") and "point" in f:   # between two terminals of one light
        n.add(*(("term", f["point"], k) for k in f["c"]), f["ohm"])
    for p in on:
        n.add(("term", "W" + p, "L"), ("term", "W" + p, "S"), 0)
    for a, b in join:
        n.add(a, b, 0)
    return n


def show_ohm(r):
    return OL if r > OHM_MAX else f"{r:.2f} Ω" if r < 10 else f"{r:.1f} Ω"


def show_ir(r):
    if r > IR_MAX:
        return ">999 MΩ"
    m = r / 1e6
    return f"{m:.0f} MΩ" if m >= 100 else f"{m:.1f} MΩ" if m >= 10 else f"{m:.2f} MΩ"


# ---------- names ----------

def place(c, p):
    """'S2' -> 'socket 2'."""
    if p in ("B", "B1", "B2"):
        return {"B": "board", "B1": "leg 1", "B2": "leg 2"}[p]
    if p.startswith("W"):
        return "switch " + p[2:]
    return c["names"][c["points"].index(p)] if c.get("names") else {"S": "socket ", "P": "post ", "L": "light "}[p[0]] + p[1:]


def cap(s):
    return s[0].upper() + s[1:]


def pair(x, y):
    return f"{SHORT[x]} to {SHORT[y]}"


# ---------- the tests ----------

def kinds(c):
    """The tests a case offers: [{id, name, note, inst, rows: [(row name, [(cell name, setup, probe, probe)])]}]."""
    pts, ring, runs = c["points"], c["kind"] == "ring", runs_of(c)
    last = len(pts)   # number of the ring's last run
    b1 = {k: ("end", "B1" if ring else "B", 0, k) for k in "LNE"}
    b2 = {k: ("end", "B2", last, k) for k in "LNE"} if ring else None
    term = lambda p, k: ("term", p, k)
    pairs = [("L", "N"), ("L", "E"), ("N", "E")]
    out = []
    if c["kind"] == "lights":
        out.append(dict(
            id="r12", name="R1 + R2: line and cpc linked at the board", inst="ohm",
            note="Low resistance ohmmeter, leads nulled. Line and cpc are out of the board and joined together. Lamps out. "
                 "At a light, the switch for that light is on and you measure from the switched line (S/L) to the cpc. At a switch, that switch is off and you measure from the line to the cpc.",
            rows=[(cap(place(c, p)), [(pair("S", "E"), dict(join=[(b1["L"], b1["E"])], on=[p]), term(p, "S"), term(p, "E"))]) for p in pts]
                 + [(cap(place(c, "W" + p)), [(pair("L", "E"), dict(join=[(b1["L"], b1["E"])]), term("W" + p, "L"), term("W" + p, "E"))]) for p in pts]))
        out.append(dict(
            id="r1n", name="R1 + Rn: line and neutral linked at the board", inst="ohm",
            note="Low resistance ohmmeter, leads nulled. Line and neutral are out of the board and joined together. Lamps out, the switch for that light on. "
                 "You measure from the switched line (S/L) to the neutral at the light.",
            rows=[(cap(place(c, p)), [(pair("S", "N"), dict(join=[(b1["L"], b1["N"])], on=[p]), term(p, "S"), term(p, "N"))]) for p in pts]))
        states = [("All switches off", [])] + [(f"Only {place(c, 'W' + p)} on", [p]) for p in pts] + [("All switches on", list(pts))]
        out.append(dict(
            id="ohm", name="Ohmmeter between conductors at the board", inst="ohm",
            note="Low resistance ohmmeter, leads nulled. Line, neutral and cpc are out of the board and kept apart, no links. Lamps out, all switches on. "
                 "A sound circuit has no path between them.",
            rows=[("At the board, all switches on", [(pair(x, y), dict(on=list(pts)), b1[x], b1[y]) for x, y in pairs])]))
        out.append(dict(
            id="ir", name="Insulation resistance at the board", inst="ir",
            note="Insulation tester at 500 V d.c. Line, neutral and cpc are out of the board and kept apart, no links. Lamps out, electronic items disconnected. "
                 "You choose which switches are on: an open switch keeps the switched line behind it out of the test.",
            rows=[(name, [(pair(x, y), dict(on=on), b1[x], b1[y]) for x, y in pairs]) for name, on in states]))
        return out
    legs = "Both legs of the ring are out of the board"
    if ring:
        out.append(dict(
            id="ends", name="End to end: each conductor of the ring", inst="ohm",
            note=f"Low resistance ohmmeter, leads nulled. {legs} and kept apart. {c['empty']}. You measure from leg 1 to leg 2 of the same conductor.",
            rows=[("Leg 1 to leg 2", [(f"{SHORT[k]} to {SHORT[k]}", {}, b1[k], b2[k]) for k in "LNE"])]))
    cross = lambda k: [(b1["L"], b2[k]), (b2["L"], b1[k])] if ring else [(b1["L"], b1[k])]
    linked = lambda k: (f"At the board the line of leg 1 is joined to the {COND[k]} of leg 2, and the line of leg 2 to the {COND[k]} of leg 1."
                        if ring else f"Line and {COND[k]} are out of the board and joined together.")
    how = "cross-linked" if ring else "linked"
    side = f" {c['side']}" if c.get("side") else ""
    out.append(dict(
        id="r12", name=f"R1 + R2: line and cpc {how} at the board", inst="ohm",
        note=f"Low resistance ohmmeter, leads nulled. {linked('E')} {c['empty']}. You measure at the terminals of each point.{side}",
        rows=[(cap(place(c, p)), [(pair("L", "E"), dict(join=cross("E")), term(p, "L"), term(p, "E")),
                                 (pair("N", "E"), dict(join=cross("E")), term(p, "N"), term(p, "E"))]) for p in pts]))
    out.append(dict(
        id="r1n", name=f"R1 + Rn: line and neutral {how} at the board", inst="ohm",
        note=f"Low resistance ohmmeter, leads nulled. {linked('N')} {c['empty']}. You measure at the terminals of each point.{side}",
        rows=[(cap(place(c, p)), [(pair("L", "N"), dict(join=cross("N")), term(p, "L"), term(p, "N"))]) for p in pts]))
    out.append(dict(
        id="lead", name=f"Long lead: from {'leg 1' if ring else 'the board'} to a point, one conductor", inst="ohm",
        note=f"Low resistance ohmmeter with a long lead, its resistance nulled. {legs + ' and kept apart' if ring else 'The circuit is out of the board'}, no links. {c['empty']}. "
             f"One probe stays on {'leg 1' if ring else 'the board end'}, the other goes to the same conductor at the point.{side}",
        rows=[(cap(place(c, p)), [(SHORT[k] + " only", {}, b1[k], term(p, k)) for k in "LNE"]) for p in pts]))
    whole = [(b1[k], b2[k]) for k in "LNE"] if ring else []
    apart = (f"{legs}, the two ends of each conductor held together; line, neutral and cpc kept apart, no links." if ring
             else "Line, neutral and cpc are out of the board and kept apart, no links.")
    out.append(dict(
        id="ohm", name="Ohmmeter between conductors at the board", inst="ohm",
        note=f"Low resistance ohmmeter, leads nulled. {apart} {c['empty']}. A sound circuit has no path between them.",
        rows=[("At the board", [(pair(x, y), dict(join=whole), b1[x], b1[y]) for x, y in pairs])]))
    out.append(dict(
        id="ir", name="Insulation resistance of the whole circuit", inst="ir",
        note=f"Insulation tester at 500 V d.c., at the board. {apart} {c['empty']}, electronic items disconnected.",
        rows=[("At the board", [(pair(x, y), dict(join=whole), b1[x], b1[y]) for x, y in pairs])]))
    back, away = ("towards leg 1", "towards leg 2") if ring else ("towards the board", "away from the board")
    rows = []
    for i, p in enumerate(pts):
        for word, run in ((back, i), (away, i + 1)):
            if run < len(runs):
                rows.append((f"{cap(place(c, p))}, {word}", [(pair(x, y), dict(split=p), ("end", p, run, x), ("end", p, run, y)) for x, y in pairs]))
    if not ring:
        rows.pop()   # at the last point everything is towards the board: the same as testing the whole circuit
    out.append(dict(
        id="split", name=f"Insulation resistance with the {'ring' if ring else 'circuit'} split at a point", inst="ir",
        note=f"Insulation tester at 500 V d.c. {legs + ' and kept apart' if ring else 'The circuit is out of the board, its conductors apart'}, no links. {c['empty']}, electronic items disconnected. "
             "The cables at one point are taken out of its terminals and kept apart, so the circuit is in two parts. Choose where to split and which way to look.",
        rows=rows))
    return out


def readings(c, fault, ts):
    """What the display shows for the tests ts, in their order. Tests with the same set-up share one network."""
    groups, out = {}, {}
    for i, t in enumerate(ts):
        groups.setdefault(repr(sorted(t["setup"].items())), []).append(i)
    for idx in groups.values():
        got = network(c, fault, **ts[idx[0]]["setup"]).between(*((ts[i]["a"], ts[i]["b"]) for i in idx))
        out.update((i, (show_ohm if ts[i]["k"]["inst"] == "ohm" else show_ir)(r)) for i, r in zip(idx, got))
    return [out[i] for i in range(len(ts))]


def tests(c):
    """Every possible test of a case in page order: dict(kind, row, cell, reading, healthy)."""
    if "_tests" not in c:
        ts = [dict(kind=k["id"], row=row, cell=cell, k=k, setup=s, a=a, b=b) for k in kinds(c) for row, cells in k["rows"] for cell, s, a, b in cells]
        for t, r, h in zip(ts, readings(c, c["fault"], ts), readings(c, None, ts)):
            t.update(reading=r, healthy=h)
        c["_tests"] = ts
    return c["_tests"]


def find_test(c, kind, row, cell):
    hit = [t for t in tests(c) if t["kind"] == kind and t["row"] == row and t["cell"] == cell]
    if len(hit) != 1:
        raise SystemExit(f"am2_fault: case {c['n']}: no test {kind} / {row} / {cell}")
    return hit[0]


# ---------- the answer lists ----------

TYPES = [("open", "Open circuit", "a conductor is broken or out of its terminal"),
         ("short", "Short circuit", "two conductors that should be apart are touching"),
         ("low", "Low insulation resistance", "a leak between conductors, not a dead short"),
         ("high", "High resistance joint", "loose or burnt, but still connected"),
         ("swap", "Reversed conductors", "two conductors changed over at one point"),
         ("link", "Interconnection", "an extra cable across the circuit")]


def cond_options(c):
    o = ["L", "N", "E", "LN", "LE", "NE", "LNE"]
    if c["kind"] == "lights":
        o = ["L", "S", "N", "E", "LN", "LE", "NE", "SN", "SE", "LNE"]
    return o


def cond_name(k):
    if k == "LNE":
        return "Line, neutral and cpc"
    return cap(" and ".join(COND[x] for x in k))


def where_options(c):
    """[(key, label)]: every cable, every point, and on a ring every pair of sockets that are not neighbours."""
    runs = runs_of(c)
    o = [(("run", i), f"{cap(place(c, a))} to {place(c, b)}") for i, (a, b, _, _) in enumerate(runs)]
    o += [(("point", p), f"At {place(c, p)}") for p in c["points"]]
    if c["kind"] == "ring":
        p = c["points"]
        o += [(("link", (p[i], p[j])), f"Across the ring, {place(c, p[i])} to {place(c, p[j])}") for i in range(len(p)) for j in range(i + 2, len(p))]
    return o


def answer(c, f=None):
    """(type, conductors, place): the keys of the three right answers, of the case's own fault or of another one."""
    f = f or c["fault"]
    if f["t"] == "link":
        i, j = (c["points"].index(p) for p in f["between"])
        return f["t"], f["c"], ("run", j) if j == i + 1 else ("link", f["between"])   # beside each other: the length between them
    return f["t"], f["c"], ("point", f["point"]) if "point" in f else ("run", f["run"])


def answer_words(c, key):
    if key is None:
        return "a circuit with no fault at all"
    low = lambda x: x[0].lower() + x[1:]
    kind, cond, where = key
    return ", ".join((low(next(a for k, a, _ in TYPES if k == kind)), low(cond_name(cond)), low(next(x for k, x in where_options(c) if k == where))))


# ---------- the cases ----------
# `route`: (test, row, cell, what the reading must be, why). ok = as in a sound circuit; ol = no continuity; high / less = above or below the sound
# circuit; zero = 0.00 MΩ; leak = under 1 MΩ but not zero; clear = >999 MΩ; step = above the reading before it by what the cable between
# them adds, though both are too low; path = a reading where a sound circuit has none. {r} is the reading, {h} the same test on the sound circuit.
# `told`: what the complaint proves by itself, as facts fits_told() can work out for any fault. Only what the words really say.

SOCK = "Nothing plugged in"
CASES = [
    dict(name="Garage sockets", circuit="Socket radial", level="Start here", kind="radial", points=["S1", "S2", "S3", "S4"], metres=[9, 5, 6, 7], size=TWIN25, empty=SOCK,
         symptom="two dead sockets",
         complaint="Sockets 3 and 4 in the garage are dead. Sockets 1 and 2 work. Nothing has tripped.",
         told=dict(works=("S1", "S2"), dead=("S3", "S4")),
         fault=dict(t="open", c="L", run=2),
         route=[("lead", "Socket 3", "L only", "ol", "Sockets 1 and 2 work, so line and neutral reach socket 2. Go straight to the first dead socket. The line does not get here."),
                ("lead", "Socket 3", "N only", "ok", "Right for 20 m. The neutral is good, so this is not a cut cable."),
                ("lead", "Socket 3", "cpc only", "ok", "The cpc is good too. Only the line is broken, between socket 2 and socket 3.")],
         fix="Remake or replace the line conductor between sockets 2 and 3. Then repeat R1 + R2 with polarity at sockets 3 and 4 and the insulation resistance test before the circuit goes back on."),
    dict(name="Ground floor lights", circuit="Lighting, looped at the lights", level="Start here", kind="lights", points=["L1", "L2", "L3"], metres=[8, 6, 7], drops=[5, 4, 6], size=TWIN15, empty="Lamps out",
         symptom="one light out",
         complaint="Light 3 does not come on. Lights 1 and 2 are fine. The lamp and the switch for light 3 are both new and both good.",
         told=dict(works=("L1", "L2"), dead=("L3",)),
         fault=dict(t="open", c="S", run=5),
         route=[("r12", "Switch 3", "L to cpc", "ok", "{r} is what sound cable of this length gives. So the line and the cpc are good all the way to switch 3, and good at light 3 too, because the cable to the switch starts there."),
                ("r12", "Light 3", "S/L to cpc", "ol", "Same cpc, same line, switch on, and now nothing. The only thing added since the last test is the conductor that comes back from the switch to the light: the switched line.")],
         fix="Remake or replace the switched line between switch 3 and light 3. Then repeat R1 + R2 at light 3 with the switch on, check that the switch is in the line, repeat the insulation resistance test and check that the light works."),
    dict(name="Workshop sockets", circuit="Socket radial", level="Next step", kind="radial", points=["S1", "S2", "S3", "S4"], metres=[7, 6, 8, 9], size=TWIN25, empty=SOCK,
         symptom="trips at once",
         complaint="The circuit-breaker trips the moment it is switched on, with every socket empty. It is an ordinary circuit-breaker: there is no RCD on this circuit.",
         told=dict(breaker="trips"),
         fault=dict(t="short", c="LN", run=3, ohm=0, at=0.4),
         route=[("ohm", "At the board", "L to N", "path", "A circuit-breaker that trips at once with nothing plugged in is carrying a very large current, so look for conductors that touch. A sound circuit has no path here. The ohmmeter reads {r}: line and neutral touch."),
                ("ohm", "At the board", "L to cpc", "ol", "Always check the next pair as well. The cpc is not part of it, so this is line to neutral only."),
                ("split", "Socket 2, away from the board", "L to N", "zero", "Split near the middle. The fault is still there when you look away from the board, so the board to socket 2 is out of it. Half the circuit gone in one test."),
                ("split", "Socket 3, away from the board", "L to N", "zero", "Halve what is left. Beyond socket 3 there is only one cable, and the short is still there.")],
         extra=("ohm", "At the board", "L to N", "Quicker still, if you like sums: the first reading, {r}, already says where. The current goes out on one 2.5 mm² conductor and back on the other, 2 x 7.41 = 14.82 mΩ for each metre, so the short is about {m} m from the board. Socket 3 is at 21 m and socket 4 at 30 m."),
         fix="Replace the damaged length between sockets 3 and 4, or cut the damage out and joint it properly. Then repeat R1 + R2 and the insulation resistance test between all conductors before the circuit goes back on."),
    dict(name="Kitchen ring", circuit="Ring final circuit", level="Next step", kind="ring", points=["S1", "S2", "S3", "S4"], metres=[8, 5, 6, 7, 10], size=TWIN25, empty=SOCK,
         symptom="is it still a ring?",
         complaint="No complaint: every socket works. New units are going in and you have been asked whether the ring is still sound.",
         told=dict(works=("S1", "S2", "S3", "S4")),
         fault=dict(t="open", c="N", run=2),
         route=[("ends", "Leg 1 to leg 2", "L to L", "ok", "With no symptom to follow, start with the test that looks at a whole conductor at once. 36 m of 2.5 mm² copper is 0.27 Ω, so the line is one unbroken loop."),
                ("ends", "Leg 1 to leg 2", "N to N", "ol", "The neutral is not. Every socket still works because each one is fed from one side or the other, which is why nobody noticed."),
                ("ends", "Leg 1 to leg 2", "cpc to cpc", "ok", "The cpc is one loop as well, so only the neutral is broken."),
                ("lead", "Socket 2", "N only", "ok", "Now walk along the neutral from leg 1. Start near the middle: 13 m of neutral is good."),
                ("lead", "Socket 3", "N only", "ol", "Gone one socket later. The break is between these two.")],
         fix="Remake or replace the neutral between sockets 2 and 3. Then repeat the whole ring test (end to end, then both cross-linked tests at every socket) and the insulation resistance test."),
    dict(name="Office sockets", circuit="Socket radial", level="Next step", kind="radial", points=["S1", "S2", "S3", "S4", "S5"], metres=[11, 4, 5, 6, 5], size=TWIN25, empty=SOCK,
         symptom="a tingle from a lamp",
         complaint="Every socket works. A metal desk lamp plugged in at the far end of the room gives a faint tingle when you touch it.",
         told=dict(works=("S1", "S2", "S3", "S4", "S5")),
         fault=dict(t="open", c="E", run=3),
         route=[("r12", "Socket 5", "L to cpc", "ol", "Start at the far end: one good reading there would clear the line and the cpc of the whole circuit. There is no continuity, so the line or the cpc is broken somewhere."),
                ("r1n", "Socket 5", "L to N", "ok", "{r} is right for 31 m out and back. The line is good, so suspect the cpc. The sockets work without it, and that is what makes this fault dangerous."),
                ("lead", "Socket 3", "cpc only", "ok", "Halve it, and measure the cpc on its own. The cpc is good as far as socket 3."),
                ("lead", "Socket 4", "cpc only", "ol", "And gone at socket 4. This is the cpc itself, so it is a break and not two conductors changed over.")],
         fix="Remake or replace the cpc between sockets 3 and 4. Until then the circuit stays off: sockets 4 and 5 have no earth. Then repeat R1 + R2 at every socket and the insulation resistance test."),
    dict(name="Ground floor ring", circuit="Ring final circuit", level="Next step", kind="ring", points=["S1", "S2", "S3", "S4"], metres=[9, 6, 8, 7, 11], size=TWIN25, empty=SOCK,
         symptom="trips the RCD",
         complaint="The ring on the ground floor trips the 30 mA RCD as soon as it is switched on, with nothing plugged in. The circuit-breaker stays on.",
         told={},
         fault=dict(t="low", c="LE", run=3, ohm=5500, at=0.35),
         route=[("ir", "At the board", "L to cpc", "leak", "An RCD that trips on an empty circuit points to a path from a live conductor to earth. Line to cpc reads {r}, where sound cable is off the top of the display."),
                ("ir", "At the board", "L to N", "clear", "The neutral is not part of it: this is line to cpc only."),
                ("ohm", "At the board", "L to cpc", "ol", "The test that names the fault. Two conductors touching would give the ohmmeter a low reading. It finds nothing, so this is a leak of some thousands of ohms: enough to trip an RCD, far too little current for the circuit-breaker. (0.01 MΩ on the display is anything from 5,000 to 15,000 Ω. This one takes about 42 mA at 230 V.)"),
                ("split", "Socket 3, towards leg 2", "L to cpc", "leak", "Open the ring near the middle. The leak is on the leg 2 side, so three of the five cables are clear."),
                ("split", "Socket 4, towards leg 1", "L to cpc", "leak", "Look back from socket 4 and the leak is there too. Only the cable between sockets 3 and 4 is in both of the last two readings.")],
         fix="Find the damage between sockets 3 and 4 and replace that length. Then repeat the insulation resistance test, the ring test, and the RCD test once the circuit is live again."),
    dict(name="First floor lights", circuit="Lighting, looped at the lights", level="Next step", kind="lights", points=["L1", "L2", "L3"], metres=[10, 5, 6], drops=[4, 5, 3], size=TWIN15, empty="Lamps out",
         symptom="trips some evenings",
         complaint="The circuit-breaker for the lights trips some evenings, always when somebody switches a light on. Nobody can remember which of the three switches it was. There is no RCD on this circuit.",
         told=dict(breaker="trips with a switch"),
         fault=dict(t="short", c="SE", run=4, ohm=0, at=0.7),
         route=[("ir", "Only switch 1 on", "L to cpc", "clear", "The circuit holds until a switch is pressed, so test with one switch on at a time. This one clears switch 1 and its light, and the whole permanent line with them: it is on test in every position."),
                ("ir", "Only switch 2 on", "L to cpc", "zero", "Closing switch 2 added one conductor to the test, the switched line from switch 2 to light 2, and the reading fell to {r}. With the switch open you would never have seen it."),
                ("r12", "Light 2", "S/L to cpc", "less", "{r}, where sound cable gives {h}. The switched line and the cpc touch 3 to 4 m from light 2, in the cable to switch 2. If the two had only been changed over at the switch, you would read OL here.")],
         fix="Replace the damaged cable between light 2 and switch 2, or free the trapped conductor and make it good. Then repeat the insulation resistance test with every switch on, R1 + R2 at light 2, and check that the light works."),
    dict(name="Cooker circuit", circuit="Radial with a joint box", level="Next step", kind="radial", points=["J", "C", "O"], names=["joint box", "cooker switch", "cooker outlet"], metres=[9, 8, 3], size=TWIN6, empty="Cooker disconnected, cooker switch on",
         side="At the cooker switch you measure at the supply side terminals.",
         symptom="slow hob, hot smell",
         complaint="The hob is slow to heat, and there is a hot smell behind the units when two rings are on. Nothing trips.",
         told=dict(works=("O",), breaker="holds"),
         fault=dict(t="high", c="L", run=1, side="J", ohm=0.9),
         route=[("r12", "Cooker outlet", "L to cpc", "high", "Slow and hot, and nothing trips: something is still connected, but badly. 20 m of this cable should read {h}. There is about 0.9 Ω too much."),
                ("r1n", "Cooker outlet", "L to N", "high", "{r} against {h}: the same 0.9 Ω too much with a different way back. The line is in both tests, so suspect the line and measure it on its own."),
                ("lead", "Joint box", "L only", "ok", "Right for 9 m of 6 mm² copper. The line is good up to the joint box."),
                ("lead", "Cooker switch", "L only", "high", "{r}, where 17 m of line should read {h}. The whole 0.9 Ω is here, on the line alone, so it is in the length from the joint box to the cooker switch, terminals included. At 20 A a joint like that gives off 20 x 20 x 0.9 = 360 W.")],
         fix="Cut back and remake the line connection between the joint box and the cooker switch, and replace any burnt terminal or cable. Then repeat R1 + R2 at the outlet and compare it with the cable length, repeat the insulation resistance test and check the circuit under load."),
    dict(name="Utility room sockets", circuit="Socket radial", level="Next step", kind="radial", points=["S1", "S2", "S3", "S4"], metres=[10, 6, 5, 8], size=TWIN25, empty=SOCK,
         symptom="trips only under load",
         complaint="The RCD holds while nothing is running. Start the kettle or the washing machine on this circuit and it trips. The circuit-breaker never trips.",
         told=dict(breaker="holds", rcd="trips under load"),
         fault=dict(t="short", c="NE", run=1, ohm=0, at=0.5),
         route=[("ohm", "At the board", "N to cpc", "path", "It needs a load running before it trips, so suspect the neutral. If neutral touches the cpc, part of the load's current goes home through the earth and the RCD sees the difference. A sound circuit has no path here. The ohmmeter reads {r}: neutral and cpc touch."),
                ("ir", "At the board", "L to cpc", "clear", "The line is not involved, which is why nothing happens until something is running."),
                ("split", "Socket 2, towards the board", "N to cpc", "zero", "Split in the middle and look back. The fault is on the board side of socket 2, so two cables are left."),
                ("split", "Socket 1, away from the board", "N to cpc", "zero", "Look the other way from socket 1 and it is there too. Only the cable between sockets 1 and 2 is in both of the last two readings.")],
         extra=("ohm", "At the board", "N to cpc", "Quicker still, if you like sums: the first reading, {r}, already says where. Each metre is 7.41 mΩ of neutral plus 12.1 mΩ of cpc, 19.51 mΩ in all, so the fault is about {m} m from the board. Socket 1 is at 10 m and socket 2 at 16 m."),
         fix="Free the trapped neutral, or replace the damaged length, between sockets 1 and 2. Then repeat the insulation resistance test between all conductors and R1 + R2, and test the RCD once the circuit is live again."),
    dict(name="Lounge ring", circuit="Ring final circuit", level="Next step", kind="ring", points=["S1", "S2", "S3", "S4"], metres=[7, 8, 6, 9, 8], size=TWIN25, empty=SOCK,
         symptom="a lamp that stays live",
         complaint="Every socket works. An electrician found that a plugged-in lamp still had a live lampholder with the lamp's own switch off, but did not note which socket on the ring it was plugged into.",
         told=dict(works=("S1", "S2", "S3", "S4")),
         fault=dict(t="swap", c="LN", point="S3"),
         route=[("r12", "Socket 1", "L to cpc", "ok", "The lamp's switch was not in the line any more, so line and neutral are the wrong way round at one socket. This test checks polarity at each one. Socket 1 is right."),
                ("r12", "Socket 2", "L to cpc", "ok", "Socket 2 is right too."),
                ("r12", "Socket 3", "L to cpc", "ol", "Here the line terminal is not connected to the line."),
                ("r12", "Socket 3", "N to cpc", "ok_l", "And here is the line, on the neutral terminal, with the reading a sound socket gives from line to cpc. That proves a change-over and not a break.")],
         extra=("r1n", "Socket 3", "L to N", "A trap: the cross-linked line and neutral test reads {r} at socket 3, the same as on a sound ring. Swap the two conductors and it still measures the same pair, so that test alone cannot show reversed polarity."),
         fix="Put the conductors in the right terminals at socket 3. Then repeat the cross-linked line and cpc test at socket 3, and check polarity again once the circuit is live."),
    dict(name="Garden lights", circuit="Outdoor radial, three-core cable", level="Hard", kind="radial", points=["P1", "P2", "P3", "P4"], metres=[12, 7, 8, 6], size=SWA15, empty="Lamps out",
         symptom="trips after rain",
         complaint="The 30 mA RCD trips on some mornings after rain. By lunchtime it usually holds again. Today is dry and it is holding.",
         told={},
         fault=dict(t="low", c="LNE", run=2, ohms=(40000, 60000, 20000), at=0.8),
         route=[("ir", "At the board", "L to cpc", "leak", "Rain means damp, and damp means insulation. {r} is far below sound cable, even on a dry day. At 230 V it lets less than 4 mA through, so the RCD holds today. Wetter, it will be lower."),
                ("ir", "At the board", "N to cpc", "leak", "Test the other pairs before you move. The neutral leaks as well."),
                ("ir", "At the board", "L to N", "leak", "All three pairs are low. A nail or a screw usually joins two conductors. Water in a joint can reach all three."),
                ("split", "Post 2, away from the board", "L to cpc", "leak", "Split in the middle. The leak is beyond post 2."),
                ("split", "Post 3, towards the board", "L to cpc", "leak", "Look back from post 3 and it is there too. Only the cable between posts 2 and 3 is in both of the last two readings, so the wet place is there, terminations included.")],
         fix="Find the damaged or badly sealed place between posts 2 and 3, then replace that length, or remake the termination and seal it properly. Then repeat the insulation resistance test on all three pairs and R1 + R2, and test the RCD once the circuit is live again."),
    dict(name="First floor ring", circuit="Ring final circuit", level="Hard", kind="ring", points=["S1", "S2", "S3", "S4"], metres=[12, 9, 11, 10, 14], size=TWIN25, empty=SOCK,
         symptom="a line in an old report",
         complaint="No complaint: every socket works. The last report has one remark: readings with line and neutral cross-linked are not the same from socket to socket. Bring a calculator.",
         told=dict(works=("S1", "S2", "S3", "S4")),
         fault=dict(t="link", c="LNE", between=("S1", "S3"), metres=8),
         route=[("ends", "Leg 1 to leg 2", "L to L", "less", "The ring is 56 m round, and 56 x 7.41 mΩ is {h}. The meter says {r}. A break or a bad joint reads high, never low, so the current has found a short cut."),
                ("ends", "Leg 1 to leg 2", "N to N", "less", "The neutral has the same short cut."),
                ("ends", "Leg 1 to leg 2", "cpc to cpc", "less", "So has the cpc ({h} expected). All three together: somebody has put an extra cable across the ring."),
                ("lead", "Socket 1", "L only", "ok", "Now find its ends. 12 m from leg 1 to socket 1 should be {h}, and it is. The short cut starts at socket 1 or later."),
                ("lead", "Socket 3", "L only", "less", "32 m of cable should read {h}. It reads {r}, so from socket 1 to socket 3 there is only 0.04 Ω. The 9 m to socket 2 alone would be 0.07 Ω, so the short cut leaves from socket 1 itself."),
                ("lead", "Socket 4", "L only", "step", "The reading at socket 3 plus 10 m of cable (10 x 7.41 mΩ = 0.07 Ω), give or take the last digit. After socket 3 the cable behaves again, so the short cut ends at socket 3.")],
         fix="Trace the extra cable between sockets 1 and 3 and take it out, so that the ring is one simple loop again. Then repeat the whole ring test: end to end, then both cross-linked tests at every socket."),
]
for _i, _c in enumerate(CASES, 1):
    _c["n"] = _i


# ---------- proof ----------

def verdict(c, t):
    """What a reading says next to the sound circuit, the words the routes use."""
    r, h = t["reading"], t["healthy"]
    if t["k"]["inst"] == "ir":
        if r == ">999 MΩ":
            return "clear"
        m = float(r.split()[0])
        return "zero" if m == 0 else "leak" if m < 1 else "?"
    if r == OL:
        return "ol"
    if h == OL:
        return "path"
    d = float(r.split()[0]) - float(h.split()[0])
    return "ok" if abs(d) < 0.015 else "high" if d > 0 else "less"


def verdicts(c, steps, wants):
    """The verdict of each route step; a `step` one is judged against the reading before it."""
    num = lambda x: float(x.split()[0]) if x != OL else 1e9
    out = []
    for i, (t, want) in enumerate(zip(steps, wants)):
        v = verdict(c, t)
        if want == "step" and v == "less":
            p = steps[i - 1]
            v = "step" if abs((num(t["reading"]) - num(p["reading"])) - (num(t["healthy"]) - num(p["healthy"]))) < 0.015 else "less"
        out.append(v)
    return out


def other_faults(c):
    """Every other fault the answer lists offer, as faults of the model: each type on every set of conductors, in every cable, at a point
    and across the ring; two conductors reversed at a point or at one end of a cable. Sizes and positions: a spread, and those that come
    closest to the case's own. By the page's rule a length includes the terminals at its ends, so only a reversal and two
    terminals touching inside a light have a point of their own."""
    own, runs, pts, out = c["fault"], runs_of(c), c["points"], []
    ats = sorted({x / 10 for x in range(11)} | ({own["at"]} if own["t"] in ("short", "low") else set()))
    highs = {0.3, 5, 60} | ({own["ohm"]} if own["t"] == "high" else set())
    pair_lows, wet = {20, 2000, 60000}, [(3000, 4500, 1500), (40000, 60000, 20000)]
    if own["t"] == "low" and len(own["c"]) == 2:   # the same leak, but the third conductor is in it as well
        pair_lows.add(own["ohm"])
        wet.append(tuple(own["ohm"] / 2 if k in own["c"] else 1000 for k in "LNE"))
    elif own["t"] == "low":                        # one pair of the three leaks alone
        pair_lows |= {x + y for x, y in itertools.combinations(own["ohms"], 2)}
        wet.append(own["ohms"])
    sets = cond_options(c)
    for i, (a, b, m, conds) in enumerate(runs):
        side = a if b == "B2" else b
        for k in (k for k in sets if set(k) <= set(conds)):
            out.append(dict(t="open", c=k, run=i))
            out += [dict(t="high", c=k, run=i, side=side, ohm=o) for o in highs]
            if len(k) == 2:
                out += [dict(t="short", c=k, run=i, ohm=0, at=at) for at in ats]
                out += [dict(t="low", c=k, run=i, ohm=o, at=0.5) for o in pair_lows]
                if c["kind"] != "radial" or i < len(runs) - 1:   # the last cable of a radial: the same as reversed at the last point
                    out.append(dict(t="swap", c=k, run=i, side=side))
            elif len(k) == 3:
                out += [dict(t="short", c=k, run=i, ohms=(0.001,) * 3, at=at) for at in ats]
                out += [dict(t="low", c=k, run=i, ohms=o, at=0.5) for o in wet]
    for p in pts:
        out += [dict(t="swap", c=k, point=p) for k in sets if len(k) == 2]
        if c["kind"] == "lights":
            out += [dict(t=t, c="SN", point=p, ohm=o) for t, os_ in (("short", [0]), ("low", pair_lows)) for o in os_]
    if c["kind"] == "ring":
        for i, j in itertools.combinations(range(len(pts)), 2):
            for k in sets:
                ms = range(1, 31) if own["t"] == "link" else (1, 8)
                out += [dict(t="link", c=k, between=(pts[i], pts[j]), metres=m) for m in ms]
    return [f for f in out if answer(c, f) != answer(c)]


def fits_told(c, f):
    """Would this fault give the complaint? Uses only what c["told"] says, see CASES."""
    told, lights, ring = c["told"], c["kind"] == "lights", c["kind"] == "ring"
    end = lambda k: ("end", "B1" if ring else "B", 0, k)
    legs = [(end(k), ("end", "B2", len(c["points"]), k)) for k in "LNE"] if ring else []
    earthed = [*legs, (end("N"), end("E"))]   # neutral and earth are joined at the supply
    for p in [*told.get("works", ()), *told.get("dead", ())]:
        a, b = ("term", p, "S" if lights else "L"), ("term", p, "N")
        r = [x < OHM_MAX for x in network(c, f, join=earthed, on=[p] if lights else ()).between((a, end("L")), (b, end("N")), (a, end("N")), (b, end("L")))]
        if (r[0] and r[1] or r[2] and r[3]) != (p in told.get("works", ())):   # line and neutral arrive, either way round
            return False
    trips = lambda on: network(c, f, join=earthed, on=on).between((end("L"), end("N")))[0] < 5   # a circuit-breaker needs a dead short
    if "breaker" in told and trips([]) != (told["breaker"] == "trips"):
        return False
    if told.get("breaker") == "trips with a switch" and not any(trips([p]) for p in c["points"]):
        return False
    if told.get("rcd") == "trips under load":
        le, *ne = network(c, f, join=legs).between((end("L"), end("E")), *((("term", p, "N"), end("E")) for p in c["points"]))
        return le > 230 / 0.03 and min(ne) < 40   # holds with nothing running; the load's way back has a path to earth: 13 A over 13 m of neutral is about 1.25 V, 30 mA through 40 ohm
    return True


def told_words(c):
    name = {"works": "works", "dead": "dead", "breaker": "circuit-breaker", "rcd": "RCD"}
    return "; ".join(f"{name[k]}: {v if isinstance(v, str) else ', '.join(place(c, p) for p in v)}" for k, v in c["told"].items()) or "nothing"


def same(a, b, inst):
    """Two readings nobody would tell apart: the same display, 0.01 ohm beside it, or both 100 megohm or more (sound insulation)."""
    if a == b or OL in (a, b):
        return a == b
    x, y = (float(r.split()[0].lstrip(">")) for r in (a, b))
    return abs(x - y) < 0.015 if inst == "ohm" else min(x, y) >= 100


def proof(c):
    """What it takes to prove a case: [(tests, answer)], the smallest sets only. Each is another answer that fits the complaint, with the
    numbers of the tests that would speak against it; answer None is a sound circuit, so at least one reading must show the fault.
    The fault is proved when one test of every set has been taken."""
    if "_proof" not in c:
        ts, mine = tests(c), answer(c)
        shows = [i for i, t in enumerate(ts) if t["reading"] != t["healthy"]]
        best = {frozenset(shows): ((True, True, 0, 9), None)}
        differs = lambda f, some: [i for i, r in zip(some, readings(c, f, [ts[i] for i in some])) if not same(r, ts[i]["reading"], ts[i]["k"]["inst"])]
        for f in other_faults(c):
            if fits_told(c, f) and differs(f, shows) != shows:   # else any reading that shows the fault speaks against this one too
                key = answer(c, f)
                against = frozenset(differs(f, range(len(ts))))
                rank = (key[0] != mine[0], key[2] != mine[2], -len(set(key[1]) & set(mine[1])), len(key[1]))   # the likeliest mix-up first
                if against not in best or rank < best[against][0]:
                    best[against] = rank, key
        small = [(rank, sorted(s), key) for s, (rank, key) in best.items() if not any(o < s for o in best)]
        c["_proof"] = [(set(s), key) for _, s, key in sorted(small, key=lambda x: x[:2])]
    return c["_proof"]


def check(say=print):
    bad = []
    # 1. The solver against a published example: IET Wiring Matters 89 (March 2022), "Resistance readings for Step 3 of the ring final circuit
    #    test": 60 m ring in 4.0/1.5 mm2, sockets every 10 m: 0.2003, 0.2283, 0.2451, 0.2507, 0.2451, 0.2283 ohm from the origin round.
    iet = dict(kind="ring", points=[f"S{i}" for i in range(1, 6)], metres=[10] * 6, size=("4", "1.5"), empty="", n=0)
    b1, b2 = ("end", "B1", 0), ("end", "B2", 5)
    net = network(iet, None, join=[((*b1, "L"), (*b2, "E")), ((*b2, "L"), (*b1, "E"))])
    got = net.between(((*b1, "L"), (*b1, "E")), *((("term", p, "L"), ("term", p, "E")) for p in iet["points"]))
    say("IET example, model:", " ".join(f"{g:.4f}" for g in got))
    if any(abs(g - w) > 0.0001 for g, w in zip(got, (0.2003, 0.2283, 0.2451, 0.2507, 0.2451, 0.2283))):
        bad.append(f"the model does not reproduce the IET example: {got}")
    for c in CASES:
        ts = tests(c)
        steps, wants = [find_test(c, *r[:3]) for r in c["route"]], [r[3] for r in c["route"]]
        sig = verdicts(c, steps, wants)
        for (kind, row, cell, want, _), t, v in zip(c["route"], steps, sig):
            if want == "ok_l":   # the reading that belongs to L to cpc turns up on N to cpc
                good = t["reading"] == find_test(c, kind, row, "L to cpc")["healthy"]
            else:
                good = v == want
            if not good:
                bad.append(f"case {c['n']}: {kind} / {row} / {cell} reads {t['reading']} (sound {t['healthy']}): {v}, the text says {want}")
        if not fits_told(c, c["fault"]):
            bad.append(f"case {c['n']}: the fault does not give the complaint ({told_words(c)})")
        taken = {next(i for i, t in enumerate(ts) if t is step) for step in steps}
        for against, key in proof(c):
            if not against & taken:
                bad.append(f"case {c['n']}: the route leaves another answer open: {answer_words(c, key)}")
        say(f"case {c['n']:2} {c['name']:22} {len(ts):2} tests, route {len(steps)}, {len(proof(c)):2} sets to prove, answer {answer(c)}")
    if bad:
        raise SystemExit("am2_fault check:\n  " + "\n  ".join(bad))
    say("all cases agree with their routes, and every route leaves one answer")


# ---------- the page ----------
# One fault at a time. The HTML is the simple version that works without a script: the complaint, the drawing, each kind of test folded
# with its readings in a table, and the answer folded. tools/am2-fault.js turns the same HTML into the game (pick a test, take a reading,
# name the fault, result), so no reading, list or explanation is written twice. What only the game needs is in data-game.

def day_case(day):
    return (day - 1) % len(CASES) + 1


def game(c):
    """data-game: the three answer lists, the right answers in them, the short route's length, and the sets of tests that prove the fault
    ([words of the other answer that still fits, [numbers of the tests that speak against it]], see proof())."""
    kind, cond, where = answer(c)
    what = [t for t in TYPES if c["kind"] == "ring" or t[0] != "link"]
    conds, places = cond_options(c), where_options(c)
    return dict(what=[[a, b] for _, a, b in what], cond=[cond_name(k) for k in conds], where=[label for _, label in places],
                right=[[t[0] for t in what].index(kind), conds.index(cond), [k for k, _ in places].index(where)],
                route=len(c["route"]), open=[[answer_words(c, key), sorted(against)] for against, key in proof(c)])


def diagram(c):
    """The circuit as a small drawing (inline SVG, colours from assets/am2-fault.css) with its text for screen readers."""
    runs, t = runs_of(c), []
    text = "; ".join(f"{place(c, a)} to {place(c, b)}, {m} m" for a, b, m, _ in runs)
    line = lambda x1, y1, x2, y2: t.append(f'<path d="M{x1} {y1}L{x2} {y2}"/>')
    words = lambda x, y, s, cls="", anchor="middle": t.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}"{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}>{E(s)}</text>')
    box = lambda x, y, w, h, s: (t.append(f'<rect x="{x - w / 2:g}" y="{y - h / 2:g}" width="{w}" height="{h}" rx="6"/>'), words(x, y + 5, s, "tb"))
    m = c["metres"]
    if c["kind"] == "ring":
        h, xs, top, low = 190, (150, 280), 36, 150
        t.append(f'<path d="M40 75V{top}H280V{low}H40V111"/>')
        box(40, 93, 70, 38, "Board")
        for x, y, s in ((xs[0], top, "S1"), (xs[1], top, "S2"), (xs[1], low, "S3"), (xs[0], low, "S4")):
            box(x, y, 40, 30, s)
        words(84, top - 10, f"{m[0]} m"); words(215, top - 10, f"{m[1]} m"); words(292, 98, f"{m[2]} m", anchor="start")
        words(215, low + 22, f"{m[3]} m"); words(84, low + 22, f"{m[4]} m")
        words(46, 62, "leg 1", "ts", "start"); words(46, 128, "leg 2", "ts", "start")
    elif c["kind"] == "lights":
        h, xs = 176, (128, 220, 312)
        line(60, 56, xs[-1], 56)
        box(34, 56, 60, 36, "Board")
        for i, x in enumerate(xs):
            line(x, 56, x, 138)
            t.append(f'<circle cx="{x}" cy="56" r="14"/>')
            words(x, 61, str(i + 1), "tb"); words(x, 32, f"Light {i + 1}", "ts")
            box(x, 138, 34, 26, str(i + 1)); words(x, 168, f"Switch {i + 1}", "ts")
            words(x + 6, 102, f"{c['drops'][i]} m", anchor="start")
            words((64 if i == 0 else xs[i - 1] + 14) / 2 + (x - 14) / 2, 48, f"{m[i]} m")
    else:
        n = len(m)
        step, w = {3: (100, 34), 4: (75, 38), 5: (60, 34)}[n]
        xs = [360 - step * (n - i) + step / 2 - 8 for i in range(n)]
        h = 92 if c.get("names") else 70
        line(50, 48, xs[-1], 48)
        box(30, 48, 56, 34, "Board")
        for i, x in enumerate(xs):
            box(x, 48, w, 30, c["points"][i])
            words(((58 if i == 0 else xs[i - 1] + w / 2) + x - w / 2) / 2, 22, f"{m[i]} m")
            if c.get("names"):
                words(x, 82, cap(c["names"][i]), "ts")
    live, cpc = c["size"]
    cable = (f"Cable: {live} mm² conductors with a {cpc} mm² cpc" if live != cpc else f"Cable: three {live} mm² cores, one of them the cpc")
    return (f'<figure class="ft-plan"><svg viewBox="0 0 360 {h}" role="img" aria-label="{E(cap(text))}">{"".join(t)}</svg>'
            f'<figcaption>{E(c["circuit"])}. {cable}.</figcaption></figure>')


def case_html(c):
    n, f = c["n"], f"f{c['n']}"
    kind_answer, cond_answer, where_answer = answer(c)
    folds, i = [], 0
    for k in kinds(c):   # the cells stand in the order of tests(c): their place is the test's number in data-game
        rows = []
        for row, cells in k["rows"]:
            tds = []
            for cell, *_ in cells:
                t = tests(c)[i]
                i += 1
                assert (t["row"], t["cell"]) == (row, cell)
                tds.append(f'<td><span>{E(cell)}</span> <b>{E(t["reading"])}</b></td>')
            rows.append(f'<tr><th scope="row">{E(row)}</th>{"".join(tds)}</tr>')
        folds.append(f'<details class="kind"><summary>{E(k["name"])}</summary><p>{E(k["note"])}</p><table><tbody>{"".join(rows)}</tbody></table></details>')
    steps = []
    for kind, row, cell, _, why in c["route"]:
        t = find_test(c, kind, row, cell)
        k = t["k"]
        sound = "the same" if t["reading"] == t["healthy"] else t["healthy"]
        steps.append(f'<li><p><strong>{E(k["name"])}.</strong> {E(row)}, {E(cell)}: <b class="rd">{E(t["reading"])}</b> <span class="muted">(sound circuit: {E(sound)})</span></p>'
                     f'<p>{E(why.format(r=t["reading"], h=t["healthy"]))}</p></li>')
    extra = ""
    if c.get("extra"):
        kind, row, cell, words = c["extra"]
        t = find_test(c, kind, row, cell)
        per = {"L to N": 2 * R_PER_KM[c["size"][0]], "N to cpc": R_PER_KM[c["size"][0]] + R_PER_KM[c["size"][1]]}[cell]
        m = "" if t["reading"] == OL else f'{float(t["reading"].split()[0]) * 1000 / per:.0f}'
        extra = f'<p class="callout">{E(words.format(r=t["reading"], m=m))}</p>'
    ty = next(a for k, a, _ in TYPES if k == kind_answer)
    where = next(label for k, label in where_options(c) if k == where_answer)
    data = E(json.dumps(game(c), ensure_ascii=False, separators=(",", ":")))
    return (f'<section class="case{" def" if n == 1 else ""}" id="fault-{n}" aria-labelledby="{f}h" data-game="{data}">\n<div class="brief">\n'
            f'<p class="tag"><b>Fault {n} of {len(CASES)}</b> · {E(c["level"])}</p>\n<h2 id="{f}h">{E(c["name"])}: {E(c["symptom"])}</h2>\n<p class="said">{E(c["complaint"])}</p>\n{diagram(c)}\n'
            f'<p class="safe">Isolated, locked off and proved dead. There is one fault.</p>\n</div>\n'
            f'<div class="play">\n<div class="kinds"><h3>Pick a test</h3>\n<p class="off">Open only the tests you would take. Then say what the fault is, on which conductors and where.</p>\n{"".join(folds)}</div>\n'
            f'<details class="sol"><summary>The answer and a short route: {len(steps)} tests</summary>\n<p class="ans"><strong>{E(ty)}, {E(cond_name(cond_answer)[0].lower() + cond_name(cond_answer)[1:])}. {E(where)}.</strong></p>\n'
            f'<ol>{"".join(steps)}</ol>{extra}\n<p><strong>Put it right and prove it.</strong> {E(c["fix"])}</p></details>\n</div>\n</section>')


def render():
    """<!--am2fault-->: the faults, one of them open, and the list of the others behind one line."""
    days = lambda n: ", ".join(str(d) for d in range(1, 32) if day_case(d) == n)
    tiles = "".join(f'<li><a href="#fault-{c["n"]}"><strong>{c["n"]}. {E(c["name"])}</strong><span>{E(cap(c["symptom"]))} · {E(c["level"])}</span>'
                    f'<span class="off">Fault of the day on {days(c["n"])}</span></a></li>' for c in CASES)
    return ('<div class="cases" id="cases" data-nosnippet>\n' + "\n".join(case_html(c) for c in CASES)
            + f'\n<details class="fold others" id="pick"><summary>All {len(CASES)} faults</summary>\n<ul class="faults">{tiles}</ul></details>\n</div>')


def table():
    """<!--am2fault:cables-->: the cable sizes the cases use and their resistance per metre."""
    rows = "".join(f"<tr><td>{s} mm²</td><td>{R_PER_KM[s]:g} mΩ</td><td>{u}</td></tr>" for s, u in (
        ("1", "cpc of the lighting cable"), ("1.5", "lighting line, neutral and switched line; cpc of the socket cable; the garden cable"),
        ("2.5", "socket line and neutral; cpc of the cooker cable"), ("6", "cooker line and neutral")))
    return ('<div class="table-wrap">\n<table>\n<thead><tr><th>Copper conductor</th><th>For each metre, one way</th><th>Where the trainer uses it</th></tr></thead>\n'
            f'<tbody>{rows}</tbody>\n</table>\n</div>')


def css():
    """assets/am2-fault.css, only on this page. `.js` is set on .cases by the script; without it the folds and tables below are the page."""
    rules = [
        "/* AM2 fault finding trainer, made by tools/am2_fault.py css(). */",
        "main .cases{margin:0 0 16px}.cases [hidden]{display:none!important}.js .off{display:none}",
        # one fault at a time: the one in the address (#fault-3), else fault 1; the script shows today's
        ".case{display:none;grid-template-columns:minmax(0,1fr);scroll-margin-top:8px;border:2px solid var(--line);border-radius:18px;padding:12px 14px}.def{display:grid}.cases:has(.case:target) .def:not(:target){display:none}.case:target{display:grid}",
        ".cases.js .case:not(.on){display:none}.cases.js .case.on{display:grid}",
        ".tag{font-size:.875rem;font-weight:700;color:var(--accent);margin:0}.case h2{margin:0 0 4px;font-size:1.125rem}.case h3{margin:0 0 8px;font-size:1.0625rem}.case h3:focus,.case h2:focus{outline:0}.said{margin:0 0 6px;line-height:1.45}",
        ".ft-plan{margin:6px 0 4px}.ft-plan svg{display:block;width:100%;max-width:440px;height:auto}.ft-plan figcaption,.safe{font-size:.875rem;line-height:1.4;color:var(--muted)}.safe{margin:0 0 12px}",
        ".ft-plan path{fill:none;stroke:var(--fg);stroke-width:2}.ft-plan rect,.ft-plan circle{fill:var(--card);stroke:var(--fg);stroke-width:1.5}.ft-plan text{fill:var(--fg);font-size:14px}.ft-plan .tb{font-weight:700}.ft-plan .ts{font-size:12px;fill:var(--muted)}",
        # rows to press: a kind of test, an answer, and the folds of the version without a script
        ".kind,.opt{display:block;width:100%;min-height:48px;margin:0 0 8px;padding:8px 14px;border:1.5px solid var(--line);border-radius:12px;background:var(--card);color:var(--fg);font:inherit;line-height:1.3;text-align:left}",
        "button.kind,button.opt{cursor:pointer}.kind:hover,.opt:hover,.pt:hover{border-color:var(--accent)}.kind b,.opt b{font-weight:600}.kind small,.opt small{display:block;color:var(--muted);font-size:.875rem}",
        "details.kind{padding:0 14px}details.kind table{margin-bottom:10px}.kind summary{line-height:1.3}",
        ".case button:focus-visible{outline:3px solid var(--accent);outline-offset:2px}",
        ".half{display:grid;grid-template-columns:1fr 1fr;gap:0 8px}.opt.is{border-color:var(--accent);box-shadow:inset 0 0 0 1px var(--accent)}",
        # where to measure: one row for each point, one key for each pair; a key turns into its reading
        ".case table{font-size:.9375rem}.case th,.case td{padding:3px 3px;border:0;vertical-align:middle}.case th{width:30%;font-weight:600;line-height:1.25;padding-left:0}.case td:last-child{padding-right:0}",
        ".pt{display:flex;flex-direction:column;align-items:center;justify-content:center;width:100%;min-height:48px;padding:4px 2px;border:1.5px solid var(--line);border-radius:10px;background:var(--bg);color:var(--accent);font:inherit;font-weight:600;line-height:1.2;cursor:pointer}",
        ".pt.got{border:2px solid var(--accent);background:var(--chip);color:var(--fg);cursor:default}.pt.got span{font-size:.8125rem;font-weight:400}.pt b{white-space:nowrap}",
        "button.link{border:0;background:none;color:var(--accent);font:inherit;font-weight:600;padding:10px 0;min-height:44px;cursor:pointer;text-decoration:underline;text-underline-offset:3px}",
        ".ft.mm{display:block;margin:0}.how{margin:0 0 6px;font-size:.9375rem}.how summary{color:var(--accent);min-height:40px}.how p{margin:0 0 8px}",
        ".log{list-style:none;margin:10px 0 0;padding:0}.log li{display:flex;justify-content:space-between;gap:12px;max-width:none;margin:0 0 4px;padding:6px 12px;border-left:4px solid var(--accent);background:var(--chip);border-radius:0 8px 8px 0;font-size:.9375rem;line-height:1.35}.log b{white-space:nowrap}",
        ".case>.play{display:flex;flex-direction:column}.case>.play>:not(.sr){width:100%}[data-step=name] .log{order:-1;margin:0 0 14px}",
        ".go{display:flex;flex-wrap:wrap;align-items:center;gap:8px 16px;margin:12px 0 0}.chosen{margin:0 0 12px;font-weight:600}.hint{font-size:.9375rem;color:var(--muted);margin:0 0 8px}",
        ".end ul{padding-left:20px;margin:0 0 8px}.end p{margin:0 0 8px}.end .go{margin:0}.end .copy{margin:0 0 10px}.go [role=status]{font-weight:700}.go .yes:not(:empty)::before{content:'\\2713  '}",
        ".won::before{content:'\\2713  ';color:var(--ok)}.miss::before{content:'\\2717  ';color:var(--bad)}",
        ".sr{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}",
        ".sol{margin:12px 0 0}.sol summary{color:var(--accent)}.sol ol{padding-left:22px}.sol ol p{margin:0 0 6px}.rd{white-space:nowrap}",
        ".others{border-top:0}.others>summary{color:var(--accent)}.faults{list-style:none;margin:0;padding:0;display:grid;gap:8px}.faults li{margin:0;max-width:none}",
        ".faults a{display:block;min-height:44px;padding:8px 14px;border:1.5px solid var(--line);border-radius:12px;background:var(--card);color:var(--fg);text-decoration:none}.faults a:hover{border-color:var(--accent)}.faults strong{display:block;line-height:1.3}.faults span{display:block;font-size:.875rem;color:var(--muted)}.js .faults .off{display:none}",
        "body:has(.case.playing) .sticky{display:none}",   # the bar does not cover the game while somebody is in it
        "@media (min-width:600px){.faults{grid-template-columns:1fr 1fr}}",
        "@media (min-width:860px){.wrap{max-width:960px}.case{padding:18px 22px;grid-template-columns:minmax(0,10fr) minmax(0,11fr);gap:0 32px;align-items:start}}",
        "@media print{.cases{display:none}}",
    ]
    return "\n".join(rules) + "\n"


# ---------- the blind check ----------

def sheet(where):
    """checker.md: every case with its circuit, complaint and all possible readings, no answers. answers.md: the answers and sources."""
    os.makedirs(where, exist_ok=True)
    q = ["# AM2 fault trainer: checker's sheet", "",
         "Made by `tools/am2_fault.py sheet` from the same model as the page. Find the one fault of each case from the complaint and the readings, before you open `answers.md`: "
         "what it is, on which conductors, and where. Then check the readings against each other: do they all fit one circuit with one fault?", "",
         "Resistance used, mΩ per metre at 20 °C: " + ", ".join(f"{s} mm² {r:g}" for s, r in R_PER_KM.items()) + ". Leads nulled, sound joints count as 0 Ω. Continuity range to 99.9 Ω, then OL. "
         "Insulation at 500 V d.c., display to 999 MΩ. All tests are dead tests. A length includes the terminals at both its ends.", ""]
    a = ["# AM2 fault trainer: answers (open only after the blind check)", ""]
    for c in CASES:
        q += [f"## Fault {c['n']}: {c['name']}: {c['symptom']}", "", f"- Circuit: {c['circuit']}; {c['size'][0]} mm² conductors, {c['size'][1]} mm² cpc",
              "- Cables: " + "; ".join(f"{place(c, x)} to {place(c, y)} {m} m" for x, y, m, _ in runs_of(c)), f"- Complaint: {c['complaint']}",
              "- What: " + "; ".join(t for k, t, _ in TYPES if c["kind"] == "ring" or k != "link"),
              "- Which conductors: " + "; ".join(cond_name(k) for k in cond_options(c)), "- Where: " + "; ".join(x for _, x in where_options(c)), ""]
        for k in kinds(c):
            q += [f"**{k['name']}.** {k['note']}", "", "| Point | " + " | ".join(["Reading"] * max(len(cells) for _, cells in k["rows"])) + " |",
                  "|---" * (1 + max(len(cells) for _, cells in k["rows"])) + "|"]
            for row, cells in k["rows"]:
                q.append(f"| {row} | " + " | ".join(f"{cell}: {find_test(c, k['id'], row, cell)['reading']}" for cell, *_ in cells) + " |")
            q.append("")
        kind, cond, where_key = answer(c)
        f = c["fault"]
        model = {"open": "conductor cut", "short": f"0 Ω at {f.get('at', 0):.0%} of the length", "low": f"{f.get('ohm') or f.get('ohms')} Ω at {f.get('at', 0):.0%} of the length",
                 "high": f"{f.get('ohm')} Ω at the {place(c, f['side']) if 'side' in f else ''} end", "swap": "the two conductors in each other's terminals",
                 "link": f"an extra {f.get('metres')} m cable of the same size"}[kind]
        a += [f"## Fault {c['n']}: {c['name']}", "", f"**{next(t for k, t, _ in TYPES if k == kind)}; {cond_name(cond)}; {next(x for k, x in where_options(c) if k == where_key)}.** Model: {model}.", ""]
        for i, (kd, row, cell, _, why) in enumerate(c["route"], 1):
            t = find_test(c, kd, row, cell)
            a.append(f"{i}. {t['k']['name']}: {row}, {cell}: **{t['reading']}** (sound circuit {t['healthy']}). {why.format(r=t['reading'], h=t['healthy'])}")
        if c.get("extra"):
            t = find_test(c, *c["extra"][:3])
            a.append(f"- Extra: {t['k']['name']}: {t['row']}, {t['cell']}: {t['reading']}")
        a += ["", f"Fix: {c['fix']}", ""]
        a += [f"The proof takes this from the complaint: {told_words(c)}.", ""]
    a += ["## Sources (read 26/12/2026)", "",
          "- Resistance per metre and cpc sizes: Prysmian 6242Y datasheet, https://datasheet.prysmian.com/pdf/datasheet/en-GB/312416 ; same figures https://www.bayka.de/en/service/technical-information/conductor-resistance (EN 60228)",
          "- Ring readings: IET Wiring Matters 89, March 2022, https://electrical.theiet.org/wiring-matters/years/2022/89-march-2022/resistance-readings-for-step-3-of-the-ring-final-circuit-test/ . `python3 tools/am2_fault.py check` reproduces its worked ring (0.2003, 0.2283, 0.2451, 0.2507, 0.2451, 0.2283 Ω)",
          "- Insulation resistance: 500 V d.c., equipment disconnected, circuits tested singly on a low reading: NICEIC on Voltimum, https://www.voltimum.co.uk/news/niceic/insulation-resistance-low-voltage",
          "- What Section D asks (type, conductors, between which two points, fix, proof), 2 hours: NET AM2S v1 Pre-Assessment Manual, March 2025, page 12, https://www.netservices.org.uk/wp-content/uploads/2025/04/NET-AM2S-v1-Pre-Assessment-Manual-2503.pdf and https://www.netservices.org.uk/am2s-v1/",
          "- Dead testing after safe isolation, proving before and after: HSE GS38 paragraphs 20 and 25, https://www.hse.gov.uk/pubns/priced/gs38.pdf ; HSG85 paragraphs 53 to 55, https://www.hse.gov.uk/pubns/priced/hsg85.pdf",
          "- Assumed by us, no source needed: lengths, fault values, insulation of sound cable (100,000 MΩ for one metre), the display limits, one fault for each case.", ""]
    for name, lines in (("checker.md", q), ("answers.md", a)):
        with open(os.path.join(where, name), "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines))
        print(os.path.join(where, name))


if __name__ == "__main__":
    if sys.argv[1:2] == ["sheet"] and len(sys.argv) == 3:
        sheet(sys.argv[2])
    else:
        check()
