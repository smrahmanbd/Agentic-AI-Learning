/* Agentic AI in three goes: theme, quizzes, explorers, game, memory stories, question bank. Plain JS, no libraries. */
(function () {
  "use strict";
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  const NS = "http://www.w3.org/2000/svg";
  const reduce = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  const el = (tag, attrs = {}, text) => { const e = document.createElement(tag); for (const k in attrs) e.setAttribute(k, attrs[k]); if (text != null) e.textContent = text; return e; };
  const sv = (tag, attrs, parent, text) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); if (text != null) e.textContent = text; if (parent) parent.append(e); return e; };
  const store = { get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }, set(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* storage blocked: carry on without it */ } } };
  const fmt = (v, d) => Number(v).toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d });

  // ---------------- theme ----------------
  const saved = store.get("agentic-theme"); if (saved) document.documentElement.dataset.theme = saved;
  const tb = $("#theme");
  if (tb) tb.addEventListener("click", () => {
    const cur = document.documentElement.dataset.theme || (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
    const nx = cur === "dark" ? "light" : "dark"; document.documentElement.dataset.theme = nx; store.set("agentic-theme", nx);
  });

  // ---------------- quizzes: every option explains itself ----------------
  $$(".quiz .q").forEach((q) => {
    const fb = $(".fb", q);
    $$(".opt", q).forEach((b) => b.addEventListener("click", () => {
      const ok = b.dataset.ok === "1";
      b.classList.add(ok ? "right" : "wrong");
      fb.textContent = (ok ? "Right. " : "Not quite. ") + b.dataset.why;
      if (ok) $$(".opt", q).forEach((o) => (o.disabled = true));
    }));
  });

  // ---------------- explorers: sliders -> computed readouts and a chart ----------------
  // The same expressions are evaluated at build time (build.py) and compared with each module's worked example.
  function compile(expr, ids) { return new Function(...ids, "return (" + expr + ");"); }
  function explorer(host) {
    const spec = JSON.parse($("script", host).textContent);
    const ids = spec.sliders.map((s) => s[0]);
    const vals = () => ids.map((id) => Number($("#" + host.id + "-" + id).value));
    const outs = spec.outs.map((o) => ({ label: o[0], fn: compile(o[1], ids), d: o[2], node: $('[data-out="' + o[0] + '"] b', host) }));
    const svg = $("svg.wx-chart", host);
    let draw;
    if (spec.chart[0] === "bars") {
      const bars = spec.chart[1].map((b, i) => ({ fn: compile(b[1], ids), rect: sv("rect", { x: 190, y: 14 + i * 34, height: 22, width: 0, class: "bar b" + (i % 4) }, svg), lab: sv("text", { x: 196, y: 30 + i * 34 }, svg) }));
      spec.chart[1].forEach((b, i) => sv("text", { x: 184, y: 30 + i * 34, "text-anchor": "end" }, svg, b[0]));
      const mx = compile(spec.chart[2], ids);
      draw = (v) => { const m = mx(...v) || 1; bars.forEach((b) => { const y = b.fn(...v), w = Math.max(0, Math.min(1, y / m)) * 430; b.rect.setAttribute("width", w); b.lab.setAttribute("x", 196 + w); b.lab.textContent = fmt(y, Math.abs(y) < 10 && y % 1 ? 2 : 0); }); };
    } else {
      const [, xid, yexpr, ymax, ylabel] = spec.chart; const xi = ids.indexOf(xid), s = spec.sliders[xi], f = compile(yexpr, ids);
      const X = (x) => 60 + (x - s[2]) / (s[3] - s[2]) * 560, Y = (y) => 190 - Math.max(0, Math.min(1, y / ymax)) * 170;
      sv("line", { x1: 60, y1: 190, x2: 620, y2: 190, class: "axis" }, svg); sv("line", { x1: 60, y1: 20, x2: 60, y2: 190, class: "axis" }, svg);
      sv("text", { x: 60, y: 210 }, svg, String(s[2])); sv("text", { x: 620, y: 210, "text-anchor": "end" }, svg, s[3] + "  (" + s[1] + ")");
      sv("text", { x: 54, y: 26, "text-anchor": "end" }, svg, String(ymax)); sv("text", { x: 66, y: 14 }, svg, ylabel);
      const path = sv("path", { class: "curve" }, svg), dot = sv("circle", { r: 7, class: "dot" }, svg);
      draw = (v) => { let d = ""; for (let i = 0; i <= 80; i++) { const x = s[2] + (s[3] - s[2]) * i / 80, w = v.slice(); w[xi] = x; d += (i ? "L" : "M") + X(x).toFixed(1) + "," + Y(f(...w)).toFixed(1); } path.setAttribute("d", d); dot.setAttribute("cx", X(v[xi])); dot.setAttribute("cy", Y(f(...v))); };
    }
    const update = () => { const v = vals(); ids.forEach((id, i) => ($("#" + host.id + "-" + id + "-o").textContent = fmt(v[i], String(spec.sliders[i][4]).includes(".") ? String(spec.sliders[i][4]).split(".")[1].length : 0))); outs.forEach((o) => (o.node.textContent = fmt(o.fn(...v), o.d))); draw(v); };
    ids.forEach((id) => $("#" + host.id + "-" + id).addEventListener("input", update));
    const play = $(".wx-play", host), sw = $("#" + host.id + "-" + spec.sweep), ss = spec.sliders[ids.indexOf(spec.sweep)];
    let timer = null;
    play.addEventListener("click", () => {            // sweep the main dial from its lowest to its highest value
      if (timer) { clearInterval(timer); timer = null; play.textContent = "Play the sweep"; return; }
      const n = Math.min(40, Math.round((ss[3] - ss[2]) / ss[4])); let i = 0; play.textContent = "Stop";
      const step = () => { sw.value = ss[2] + Math.round((ss[3] - ss[2]) / ss[4] * i / n) * ss[4]; update(); if (++i > n) { clearInterval(timer); timer = null; play.textContent = "Play the sweep"; } };
      step(); timer = setInterval(step, reduce ? 600 : 180);
    });
    $(".wx-reset", host).addEventListener("click", () => { spec.sliders.forEach((s) => ($("#" + host.id + "-" + s[0]).value = s[5])); update(); });
    update();
  }
  $$(".explorer").forEach(explorer);


  // ---------------- home page: one run of the agent loop on a roundabout ----------------
  const ld = $("#loopdemo");
  if (ld) {
    const RUN = [["look at the camera", "get_camera(Highway 40)", "stopped vehicle in lane 2"], ["check the incident log", "get_incidents(Highway 40)", "crash reported at 14:05"],
                 ["read the speed sensor", "get_sensor(Highway 40)", "mean speed 18 km/h"], ["there is enough evidence, so report"]];
    const POS = [[200, 96], [249, 178], [151, 178]], NAME = ["Decide", "Act", "Observe"];
    const car = $(".car", ld), log = $(".log", ld), stops = $$(".stop", ld), next = $("#ld-next");
    let p = -1, total = 0, done = false;
    const set = (id, v) => ($("#" + id).textContent = fmt(v, 0));
    function paint(i) { stops.forEach((s, k) => s.classList.toggle("on", k === i)); if (i >= 0) { car.setAttribute("cx", POS[i][0]); car.setAttribute("cy", POS[i][1]); } }
    function reset() { p = -1; total = 0; done = false; paint(-1); car.setAttribute("cx", 200); car.setAttribute("cy", 96); set("ld-step", 0); set("ld-read", 0); set("ld-total", 0); next.disabled = false; log.textContent = "Press the button. Each press moves the agent one stop round the loop."; }
    next.addEventListener("click", () => {
      if (done) return; p++;
      const round = Math.floor(p / 3), i = p % 3;
      paint(i);
      if (i === 0) { const read = 500 + 300 * round; total += read; set("ld-step", round + 1); set("ld-read", read); set("ld-total", total); }
      if (round === 3) { log.textContent = "Decide: " + RUN[3][0] + ". Done: crash in lane 2, traffic at 18 km/h. Four decisions, 3,800 tokens read."; done = true; next.disabled = true; return; }
      log.textContent = NAME[i] + ": " + RUN[round][i] + (i === 0 ? ". The model rereads everything so far before choosing." : i === 1 ? ". The program runs the tool; the model only asked for it." : ". The result is added to what the model reads next.");
    });
    $("#ld-reset").addEventListener("click", reset);
  }

  // ---------------- game: pick the pattern ----------------
  /* scoreRound decides how many points a correct answer earns. This is a teaching-design choice, and it is yours to tune:
     reward speed (drill fluency), reward streaks (drill consistency), or reward harder levels (push the learner upward).
     level: 1 to 3, secondsLeft: 0 to ROUND_SECONDS, streak: correct answers in a row including this one. */
  function scoreRound(level, secondsLeft, streak) {
    return 10 * level + Math.round(secondsLeft / 5) + Math.min(streak - 1, 5) * 2;
  }
  window.scoreRound = scoreRound;
  const g = $("#game");
  if (g) {
    const ALL = JSON.parse($("#game-data").textContent), SEC = 45;
    let level = 1, rounds = [], i = 0, score = 0, streak = 0, best = Number(store.get("agentic-game-best") || 0), left = SEC, tick = null, locked = false;
    const scn = $(".scn", g), opts = $(".opts", g), fb = $(".fb", g), bar = $(".timer i", g), nextB = $("#g-next"), rd = (k, v) => ($("#g-" + k).textContent = v);
    const shuffle = (a) => { a = a.slice(); for (let j = a.length - 1; j > 0; j--) { const k = Math.floor(Math.random() * (j + 1)); [a[j], a[k]] = [a[k], a[j]]; } return a; };
    const show = () => { rd("score", score); rd("streak", streak); rd("best", best); rd("round", Math.min(i + 1, rounds.length) + " / " + rounds.length); };
    function stop() { clearInterval(tick); tick = null; }
    function answer(btn, r) {
      if (locked) return; locked = true; stop();
      const ok = btn && btn.dataset.ok === "1";
      $$(".opt", opts).forEach((o) => { o.disabled = true; if (o.dataset.ok === "1") o.classList.add("right"); });
      if (ok) { streak++; score += scoreRound(level, left, streak); } else { streak = 0; if (btn) btn.classList.add("wrong"); }
      if (score > best) { best = score; store.set("agentic-game-best", String(best)); }
      fb.textContent = (ok ? "Right. " : btn ? "Not this time. " : "Time is up. ") + r.why;
      nextB.hidden = false; nextB.textContent = i + 1 < rounds.length ? "Next round" : "See result"; nextB.focus(); show();
    }
    function round() {
      if (i >= rounds.length) { scn.textContent = "Level " + level + " finished. Score " + score + ". " + (level < 3 ? "Try the next level, or replay to beat your streak." : "You have played the hardest level. Replay to beat your score."); opts.textContent = ""; fb.textContent = ""; nextB.hidden = true; bar.style.width = "0%"; return; }
      const r = rounds[i]; locked = false; left = SEC; fb.textContent = ""; nextB.hidden = true; scn.textContent = r.s; opts.textContent = "";
      shuffle(r.o.map((t, k) => [t, k === 0])).forEach(([t, ok], k) => { const b = el("button", { class: "opt", type: "button", "data-ok": ok ? "1" : "0" }, (k + 1) + ". " + t); b.addEventListener("click", () => answer(b, r)); opts.append(b); });
      bar.style.width = "100%"; stop(); tick = setInterval(() => { left--; bar.style.width = (left / SEC * 100) + "%"; if (left <= 0) answer(null, r); }, 1000); show();
    }
    function start(lv) { level = lv; rounds = shuffle(ALL.filter((r) => r.l === lv)); i = 0; score = 0; streak = 0; rd("level", lv); round(); }
    $$("[data-level]", g).forEach((b) => b.addEventListener("click", () => start(Number(b.dataset.level))));
    nextB.addEventListener("click", () => { i++; round(); });
    document.addEventListener("keydown", (e) => { if (/^[1-4]$/.test(e.key) && !locked) { const b = $$(".opt", opts)[Number(e.key) - 1]; if (b) b.click(); } });
    show();
  }

  // ---------------- memory stories: play through, then recall with the words hidden ----------------
  $$(".story").forEach((st) => {
    const steps = $$(".story-step", st); let n = 0;
    const paint = () => steps.forEach((s, k) => (s.hidden = k > n));
    $(".st-next", st).addEventListener("click", () => { n = Math.min(n + 1, steps.length - 1); paint(); });
    $(".st-all", st).addEventListener("click", () => { n = steps.length - 1; paint(); });
    $(".st-restart", st).addEventListener("click", () => { n = 0; paint(); });
    $(".st-recall", st).addEventListener("click", (e) => { const on = e.target.getAttribute("aria-pressed") !== "true"; e.target.setAttribute("aria-pressed", on); steps.forEach((s) => s.classList.toggle("hide", on)); });
    paint();
  });

  // ---------------- question bank filters ----------------
  const qb = $("#qb");
  if (qb) {
    const f = () => { const go = $("#f-go").value, bl = $("#f-bloom").value, ty = $("#f-type").value; let n = 0; $$(".qbrow", qb).forEach((r) => { const ok = (!go || r.dataset.go === go) && (!bl || r.dataset.bloom === bl) && (!ty || r.dataset.type === ty); r.hidden = !ok; n += ok; }); $("#qb-count").textContent = n + " questions shown"; };
    ["f-go", "f-bloom", "f-type"].forEach((id) => $("#" + id).addEventListener("change", f)); f();
  }
})();
