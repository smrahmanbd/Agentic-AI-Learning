"""Small helpers to write module content compactly. One module = one call to mod()."""
import re

THEMES = ["What an agent is", "The model as engine", "Tools and protocols", "Memory and knowledge",
          "Control patterns", "Multi-agent systems", "Trust and evaluation", "Production and value"]
BLOOM = ["Remember", "Understand", "Apply", "Analyze", "Evaluate", "Create"]
ARX = "https://arxiv.org/abs/"


def slugify(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


def W(title, predict, sliders, outs, chart, expect, sweep=None):
    """Explorer spec.
    sliders: (id, label, min, max, step, start)   outs: (label, js expression, digits)
    chart: ("bars", [(label, expr)], max expr) or ("curve", slider id, y expr, y max, y label)
    expect: {out label: value at the start settings}; checked at build time against the worked example."""
    return dict(title=title, predict=predict, sliders=sliders, outs=outs, chart=chart, expect=expect, sweep=sweep or sliders[0][0])


def Q(bloom, q, right, why, w1, y1, w2, y2):
    """Multiple choice: one right option and two misconceptions, each with its own explanation."""
    assert bloom in BLOOM, bloom
    return dict(bloom=bloom, q=q, opts=[(right, why, True), (w1, y1, False), (w2, y2, False)])


def O(bloom, q, model, rubric):
    """Open-ended question with a model answer and a rubric (list of things a good answer contains)."""
    assert bloom in ("Analyze", "Evaluate", "Create"), bloom
    return dict(bloom=bloom, q=q, model=model, rubric=rubric)


def R(title, url, why):
    return dict(title=title, url=url, why=why)


def mod(id, title, minutes, summary, obj, why, picture, build, worked, real, flow, widget, breaks, code, quiz, open, teach, problem, hook, reads, checks=()):
    go, k = (int(x) for x in id.split("."))
    assert len(quiz) == 5 and len(open) == 3, id
    assert len({q["bloom"] for q in quiz}) >= 3, (id, "quiz must span three Bloom levels")
    assert [o["bloom"] for o in open] == ["Analyze", "Evaluate", "Create"], id
    for b, _ in obj: assert b in BLOOM, (id, b)
    return dict(id=id, go=go, k=k, theme=THEMES[k - 1], slug=slugify(title), title=title, minutes=minutes, summary=summary, obj=obj, why=why,
                picture=picture, build=build, worked=worked, real=real, flow=flow, widget=widget, breaks=breaks, code=code, quiz=quiz,
                open=open, teach=teach, problem=problem, hook=hook, reads=reads, checks=list(checks),
                deepens=None if go == 1 else f"{go - 1}.{k}")
