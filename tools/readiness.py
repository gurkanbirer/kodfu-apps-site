#!/usr/bin/env python3
"""The 18th Edition readiness test on /18th-edition-readiness-test/ (27/12/2026): ten quick questions, then a score, the Parts of
BS 7671 to look at first and a revision route. No script: it is the step by step mini mock of tools/build.py (radio buttons, CSS
counters, :target) with its own result, and the result shows what fits the answers with CSS :has().

QUESTIONS are ids of the shipped Sparkwise bank; they must be free in the app (check() stops the build). On 27/12/2026 none of them
was on another page of the site. Every question names its Part of BS 7671 through the app's own topic list, and so does the share of each
Part in the exam (`mockWeight` of the manifest, the test specification of City & Guilds 2382-26 on /18th-edition-exam/#spec).
LINKS says which page of ours to open after a miss: a question without a link stops the build."""

PATH = "18th-edition-readiness-test/"
EXAM = "bs7671"
MINUTES = 5
Q = "sw-bs7671-"
# In the order of the book. 2 + 3 + 2 + 1 + 1 + 1: the 60 questions of the exam (12, 15, 14, 4, 7, 8) shared out over ten, largest remainder.
QUESTIONS = [Q + x for x in ("sp-0024", "gc-0003", "shk-0002", "shk-0003", "dis-0002", "wir-0003", "oeq-0002", "it-0027", "swh-0003", "calc-0002")]
AREAS = [   # `part` of the app's topics, what the result calls it
    ("Parts 1 to 3", "Parts 1 to 3", "scope, definitions, supply"),
    ("Part 4", "Part 4", "protection for safety"),
    ("Part 5", "Part 5", "cables, devices, equipment"),
    ("Part 6", "Part 6", "inspection and testing"),
    ("Part 7", "Part 7", "special locations"),
    ("Part 8 and appendices", "Part 8", "with appendices and sums"),
]
LINKS = [   # after a miss on one of these questions -> this page; one or two for a question, so that the route stays short
    (("sp-0024",), "amendment-4/", "What Amendment 4 changed"),
    (("gc-0003",), "earthing-systems/", "Earthing systems: TN-S, TN-C-S and TT"),
    (("shk-0002", "shk-0003"), "practice/18th-edition/shock-protection/", "10 questions on electric shock"),
    (("shk-0002", "shk-0003"), "max-zs/", "Maximum Zs and disconnection"),
    (("dis-0002",), "practice/18th-edition/disturbances-isolation/", "10 questions on surges, isolation and switching"),
    (("wir-0003",), "practice/18th-edition/wiring-systems/", "10 questions on wiring systems"),
    (("oeq-0002",), "practice/18th-edition/other-equipment/", "10 questions on generators, batteries and other equipment"),
    (("it-0027",), "practice/18th-edition/inspection-testing/", "10 questions on inspection and testing"),
    (("swh-0003",), "bathroom-zones/", "Bathroom zones 0, 1 and 2"),
    (("calc-0002",), "cable-sizing-voltage-drop/", "Voltage drop and cable sizing, step by step"),
]


def tag():
    """The fragment writes <!--readiness-->; this is the mini mock behind it."""
    return (f'<!--minimock:{EXAM} readiness=1 steps=1 min={MINUTES} ids={",".join(QUESTIONS)} '
            f'title="Ten questions, five minutes"-->')


def _areas(files):
    """[(name, what, share of the 60 exam questions, [question numbers])], in the order of the book."""
    m = files[f"manifest.{EXAM}.json"]
    part_of, share = {}, {}
    for t in m["topics"]:
        share[t["part"]] = share.get(t["part"], 0) + (t.get("mockWeight") or 0) * m["mock"]["questionCount"]
        part_of.update((q["id"], t["part"]) for q in files[t["file"]]["questions"])
    out = [(name, what, round(share[part]), [i for i, q in enumerate(QUESTIONS, 1) if part_of.get(q) == part]) for part, name, what in AREAS]
    return out, m["mock"]["questionCount"]


def check(files, free):
    """Stops the build when a question is not free in the app, has no Part or no page to go to, or when the shares do not add up."""
    bad = [f"{q} is not a free question of the app" for q in QUESTIONS if q not in free]
    areas, total = _areas(files)
    bad += [f"no question from {name}" for name, _, _, nums in areas if not nums]
    if sum(len(a[3]) for a in areas) != len(QUESTIONS):
        bad.append("a question has no Part in AREAS")
    if sum(a[2] for a in areas) != total:
        bad.append(f"the shares of the Parts add up to {sum(a[2] for a in areas)}, not {total}")
    linked = {Q + x for ids, _, _ in LINKS for x in ids}
    bad += [f"{q} has no page in LINKS" for q in QUESTIONS if q not in linked] + [f"LINKS names {q}, which is not asked" for q in linked - set(QUESTIONS)]
    if bad:
        raise SystemExit("tools/readiness.py:\n  " + "\n  ".join(bad))


def _right(nums):
    """The form while every one of these questions is answered right."""
    return ".rd" + "".join(f":has(#mm1-q{n} .k:checked)" for n in nums)


def _num(short):
    return QUESTIONS.index(Q + short) + 1


def css(files):
    areas, _ = _areas(files)
    k = range(1, len(areas) + 1)
    out = ["/* /18th-edition-readiness-test/ only (tools/readiness.py): what the result shows for which answers */",
           ".rd{counter-reset:mmok mmdone " + " ".join(f"rg{i}" for i in k) + "}"]
    out += [f".mq.g{i} input.k:checked{{counter-increment:mmdone mmok rg{i}}}.rg{i}::after{{content:counter(rg{i})}}" for i in k]
    # everything is shown until the answers say otherwise, so a browser without :has() gets the whole route
    out += [f"{_right(a[3])} :is(.look{i},.step{i}){{display:none}}" for i, a in enumerate(areas, 1)]
    out += [f"{_right([_num(x) for x in ids])} .to{j}{{display:none}}" for j, (ids, _, _) in enumerate(LINKS, 1)]
    out += [".rd-all,.rd-none,.rd-skip{display:none}", f"{_right(range(1, len(QUESTIONS) + 1))} .rd-all{{display:block}}{_right(range(1, len(QUESTIONS) + 1))} .rd-some{{display:none}}",
            "@supports selector(:has(*)){.rd:not(:valid) .rd-skip{display:block}"
            ".rd:not(:has(.mo input:checked)) .mm-end>:not(.rd-none){display:none}.rd:not(:has(.mo input:checked)) .rd-none{display:block}"
            ".rd:has(.mm-end:target) :is(.mm-bar,.mm-head){display:none}}",
            ".rd .rd-res{padding:16px 18px}.rd .rd-res h3{font-size:1.125rem;margin:20px 0 6px}.rd .rd-res .rd-score{font-size:1.625rem;margin:0 0 6px}",
            ".rd-res table{width:100%}.rd-res td:not(:first-child),.rd-res th:not(:first-child){white-space:nowrap}.rd-res td small{display:block;color:var(--muted);font-size:.875rem}",
            ".look{display:inline-block;white-space:nowrap;background:var(--badbg);color:var(--bad);font-weight:700;font-size:.75rem;line-height:1.5;border-radius:6px;padding:0 6px}",
            ".rd-route{margin:8px 0 0;padding-left:26px}.rd-route li{margin:0 0 10px}.rd-route a{display:block;width:fit-content;padding:5px 0}",
            ".rd-again{display:flex;flex-wrap:wrap;gap:2px 20px;margin:12px 0 0}.rd-again a{padding:8px 0}"]
    return "\n".join(out) + "\n"


def render(m):
    """`m`: mid, minutes, title, items (the questions as minimock() writes them), files, free (ids free in the app), play (the button), price."""
    check(m["files"], m["free"])
    if m["mid"] != "mm1":
        raise SystemExit("tools/readiness.py: the readiness test must be the first mock on its page")
    areas, total = _areas(m["files"])
    n = len(QUESTIONS)
    group = {q: i for i, a in enumerate(areas, 1) for q in a[3]}
    items = []
    for i, x in enumerate(m["items"], 1):
        x = x.replace('<li class="mq"', f'<li class="mq g{group[i]}"', 1).replace('<span class="a">Skip</span>', '<span class="a">Not sure, skip it</span>', 1)
        cut = x.find(' <a class="so"')   # nobody stops half way: a skipped question counts as one to look at, a question never seen cannot
        items.append((x if cut < 0 else x[:cut] + "</p></li>").replace(">See my score<", ">See my result<"))
    rows = "\n".join(f'<tr><td>{name} <span class="look look{i}">look here first</span><small>{what}</small></td><td><span class="rg{i}"></span> of {len(nums)}</td><td>{share} of {total}</td></tr>'
                     for i, (name, what, share, nums) in enumerate(areas, 1))
    steps = []
    for i, (name, what, share, nums) in sorted(enumerate(areas, 1), key=lambda a: -a[1][2]):   # the Parts with the most questions in the exam first
        go = "".join(f'<a class="to{j}" href="~/{href}">{text}</a>' for j, (ids, href, text) in enumerate(LINKS, 1) if _num(ids[0]) in nums)
        steps.append(f'<li class="step{i}"><strong>{name}</strong> {what}{go}</li>')
    return f"""<form class="mm mm-t{m['minutes']} mm-one rd" id="mm1" aria-labelledby="mm1-h">
<div class="mm-head">
<h2 id="mm1-h">{m['title']}</h2>
<p>No book this time. <input type="checkbox" class="mm-go" id="mm1-go"><label class="mm-start" for="mm1-go">Start the {m['minutes']}-minute timer</label></p>
</div>
<ol class="mm-list">
{chr(10).join(items)}
</ol>
<div class="mm-bar" aria-label="Timer and score"><span class="mm-clock" role="timer"></span><span class="mm-tally"><span class="mm-okc"></span> right · <span class="mm-donec"></span> of {n} answered</span><span class="mm-up">Time is up</span><span class="mm-prog"><i></i></span></div>
<section class="mm-end" id="mm1-end" aria-labelledby="mm1-e">
<p class="rd-none">Nothing answered yet. <a href="#mm1-q1">Start with question 1</a>.</p>
<div class="card rd-res">
<h3 class="rd-score" id="mm1-e">You got <span class="mm-okc"></span> of {n} right</h3>
<p class="rd-skip">You answered <span class="mm-donec"></span> of the {n}. A skipped question counts as one to look at.</p>
<p><strong>Ten questions cannot tell you if you will pass.</strong> The real exam is {total} questions in 2 hours, open book, about 60% to pass.</p>
<h3>By Part of BS 7671</h3>
<div class="table-wrap"><table>
<thead><tr><th>Part</th><th>Here</th><th>Exam</th></tr></thead>
<tbody>
{rows}
</tbody>
</table></div>
<h3>Your revision route</h3>
<p class="rd-some">One to three questions a Part is a hint, not a diagnosis. The Parts with the most exam questions come first.</p>
<p class="rd-all">Nothing missed. Ten questions are a small sample, so go on to these two.</p>
<ol class="rd-route">
{chr(10).join(steps)}
<li><strong>Speed with the book open</strong><a href="~/find-it-in-bs-7671/">10 look-ups in 20 minutes</a></li>
<li><strong>A long paper against the clock</strong><a href="~/18th-edition-mock-test/">The free 18th Edition mock exam, at the real pace</a></li>
</ol>
<p class="rd-again"><a href="#mm1-q1">See the questions</a> <a href="~/{PATH}">Start again</a></p>
</div>
<div class="card aq">
<h3>Go on in Sparkwise</h3>
<p>Sparkwise is our own revision app, and these ten questions come from it. It has {{{{count:{EXAM}}}}} for the 18th Edition, each explained, timed mocks of {total} questions in 2 hours, and your score by Part. <strong>Free to try:</strong> {{{{free:{EXAM}}}}} questions, one full mock and one short mock. {m['price']}</p>
<p class="mm-actions">{m['play']}</p>
</div>
</section>
</form>"""
