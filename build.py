"""Build the static site from content/go1.py, go2.py, go3.py and extras.py.
Every code example is run, every worked number is recomputed, and every explorer is checked against its worked example.
Usage: python3 build.py"""
import os, sys, json, html, csv, subprocess, tempfile, hashlib, random, collections

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "content"))
from h import THEMES, BLOOM
import go1, go2, go3, extras

SITE = "Agentic AI in three goes"
VER = "20261225b"  # cache-busting tag for CSS/JS: change it whenever a file in assets/ changes
ASOF = "December 2026"
GLYPH = '<svg viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="16" r="11" fill="none" stroke="currentColor" stroke-width="5" stroke-dasharray="52 17"/><path d="M27 9l3 8-9-1z" fill="currentColor"/></svg>'
GO = {1: ("Foundations", "The whole subject in outline, in plain words.", "Remember, Understand"),
      2: ("Build and implement", "The same ground again, with the reasoning, the sums and working code.", "Apply, Analyze"),
      3: ("Research frontier", "The hard corners, the open disputes and designing your own study.", "Evaluate, Create")}
esc = html.escape
MODS = go1.M + go2.M + go3.M
BYID = {m["id"]: m for m in MODS}


# ---------------------------------------------------------------- validation
def validate():
    assert len(MODS) == 24 and len({m["slug"] for m in MODS}) == 24
    for m in MODS:
        title, src, _ = m["code"]
        f = tempfile.NamedTemporaryFile("w", suffix=".py", delete=False); f.write(src); f.close()
        r = subprocess.run([sys.executable, f.name], capture_output=True, text=True, timeout=120)
        assert r.returncode == 0, (m["id"], r.stderr[-600:])
        m["code_out"] = r.stdout.strip()
        with open(os.path.join(ROOT, "labs", f"m{m['id'].replace('.', '_')}_{m['slug'][:40]}.py"), "w") as out:
            out.write(f'"""Module {m["id"]}: {m["title"]}\n{title}. Runs offline with the standard library only."""\n' + src)
        for expr, want in m["checks"]:                       # every number in a worked example or problem
            got = eval(expr, {"__builtins__": {}, "round": round, "min": min, "max": max, "sum": sum, "range": range, "len": len, "abs": abs})
            assert abs(got - want) < 1e-6 * max(1, abs(want)), (m["id"], expr, got, want)
        for q in m["quiz"]: assert sum(o[2] for o in q["opts"]) == 1, m["id"]
    specs = {m["id"]: m["widget"] for m in MODS}             # explorers: evaluate the JS expressions at the start settings
    js = """const S=JSON.parse(require('fs').readFileSync(0,'utf8'));const out={};
for(const id in S){const w=S[id],ids=w.sliders.map(s=>s[0]),v=w.sliders.map(s=>s[5]);out[id]={};
for(const o of w.outs)out[id][o[0]]=new Function(...ids,'return ('+o[1]+');')(...v);
const c=w.chart;if(c[0]==='bars'){for(const b of c[1])new Function(...ids,'return ('+b[1]+');')(...v);new Function(...ids,'return ('+c[2]+');')(...v);}
else new Function(...ids,'return ('+c[2]+');')(...v);}
console.log(JSON.stringify(out));"""
    r = subprocess.run(["node", "-e", js], input=json.dumps(specs), capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-800:]
    got = json.loads(r.stdout)
    for m in MODS:
        assert m["widget"]["expect"], m["id"]
        for label, want in m["widget"]["expect"].items():
            g = got[m["id"]][label]
            assert abs(g - want) < 1e-6 * max(1, abs(want)), (m["id"], "explorer", label, g, want)
    print("validated:", len(MODS), "modules, code runs, worked numbers and explorer readouts agree")


# ---------------------------------------------------------------- page shell
def head(title, desc, depth=0):
    up = "../" * depth
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Overpass:wght@400;500;600;700;800&family=Overpass+Mono:wght@400;600&family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;1,8..60,400&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{up}assets/css/site.css?v={VER}">
<link rel="icon" href="{up}assets/img/icon.svg" type="image/svg+xml">
</head>
"""


def topbar(depth, current, go=0):
    up = "../" * depth
    items = [("go1.html", "Go 1 Foundations", "l1"), ("go2.html", "Go 2 Build", "l2"), ("go3.html", "Go 3 Frontier", "l3"), ("game.html", "Game", ""),
             ("questions.html", "Questions", ""), ("stories.html", "Memory stories", ""), ("books.html", "Books map", ""), ("study-guide/index.html", "Study guide", "")]
    nav = "".join(f'<a href="{up}{h}"{f" class={c}" if c else ""}{" aria-current=page" if h == current else ""}>{t}</a>' for h, t, c in items)
    return f"""<body{f' data-go="{go}"' if go else ""}>
<a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="wrap">
<a class="brand" href="{up}index.html">{GLYPH}{SITE}</a>
<nav class="nav" aria-label="Main">{nav}<button class="iconbtn" id="theme" type="button" aria-label="Switch between light and dark theme">Light / dark</button></nav>
</div></header>
"""


def foot(depth):
    up = "../" * depth
    return f"""<footer class="site"><div class="wrap">An open course on agentic AI, taught in three goes. It follows the subject matter of five books (see the books map) in its own words and does not reproduce them. Explorers use small exact calculations with illustrative numbers; they teach the ideas and are not measurements of any product. Statements about the state of the field are as of {ASOF} and will age. Independent teaching material by Syed Masiur Rahman (KFUPM).</div></footer>
<script src="{up}assets/js/site.js?v={VER}"></script>
</body></html>"""


def write(path, s):
    p = os.path.join(ROOT, path); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(s)


def bloom(b): return f'<span class="bloom b-{b}">{b}</span>'


def module_list(mods, depth=0):
    up = "../" * depth
    return '<ol class="route">' + "".join(
        f'<li><a href="{up}modules/{m["slug"]}.html"><span class="num">{m["id"]}</span><span><span class="t">{esc(m["title"])}</span>'
        f'<span class="d">{esc(m["summary"])}</span></span><span class="meta">{m["minutes"]} min<br>Theme {m["k"]}: {esc(m["theme"])}</span></a></li>' for m in mods) + "</ol>"


# ---------------------------------------------------------------- figures
def flow_svg(flow, mid):
    labels, loop, caption = flow[:3]; hot = flow[3] if len(flow) > 3 else -1
    n = len(labels); bw, bh, gap = 150, 54, 30; W = n * bw + (n - 1) * gap + 20; H = 150 if loop else 90
    o = [f'<svg class="flow" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(caption)}">']
    for i, t in enumerate(labels):
        x = 10 + i * (bw + gap)
        o.append(f'<rect x="{x}" y="18" width="{bw}" height="{bh}" rx="8"{" class=hot" if i == hot else ""}/><text x="{x + bw / 2}" y="45">{esc(t)}</text>')
        if i < n - 1:
            x2 = x + bw
            o.append(f'<line x1="{x2 + 3}" y1="45" x2="{x2 + gap - 9}" y2="45"/><path class="ah" d="M{x2 + gap - 2},45 l-9,-5 v10 z"/>')
    if loop:
        xa = 10 + (n - 1) * (bw + gap) + bw / 2; xb = 10 + bw + gap + bw / 2
        o.append(f'<path d="M{xa},72 V120 H{xb} V82"/><path class="ah" d="M{xb},74 l-5,9 h10 z"/><text x="{(xa + xb) / 2}" y="136">repeat until done</text>')
    return "".join(o) + f'</svg><p class="small muted">{esc(caption)}</p>'


def explorer_html(m):
    w = m["widget"]; wid = "wx" + m["id"].replace(".", "")
    ctr = "".join(f'<div class="ctrl"><label for="{wid}-{s[0]}">{esc(s[1])}<output id="{wid}-{s[0]}-o">{s[5]}</output></label>'
                  f'<input type="range" id="{wid}-{s[0]}" min="{s[2]}" max="{s[3]}" step="{s[4]}" value="{s[5]}"></div>' for s in w["sliders"])
    outs = "".join(f'<div data-out="{esc(o[0])}"><b>–</b><span>{esc(o[0])}</span></div>' for o in w["outs"])
    hgt = 26 + 34 * len(w["chart"][1]) if w["chart"][0] == "bars" else 220
    return (f'<div class="console explorer" id="{wid}"><script type="application/json">{json.dumps(w)}</script><h3>{esc(w["title"])}</h3>'
            f'<p class="predict"><b>Predict first.</b> {esc(w["predict"])}</p>{ctr}<div class="readout" aria-live="polite">{outs}</div>'
            f'<svg class="wx-chart" viewBox="0 0 680 {hgt}" role="img" aria-label="Chart for: {esc(w["title"])}"></svg>'
            f'<div class="btnrow"><button class="btn wx-play" type="button">Play the sweep</button><button class="btn quiet wx-reset" type="button">Reset to the worked example</button></div>'
            f'<p class="note">Computed in your browser from the formulas in this module. The numbers are illustrative, not measurements of a product. At the starting settings the readout equals the worked example.</p></div>')


def shuffled(opts, key):
    r = random.Random(int(hashlib.md5(key.encode()).hexdigest(), 16)); o = list(opts); r.shuffle(o); return o


# ---------------------------------------------------------------- module page
def module_page(m, prev, nxt):
    up = "../"
    parts = [("why", "Why it matters"), ("picture", "Everyday picture"), ("build", "Build it up"), ("worked", "Worked example"), ("real", "Real example"),
             ("see", "See it"), ("breaks", "Where the picture breaks"), ("try", "Try it"), ("check", "Check yourself"), ("remember", "Remember it"), ("read", "Reading list")]
    outline = "".join(f'<li><a href="#{a}">{t}</a></li>' for i, (a, t) in enumerate(parts))
    objs = "".join(f"<li>{bloom(b)}{esc(t)}</li>" for b, t in m["obj"])
    deep = ""
    if m["deepens"]:
        d = BYID[m["deepens"]]; deep = f'<p class="small">This module deepens <a href="{d["slug"]}.html">{d["id"]} {esc(d["title"])}</a>. If that one feels shaky, reread it first; that is normal and it is how the three goes are meant to work.</p>'
    rhtml, rlabel, rsrc = m["real"]
    src = "; ".join(f'<a href="{u}">{esc(t)}</a>' for t, u in rsrc)
    quiz = ""
    for i, q in enumerate(m["quiz"]):
        ob = "".join(f'<button class="opt" type="button" data-ok="{int(ok)}" data-why="{esc(why)}">{esc(t)}</button>' for t, why, ok in shuffled(q["opts"], m["id"] + str(i)))
        quiz += f'<div class="q"><p>{bloom(q["bloom"])}{i + 1}. {esc(q["q"])}</p><div class="opts">{ob}</div><div class="fb" aria-live="polite"></div></div>'
    opens = "".join(f'<details class="ans"><summary>{bloom(o["bloom"])}{esc(o["q"])}</summary><p><b>Model answer.</b> {esc(o["model"])}</p><p><b>A good answer contains:</b></p><ul>'
                    + "".join(f"<li>{esc(r)}</li>" for r in o["rubric"]) + "</ul><p class=\"small muted\">Other good answers exist. Judge yours against the rubric, not against the wording.</p></details>" for o in m["open"])
    strip = "".join(f'<a href="{BYID[f"{g}.{m["k"]}"]["slug"]}.html"{" class=here" if g == m["go"] else ""}><span>Go {g}: {GO[g][0]}</span>{esc(BYID[f"{g}.{m["k"]}"]["title"])}</a>' for g in (1, 2, 3))
    ctitle, csrc, cexp = m["code"]
    reads = "".join(f'<li><a href="{r["url"]}">{esc(r["title"])}</a>. {esc(r["why"])}</li>' for r in m["reads"])
    pager = '<nav class="pager" aria-label="Modules">' + (f'<a href="{prev["slug"]}.html"><span class="dir">Previous</span>{prev["id"]} {esc(prev["title"])}</a>' if prev else "<span></span>") + \
            (f'<a href="{nxt["slug"]}.html" style="text-align:right"><span class="dir">Next</span>{nxt["id"]} {esc(nxt["title"])}</a>' if nxt else "") + "</nav>"
    H = lambda i, t: f'<h2><i>{i}</i>{t}</h2>'
    body = f"""<main id="main" class="wrap">
<p class="crumbs"><a href="{up}index.html">Home</a> / <a href="{up}go{m["go"]}.html">Go {m["go"]}: {GO[m["go"]][0]}</a> / Module {m["id"]}</p>
<div class="mhead"><div class="shield"><small>Module</small>{m["id"]}</div>
<p class="meta">Theme {m["k"]} of 8: {esc(m["theme"])}. About {m["minutes"]} minutes.</p>
<h1>{esc(m["title"])}</h1><p class="summary">{esc(m["summary"])}</p></div>
<div class="mlayout"><aside class="outline" aria-label="In this module"><ol>{outline}</ol></aside><div class="mmain">
<section><h3 style="margin-top:0">After this module you can</h3><ul class="outcomes">{objs}</ul>{deep}</section>
<section id="why">{H(1, "Why it matters")}<p>{m["why"]}</p></section>
<section id="picture">{H(2, "Everyday picture")}<div class="picture"><p>{m["picture"]}</p></div></section>
<section id="build">{H(3, "Build it up")}<ol class="steps">{"".join(f"<li>{s}</li>" for s in m["build"])}</ol></section>
<section id="worked">{H(4, "Worked example")}<div class="sheet">{m["worked"]}</div></section>
<section id="real">{H(5, "Real example")}<div class="plate"><p>{rhtml}</p></div><p class="src">{esc(rlabel)} Source: {src}.</p></section>
<section id="see">{H(6, "See it")}{flow_svg(m["flow"], m["id"])}{explorer_html(m)}</section>
<section id="breaks">{H(7, "Where the picture breaks")}<div class="hazard">{m["breaks"]}</div></section>
<section id="try">{H(8, "Try it")}<p>{cexp}</p><div class="codeblock"><div class="codehead"><b>{esc(ctitle)}</b><span class="small">Python, standard library only. Also in <code>labs/</code>.</span></div><pre><code>{esc(csrc)}</code></pre>
<div class="code-out"><p>Output when run, captured when the site was built</p><pre>{esc(m["code_out"])}</pre></div></div>
<p class="small" style="margin-top:14px">Change one number, predict the new output, then run it. A wrong prediction is the useful kind: it shows you exactly which step to reread.</p></section>
<section id="check">{H(9, "Check yourself")}<div class="quiz">{quiz}</div>
<h3>Open questions</h3><p class="small">Write your answer first, then open the model answer.</p>{opens}
<h3>Teach it back</h3><div class="teach"><p><b>{esc(m["teach"][0])}</b></p><p class="small">Signs of a gap to listen for: {esc(m["teach"][1])}</p></div>
<h3>Worked problem</h3><p>{m["problem"][0]}</p><details class="ans"><summary>Full solution</summary>{m["problem"][1]}</details></section>
<section id="remember">{H(10, "Remember it")}<div class="postcard"><p>{m["hook"]}</p></div>
<p>You meet this theme once in each go:</p><div class="strip">{strip}</div>
<p class="small">The full chained story for this go is on the <a href="{up}stories.html#go{m["go"]}">memory stories</a> page. Recall it from memory after 1 day, 3 days, 1 week and 1 month.</p></section>
<section id="read">{H(11, "Reading list")}<ul>{reads}</ul><p class="small muted">Book chapters for this theme are on the <a href="{up}books.html">books map</a>. Check identifiers against the originals before citing.</p></section>
{pager}</div></div></main>
"""
    write(f"modules/{m['slug']}.html", head(f"{m['id']} {m['title']} | {SITE}", m["summary"], 1) + topbar(1, "", m["go"]) + body + foot(1))


# ---------------------------------------------------------------- other pages
def bloom_table():
    cnt = collections.Counter()
    for m in MODS:
        for q in m["quiz"] + m["open"]: cnt[(m["go"], q["bloom"])] += 1
        cnt[(m["go"], "Understand")] += 1   # teach-back prompt
        cnt[(m["go"], "Apply")] += 1        # worked problem
    rows = "".join(f"<tr><th>Go {g}</th>" + "".join(f"<td>{cnt[(g, b)]}</td>" for b in BLOOM) + f"<td>{sum(cnt[(g, b)] for b in BLOOM)}</td></tr>" for g in (1, 2, 3))
    md = "| Go | " + " | ".join(BLOOM) + " | Total |\n|---|" + "---|" * 7 + "\n" + "".join(f"| {g} | " + " | ".join(str(cnt[(g, b)]) for b in BLOOM) + f" | {sum(cnt[(g, b)] for b in BLOOM)} |\n" for g in (1, 2, 3))
    return '<table class="tbl"><tr><th></th>' + "".join(f"<th>{b}</th>" for b in BLOOM) + f"<th>Total</th></tr>{rows}</table>", md, cnt


def bank_rows():
    for m in MODS:
        for q in m["quiz"]:
            right = next(o for o in q["opts"] if o[2])
            yield (m["id"], m["go"], q["bloom"], "multiple choice", q["q"], right[0], right[1] + " Wrong options: " + " ".join(f"'{o[0]}': {o[1]}" for o in q["opts"] if not o[2]))
        for o in m["open"]: yield (m["id"], m["go"], o["bloom"], "open-ended", o["q"], o["model"], "A good answer contains: " + "; ".join(o["rubric"]))
        yield (m["id"], m["go"], "Understand", "teach-back", m["teach"][0], "Any four-sentence explanation a twelve-year-old follows.", "Signs of a gap: " + m["teach"][1])
        yield (m["id"], m["go"], "Apply", "worked problem", strip_tags(m["problem"][0]), strip_tags(m["problem"][1]), "Full solution with every step.")


def strip_tags(s):
    import re
    return html.unescape(re.sub(r"<[^>]+>", " ", s)).replace("  ", " ").strip()


def build():
    validate()
    # icon
    write("assets/img/icon.svg", '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#14283a"/><circle cx="32" cy="32" r="17" fill="none" stroke="#f0b44c" stroke-width="4" stroke-dasharray="80 27"/><path d="M47 20l4 9-10-1z" fill="#f0b44c"/><circle cx="32" cy="32" r="6" fill="#fff"/></svg>')
    write(".nojekyll", "")
    for i, m in enumerate(MODS): module_page(m, MODS[i - 1] if i else None, MODS[i + 1] if i + 1 < len(MODS) else None)
    btab, bmd, _ = bloom_table()
    # ---- go pages
    for g in (1, 2, 3):
        mods = [m for m in MODS if m["go"] == g]
        body = f"""<main id="main"><div class="page-head"><div class="wrap"><p class="crumbs" style="margin-top:0"><a href="index.html">Home</a> / Go {g}</p><h1>Go {g}: {GO[g][0]}</h1>
<p>{GO[g][1]} The questions here mostly ask you to {GO[g][2].lower().replace(", ", " and ")}. {"Start here. This go is a complete small course: all eight themes, briefly." if g == 1 else f"Each module deepens the module with the same number in Go {g - 1}."}</p></div></div>
<div class="wrap">{module_list(mods)}<p class="small ui"><a href="stories.html#go{g}">Memory story for this go</a> | <a href="game.html">Play level {g} of the game</a></p></div></main>"""
        write(f"go{g}.html", head(f"Go {g}: {GO[g][0]} | {SITE}", GO[g][1]) + topbar(0, f"go{g}.html", g) + body + foot(0))
    # ---- index
    grid = "".join(f'<tr><th>{k + 1}. {esc(t)}</th>' + "".join(f'<td><a href="modules/{BYID[f"{g}.{k + 1}"]["slug"]}.html">{esc(BYID[f"{g}.{k + 1}"]["title"])}</a></td>' for g in (1, 2, 3)) + "</tr>" for k, t in enumerate(THEMES))
    rm = ['<svg class="routemap" viewBox="0 0 1230 330" role="img" aria-label="Route map: three lines for the three goes, each stopping at the same eight themes."><title>Route map of the 24 modules</title>']
    for k, t in enumerate(THEMES):
        x = 230 + k * 120
        rm.append(f'<line class="tie" x1="{x}" y1="120" x2="{x}" y2="290"/><text class="th" transform="translate({x - 6},104) rotate(-32)">{esc(t)}</text>')
    for g in (1, 2, 3):
        y = 60 + g * 70
        rm.append(f'<path class="ln ln{g}" d="M150,{y} H1100"/><text class="gl" x="10" y="{y + 5}">Go {g} {GO[g][0].split()[0]}</text>')
        for k in range(8):
            m = BYID[f"{g}.{k + 1}"]; x = 230 + k * 120
            rm.append(f'<a class="st" href="modules/{m["slug"]}.html" aria-label="Module {m["id"]}: {esc(m["title"])}"><title>{m["id"]} {esc(m["title"])}</title><circle cx="{x}" cy="{y}" r="17"/><text x="{x}" y="{y + 1}">{m["id"]}</text></a>')
    rm = "".join(rm) + "</svg>"
    demo = """<div class="console loop" id="loopdemo"><h3>One run of the agent loop</h3>
<svg viewBox="0 0 400 300" role="img" aria-label="A roundabout with three stops: decide, act and observe. A marker moves round it as the agent works."><circle class="road" cx="200" cy="150" r="100"/><circle class="dash" cx="200" cy="150" r="100"/>
<text class="goal" x="200" y="146">Goal: why is</text><text class="goal" x="200" y="164">Highway 40 slow?</text>
<g class="stop" data-i="0"><circle cx="200" cy="50" r="34"/><text x="200" y="51">Decide</text></g><g class="stop" data-i="1"><circle cx="287" cy="200" r="34"/><text x="287" y="201">Act</text></g><g class="stop" data-i="2"><circle cx="113" cy="200" r="34"/><text x="113" y="201">Observe</text></g>
<circle class="car" cx="200" cy="96" r="8"/></svg>
<p class="log" aria-live="polite">Press the button. Each press moves the agent one stop round the loop.</p>
<div class="readout"><div><b id="ld-step">0</b><span>times round the loop</span></div><div><b id="ld-read">0</b><span>tokens read this time</span></div><div><b id="ld-total">0</b><span>tokens read in total</span></div></div>
<div class="btnrow"><button class="btn" type="button" id="ld-next">Move one stop</button><button class="btn quiet" type="button" id="ld-reset">Start again</button></div></div>"""
    body = f"""<main id="main"><div class="hero"><div class="wrap"><div><h1>Agentic AI in three goes</h1>
<p class="lede">An AI agent is a language model that works in a loop. It decides, uses a tool, reads the result and decides again until the job is done. Try one on the right, then learn the whole subject three times over, each time deeper, with a traffic control room as the running example.</p>
<div class="cta"><a class="btn" href="modules/{MODS[0]["slug"]}.html">Start module 1.1</a><a class="btn quiet" href="game.html">Play the pattern game</a></div></div>{demo}</div></div>
<div class="band"><div class="wrap"><h2>The route: eight themes, three lines</h2><p class="prose">Each line is one go through the subject. All three stop at the same eight themes, so every idea is met three times: in plain words, then with sums and code, then at the research edge. Choose any stop.</p>
<div class="tscroll">{rm}</div>
<details class="ans" style="max-width:none"><summary>The same map as a table</summary><div class="tscroll"><table class="themegrid"><tr><th>Theme</th><th>Go 1 Foundations</th><th>Go 2 Build and implement</th><th>Go 3 Research frontier</th></tr>{grid}</table></div></details></div></div>
<div class="band"><div class="wrap two"><div><h2>Why three goes</h2></div><div class="prose"><p>The order follows Ibn Khaldun's advice to teach a subject in graded passes, so that nothing hard arrives before its foundation. The wording follows Feynman's test: an idea that cannot be said simply is not yet understood. The questions climb Bloom's ladder from recalling to creating, so you are tested on more than memory.</p>
<p>Go 1 is a complete small course. If you only have a weekend, do Go 1.</p></div></div></div>
<div class="band"><div class="wrap"><h2>Inside every module</h2><div class="triad"><div><h3>Explain</h3><p>Why it matters, an everyday picture, a step-by-step build-up, a worked example with real numbers and a sourced real example.</p></div>
<div><h3>See and try</h3><p>A diagram, an explorer whose dials you move after predicting, the place where the picture breaks, and Python that runs offline.</p></div>
<div><h3>Check and keep</h3><p>Five quiz questions where every option explains itself, three open questions with rubrics, a teach-back prompt, a worked problem and a memory hook.</p></div></div></div></div>
<div class="band"><div class="wrap two"><div><h2>Questions by Bloom level</h2><p class="small">Quiz items, open questions, one teach-back prompt and one worked problem per module. All are in the <a href="questions.html">question bank</a>.</p></div><div class="tscroll">{btab}</div></div></div>
<div class="band" style="border:0"><div class="wrap two"><div><h2>The books behind the course</h2></div><p class="prose">The course covers the subject matter of five books on agentic AI, by Grootendorst and Alammar, Gullí, Noring, Biswas and Talukdar, and Liu. It teaches in its own words and sends you to the books for depth. The <a href="books.html">books map</a> shows which chapters go with which theme.</p></div></div></main>"""
    write("index.html", head(SITE, "An open interactive course on agentic AI and AI agents, taught in three goes from foundations to research, with transport and energy examples.") + topbar(0, "index.html") + body + foot(0))
    # ---- game
    rounds = [dict(l=l, s=s, o=o, why=why) for l, s, o, why in extras.GAME]
    body = f"""<main id="main" class="wrap"><div class="page-head" style="border:0;padding-bottom:10px"><h1>Pick the pattern</h1>
<p>The skill of agent design is matching a task to the simplest pattern that does the job. Each round shows a task from a traffic control room or an energy desk. Choose the pattern in 45 seconds. Every answer tells you why. Keys 1 to 4 choose an option.</p></div>
<div class="console game" id="game"><script type="application/json" id="game-data">{json.dumps(rounds)}</script>
<div class="btnrow"><button class="btn" type="button" data-level="1">Level 1: name it</button><button class="btn" type="button" data-level="2">Level 2: apply it</button><button class="btn" type="button" data-level="3">Level 3: judge it</button></div>
<div class="readout"><div><b id="g-level">0</b><span>level (1 recall, 2 apply, 3 judge)</span></div><div><b id="g-round">0</b><span>round</span></div><div><b id="g-score">0</b><span>score</span></div><div><b id="g-streak">0</b><span>streak</span></div><div><b id="g-best">0</b><span>best score in this browser</span></div></div>
<div class="timer" aria-hidden="true"><i></i></div><p class="vms scn" aria-live="polite">Choose a level to start.</p><div class="opts"></div><p class="fb" aria-live="polite"></p>
<button class="btn" type="button" id="g-next" hidden>Next round</button></div>
<p class="small muted" style="margin-top:14px">Level 1 follows Go 1, level 2 follows Go 2 and level 3 follows Go 3. The best score is kept in this browser only, and the game works without it.</p></main>"""
    write("game.html", head(f"Pick the pattern | {SITE}", "A one-minute-per-round game: match a task to the right agentic pattern.") + topbar(0, "game.html") + body + foot(0))
    # ---- stories
    st = ""
    for g in (1, 2, 3):
        place, links = extras.STORIES[g]
        steps = "".join(f'<div class="story-step"><span class="term">{esc(term)}</span>{esc(img)}</div>' for i, (term, img) in enumerate(links))
        st += f"""<section class="story" id="go{g}"><h2>Go {g}: {esc(place)}</h2><div class="btnrow"><button class="btn st-next" type="button">Next picture</button><button class="btn quiet st-all" type="button">Show all</button><button class="btn quiet st-restart" type="button">Start again</button><button class="btn quiet st-recall" type="button" aria-pressed="false">Recall mode: hide the terms</button></div><div class="frames">{steps}</div></section>"""
    body = f"""<main id="main" class="wrap"><div class="page-head" style="border:0"><h1>Memory stories</h1><p>One deliberately absurd chained story per go, after Harry Lorayne's link method. Each picture stands for one module's key term and leads to the next. Use these only after you have studied the modules: they hold ideas in order, they do not explain them. Play it through twice, then switch to recall mode and say each term before you look.</p></div>{st}</main>"""
    write("stories.html", head(f"Memory stories | {SITE}", "Three chained memory stories, one per go.") + topbar(0, "stories.html") + body + foot(0))
    # ---- questions
    rows = list(bank_rows())
    with open(os.path.join(ROOT, "downloads", "question-bank.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["module", "go", "bloom", "type", "question", "answer", "explanation"]); w.writerows(rows)
    qh = "".join(f'<div class="qbrow" data-go="{r[1]}" data-bloom="{r[2]}" data-type="{r[3]}"><p>{bloom(r[2])}<span class="pill">{r[0]}</span><span class="pill">{r[3]}</span><br><b>{esc(r[4])}</b></p><details class="ans"><summary>Answer</summary><p>{esc(r[5])}</p><p class="small">{esc(r[6])}</p></details></div>' for r in rows)
    sel = lambda id, lab, vals: f'<label class="small">{lab} <select id="{id}"><option value="">all</option>' + "".join(f'<option value="{v}">{v}</option>' for v in vals) + "</select></label>"
    body = f"""<main id="main" class="wrap"><div class="page-head" style="border:0"><h1>Question bank</h1><p>{len(rows)} questions, every one with an answer. Filter by go, Bloom level or type. <a href="downloads/question-bank.csv">Download as CSV</a>.</p></div>
{btab}<div class="filters">{sel("f-go", "Go", [1, 2, 3])}{sel("f-bloom", "Bloom level", BLOOM)}{sel("f-type", "Type", ["multiple choice", "open-ended", "teach-back", "worked problem"])}<span class="small muted" id="qb-count" aria-live="polite"></span></div><div id="qb">{qh}</div></main>"""
    write("questions.html", head(f"Question bank | {SITE}", "All course questions with answers, tagged by Bloom level.") + topbar(0, "questions.html") + body + foot(0))
    # ---- books map
    bh = "".join(f"<tr><th>{k + 1}. {esc(THEMES[k])}</th>" + "".join(f"<td>{esc(c)}</td>" for c in row) + "</tr>" for k, row in enumerate(extras.BOOKMAP))
    bl = "".join(f'<li><b>{esc(t)}</b>, {esc(a)}. {esc(n)} <a href="{u}">Publisher or contents page</a>.</li>' for t, a, n, u in extras.BOOKS)
    body = f"""<main id="main" class="wrap"><div class="page-head" style="border:0"><h1>Books map</h1><p>Which chapters of the five books go with which theme. Chapter titles come from the publishers' public contents pages as of {ASOF}; the course itself is written in its own words. Read a theme's three modules first, then the chapters.</p></div>
<ul class="prose">{bl}</ul><div class="tscroll"><table class="themegrid"><tr><th>Theme</th>{"".join(f"<th>{esc(b[0].split(':')[0])}</th>" for b in extras.BOOKS)}</tr>{bh}</table></div>
<p class="small muted">Gullí's 21 patterns are placed where the course teaches them. Liu's contents page was not publicly available when this map was made, so that column is a best match from the book's subtitle and should be checked against your copy.</p></main>"""
    write("books.html", head(f"Books map | {SITE}", "Chapters of five agentic AI books mapped to the course themes.") + topbar(0, "books.html") + body + foot(0))
    # ---- study guide
    md = study_guide(bmd)
    write("study-guide/Agentic-AI-Study-Guide.md", md)
    body = f"""<main id="main" class="wrap prose"><div class="page-head" style="border:0"><h1>Study guide</h1><p>A companion for learning away from the screen: three passes that mirror the three goes, a full hand-worked run of the agent loop, the memory stories, teach-back prompts, a review schedule and all answers at the end.</p></div>
<p><a class="btn" href="Agentic-AI-Study-Guide.md" download>Download the study guide (Markdown, {len(md) // 1000} kB)</a> <a class="btn quiet" href="../downloads/question-bank.csv" download>Question bank (CSV)</a></p>
<h2>How to use it</h2><ol><li><b>Pass 1, the map.</b> Read the one-page map. Say each theme in one sentence without looking.</li><li><b>Pass 2, the concepts.</b> For each concept: read the picture, cover the worked steps and redo them on paper, answer the check question.</li><li><b>Pass 3, the hard corners.</b> Read each limit and dispute. Write one paragraph on where you stand and why.</li><li><b>Review.</b> Recall from memory after 1 day, 3 days, 1 week and 1 month. Use the memory stories to keep the order.</li></ol></main>"""
    write("study-guide/index.html", head(f"Study guide | {SITE}", "Downloadable study guide for the course.", 1) + topbar(1, "study-guide/index.html") + body + foot(1))
    print("built", len(MODS), "module pages,", len(rows), "questions,", len(rounds), "game rounds")
    print(bmd)


def study_guide(bmd):
    o = [f"# Agentic AI in three goes: study guide\n\nA companion to the course site. Status of the field as of {ASOF}; it will age.\n",
         "## How to use this guide\n\nThree passes, like the course. Recall from memory after **1 day, 3 days, 1 week and 1 month**. Answers are at the end.\n",
         "## Pass 1: the one-page map\n\n| Theme | Go 1 in one line |\n|---|---|\n" + "".join(f"| {k + 1}. {t} | {BYID[f'1.{k + 1}']['summary']} |\n" for k, t in enumerate(THEMES)),
         "\n## The central procedure, worked by hand: one run of the agent loop\n\n" + extras.CENTRAL]
    answers = []
    for g, name in ((1, "Pass 2a: the concepts (Go 1)"), (2, "Pass 2b: build and implement (Go 2)"), (3, "Pass 3: the hard corners (Go 3)")):
        o.append(f"\n## {name}\n")
        for m in (x for x in MODS if x["go"] == g):
            q = m["quiz"][0]; right = next(x for x in q["opts"] if x[2])
            o.append(f"\n### {m['id']} {m['title']}\n\n**Everyday picture.** {strip_tags(m['picture'])}\n\n**Build-up.**\n" + "".join(f"{i + 1}. {strip_tags(s)}\n" for i, s in enumerate(m["build"]))
                     + f"\n**Worked steps.** {strip_tags(m['worked'])}\n\n**Where it breaks.** {strip_tags(m['breaks'])}\n\n**Memory hook.** {strip_tags(m['hook'])}\n\n**Check ({q['bloom']}).** {q['q']}\n\n**Teach it back.** {m['teach'][0]}\n\n**Problem.** {strip_tags(m['problem'][0])}\n")
            answers.append(f"- **{m['id']}** Check: {right[0]} ({right[1]}) Problem: {strip_tags(m['problem'][1])}\n")
    o.append("\n## Memory stories\n")
    for g in (1, 2, 3):
        place, links = extras.STORIES[g]
        o.append(f"\n**Go {g}: {place}.** " + " ".join(f"({i + 1}) *{t}*: {img}" for i, (t, img) in enumerate(links)) + "\n")
    o.append("\n## Review schedule\n\n| When | What to do |\n|---|---|\n| After 1 day | Redraw the agent loop and the eight themes from memory |\n| After 3 days | Redo three worked problems without looking |\n| After 1 week | Play each memory story in recall mode; answer one open question per theme |\n| After 1 month | Teach one theme aloud to someone, then reread only what you could not explain |\n")
    o.append("\n## Questions by Bloom level\n\n" + bmd)
    o.append("\n## Answers\n\n" + "".join(answers))
    return "".join(o)


if __name__ == "__main__":
    build()
