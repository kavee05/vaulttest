(() => {
  "use strict";
  const SIGNALS = [
    ["car_red", "Car red", "var(--red)"],
    ["car_amber", "Car amber", "var(--amber)"],
    ["car_green", "Car green", "var(--green)"],
    ["ped_red", "Walk red", "var(--red)"],
    ["ped_green", "Walk green", "var(--green)"],
    ["request", "Request", "var(--req)"],
  ];
  const BUILDS = ["F0", "F1", "F2", "F3", "F4", "F5", "F6"];
  const SHORT = { F0: "Correct", F1: "F1", F2: "F2", F3: "F3", F4: "F4", F5: "F5", F6: "F6" };
  const CAT = { firmware_logic: "Firmware logic", hardware_related: "Hardware-related", timing: "Timing", faulty_test: "Faulty test" };
  const $ = (id) => document.getElementById(id);
  const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);

  let index = null, runs = {}, current = null, playing = false, t = 0, raf = null, lastTs = 0, view = [0, 1];

  const isLocal = ["localhost", "127.0.0.1"].includes(location.hostname);
  $("where").textContent = isLocal ? "Running on this machine" : "Published results";

  async function getJSON(url) { const r = await fetch(url, { cache: "no-store" }); if (!r.ok) throw new Error(url); return r.json(); }

  function pickRun(build) {
    const cands = index.runs.filter((r) => r.build === build);
    if (!cands.length) return null;
    const pref = (r) => (r.tests_source === "generated" ? 2 : 0) + (/7b/.test(r.model) ? 1 : 0);
    cands.sort((a, b) => pref(b) - pref(a) || b.date.localeCompare(a.date));
    return cands[0];
  }

  async function loadRun(id) {
    if (!runs[id]) runs[id] = await getJSON(`data/runs/${id}.json`);
    return runs[id];
  }

  // ---------------------------------------------------------------- bench
  function renderBuilds() {
    const el = $("builds");
    el.innerHTML = "";
    BUILDS.forEach((b) => {
      const r = pickRun(b);
      const btn = document.createElement("button");
      btn.type = "button";
      btn.setAttribute("role", "tab");
      btn.disabled = !r;
      const failed = r && r.passed < r.total;
      btn.innerHTML = `<span class="dot" style="background:${!r ? "#c9d1db" : failed ? "var(--fail)" : "var(--pass)"}"></span>${SHORT[b]}`;
      btn.addEventListener("click", () => select(b));
      btn.dataset.build = b;
      el.appendChild(btn);
    });
  }

  function windowFor(rec) {
    const tl = rec.timeline;
    const req = (tl.signals.request || [])[0];
    const start = req ? Math.max(tl.lamp_test_end, req[0] - 3) : tl.lamp_test_end;
    let end = start + 26;
    if (req) {
      const g = (tl.signals.car_green || []).find((iv) => iv[0] > req[0]);
      if (g) end = Math.min(tl.duration_s, g[0] + 3);
    }
    return [start, Math.min(end, tl.duration_s)];
  }

  function drawTrace(rec) {
    const svg = $("trace");
    const W = 720, rowH = 30, top = 8, left = 96, right = 10, H = top + SIGNALS.length * rowH + 26;
    svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
    const [a, b] = view;
    const x = (s) => left + ((s - a) / (b - a)) * (W - left - right);
    let g = "";
    for (let s = Math.ceil(a); s <= b; s += 1) {
      const major = Math.round(s - a) % 5 === 0;
      g += `<line class="grid" x1="${x(s)}" x2="${x(s)}" y1="${top}" y2="${H - 22}" ${major ? 'stroke-width="1.2"' : ""}/>`;
      if (major) g += `<text x="${x(s)}" y="${H - 8}" text-anchor="middle">${(s - a).toFixed(0)} s</text>`;
    }
    SIGNALS.forEach(([key, label, colour], i) => {
      const y = top + i * rowH;
      g += `<text class="lbl" x="0" y="${y + 19}">${label}</text>`;
      g += `<line x1="${left}" x2="${W - right}" y1="${y + 22}" y2="${y + 22}" stroke="#c9d1db"/>`;
      (rec.timeline.signals[key] || []).forEach(([s, e]) => {
        if (e < a || s > b) return;
        const xs = x(Math.max(s, a)), xe = x(Math.min(e, b));
        g += `<rect x="${xs}" y="${y + 6}" width="${Math.max(1, xe - xs)}" height="16" rx="2" fill="${colour}"><title>${label} on ${(s - a).toFixed(2)} to ${(e - a).toFixed(2)} s (${(e - s).toFixed(2)} s)</title></rect>`;
      });
    });
    g += `<line class="cursor" id="cursor" x1="${x(a)}" x2="${x(a)}" y1="${top}" y2="${H - 22}"/>`;
    svg.innerHTML = g;
    svg.dataset.left = left; svg.dataset.w = W - left - right;
  }

  function setTime(s) {
    t = Math.max(view[0], Math.min(view[1], s));
    const svg = $("trace");
    const left = +svg.dataset.left, w = +svg.dataset.w;
    const cx = left + ((t - view[0]) / (view[1] - view[0])) * w;
    const c = $("cursor");
    if (c) { c.setAttribute("x1", cx); c.setAttribute("x2", cx); }
    SIGNALS.forEach(([key]) => {
      const on = (current.timeline.signals[key] || []).some(([s0, e0]) => s0 <= t && t <= e0);
      $(`lamp-${key}`).classList.toggle("on", on);
    });
    $("clock").textContent = `${(t - view[0]).toFixed(1)} s`;
    $("scrub").value = Math.round(((t - view[0]) / (view[1] - view[0])) * 1000);
  }

  function tick(ts) {
    if (!playing) return;
    const dt = lastTs ? (ts - lastTs) / 1000 : 0;
    lastTs = ts;
    if (t + dt >= view[1]) { setTime(view[1]); stop(); return; }
    setTime(t + dt);
    raf = requestAnimationFrame(tick);
  }
  function play() {
    if (t >= view[1] - 0.05) setTime(view[0]);
    playing = true; lastTs = 0;
    $("play").textContent = "Pause replay"; $("play").setAttribute("aria-pressed", "true");
    raf = requestAnimationFrame(tick);
  }
  function stop() {
    playing = false; cancelAnimationFrame(raf);
    $("play").textContent = "Play replay"; $("play").setAttribute("aria-pressed", "false");
  }

  async function select(build) {
    const r = pickRun(build);
    if (!r) return;
    stop();
    current = await loadRun(r.run_id);
    document.querySelectorAll("#builds button").forEach((b) => b.setAttribute("aria-selected", String(b.dataset.build === build)));
    $("build-name").textContent = current.build_name;
    view = windowFor(current);
    drawTrace(current);
    setTime(view[0] + 2.5);
    const fails = current.results.filter((x) => x.verdict === "FAIL").map((x) => x.test);
    $("bench-note").textContent =
      `${current.passed} of ${current.total} tests passed` + (fails.length ? `; failed: ${fails.join(", ")}` : "") +
      `. Measured from ${current.timeline.frames} video frames at ${current.timeline.fps} fps; model ${current.model}.`;
    document.querySelectorAll("#matrix tbody tr").forEach((tr) => tr.classList.toggle("sel", tr.dataset.build === build));
  }

  // ---------------------------------------------------------------- matrix
  async function renderMatrix() {
    const tests = ["TC-TL-01", "TC-TL-02", "TC-TL-03", "TC-TL-04", "TC-TL-05", "TC-TL-06", "TC-TL-07", "TC-TL-08"];
    const head = ["Order and reset", "Request to amber 2 s", "Amber 3 s", "Walk 1 s after red, never with car", "Walk 11 s, countdown", "Car green 1 s after walk", "Button ignored in cycle", "Pins match pin map"];
    let h = `<thead><tr><th scope="col">Build</th>${tests.map((x, i) => `<th scope="col">${x.slice(3)}<br><small>${head[i]}</small></th>`).join("")}</tr></thead><tbody>`;
    const S = { faults: 0, detected: 0, loc: 0, diag: 0, falseAlarm: null };
    for (const b of BUILDS) {
      const r = pickRun(b);
      if (!r) { h += `<tr data-build="${b}"><th scope="row">${SHORT[b]}<small>not run yet</small></th>${tests.map(() => "<td></td>").join("")}</tr>`; continue; }
      const rec = await loadRun(r.run_id);
      const v = Object.fromEntries(rec.results.map((x) => [x.test, x.verdict]));
      h += `<tr data-build="${b}"><th scope="row">${SHORT[b]}<small>${esc(rec.build_name)}</small></th>` +
        tests.map((x) => { const s = v[x] || "NOT RUN"; return `<td><span class="cell ${s.split(" ")[0]}">${s === "NOT RUN" ? "n/a" : s}</span></td>`; }).join("") + "</tr>";
      const sc = rec.score || {};
      if (b === "F0") S.falseAlarm = sc.false_alarm;
      else { S.faults++; S.detected += sc.detected ? 1 : 0; S.loc += sc.localised ? 1 : 0; S.diag += sc.diagnosed ? 1 : 0; }
    }
    $("matrix").innerHTML = h + "</tbody>";
    const pct = (n) => (S.faults ? Math.round((100 * n) / S.faults) + "%" : "n/a");
    $("score").innerHTML =
      `<div><b>${pct(S.detected)}</b><span>faults detected by black box tests (${S.detected} of ${S.faults})</span></div>` +
      `<div><b>${pct(S.loc)}</b><span>faults located to the right line (${S.loc} of ${S.faults})</span></div>` +
      `<div><b>${pct(S.diag)}</b><span>correct line and category (${S.diag} of ${S.faults})</span></div>` +
      `<div><b>${S.falseAlarm === null ? "n/a" : S.falseAlarm ? "1" : "0"}</b><span>false alarms on the correct build</span></div>`;
    $("facts").textContent = S.faults
      ? `On the latest runs, the tests caught ${S.detected} of ${S.faults} seeded faults and the local model named the right line for ${S.loc}.`
      : "Results appear here after the first run on the board.";
  }

  // ---------------------------------------------------------------- diagnosis
  async function renderDiag() {
    const items = [];
    for (const b of BUILDS.slice(1)) { const r = pickRun(b); if (r) items.push(await loadRun(r.run_id)); }
    const el = $("diag");
    if (!items.length) { el.innerHTML = "<p>No fault builds have been run yet.</p>"; return; }
    el.innerHTML = `<div class="diag-list" id="dlist"></div><article class="diag-card" id="dcard" aria-live="polite"></article>`;
    items.forEach((rec, i) => {
      const btn = document.createElement("button");
      btn.type = "button";
      const sc = rec.score || {};
      btn.innerHTML = `<strong>${rec.build}: ${esc(rec.build_name)}</strong><small>${sc.localised ? '<span class="ok">Line found</span>' : '<span class="no">Line missed</span>'}, ${sc.category_correct ? '<span class="ok">category right</span>' : '<span class="no">category wrong</span>'}</small>`;
      btn.addEventListener("click", () => showDiag(rec, btn));
      $("dlist").appendChild(btn);
      if (i === 0) showDiag(rec, btn);
    });
  }

  function showDiag(rec, btn) {
    document.querySelectorAll("#dlist button").forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
    const d = rec.diagnosis || {};
    const sc = rec.score || {};
    const ctx = rec.code_context || {};
    let code = "";
    (ctx.rows || []).forEach(([n, text]) => {
      const cls = [n === Number(d.line) && ctx.file === d.file ? "hit" : "", n === sc.truth_line ? "truth" : ""].join(" ").trim();
      code += `<span class="${cls}"><i>${n}</i>${esc(text)}</span>`;
    });
    const fails = rec.results.filter((r) => r.verdict === "FAIL");
    $("dcard").innerHTML =
      `<h3>${rec.build}: ${esc(rec.build_name)}</h3>` +
      `<p>${esc(d.explanation || "No diagnosis recorded.")}</p>` +
      `<dl><dt>Category</dt><dd>${esc(CAT[d.category] || d.category)}</dd>` +
      `<dt>Named line</dt><dd>${esc(d.file)} line ${esc(d.line)}</dd>` +
      `<dt>Suggested fix</dt><dd>${esc(d.suggested_fix)}</dd>` +
      `<dt>Failed tests</dt><dd>${fails.map((f) => esc(f.test)).join(", ") || "none"}</dd>` +
      `<dt>Model and time</dt><dd>${esc(rec.model)}, ${esc(d._meta?.seconds)} s</dd></dl>` +
      (code ? `<pre class="code" aria-label="Code around the named line">${code}</pre><p class="intro">Red: the line the model named. Amber edge: the seeded fault.</p>` : "");
  }

  // ---------------------------------------------------------------- models
  async function renderModels() {
    const by = {};
    for (const r of index.runs) {
      if (r.tests_source !== "generated" || r.build === "F0") continue;
      const m = (by[r.model] ||= { runs: 0, det: 0, loc: 0, diag: 0 });
      m.runs++; m.det += r.score.detected ? 1 : 0; m.loc += r.score.localised ? 1 : 0; m.diag += r.score.diagnosed ? 1 : 0;
    }
    const gen = Object.fromEntries((index.generation || []).map((g) => [g.model, g]));
    const models = [...new Set([...Object.keys(by), ...Object.keys(gen)])];
    if (!models.length) { $("models-table").innerHTML = "<p>No model runs yet.</p>"; return; }
    $("models-table").innerHTML = `<table><thead><tr><th>Model</th><th>Valid tests, first try</th><th>Generation time</th><th>Faults detected</th><th>Line found</th><th>Line and category</th></tr></thead><tbody>` +
      models.map((m) => {
        const g = gen[m] || {}, s = by[m] || { runs: 0 };
        const f = (n) => (s.runs ? `${n} of ${s.runs}` : "n/a");
        return `<tr><td>${esc(m)}</td><td>${g.tests ? `${g.first_attempt_valid} of ${g.tests}` : "n/a"}</td><td>${g.seconds_total ? `${Math.round(g.seconds_total)} s for ${g.tests} tests` : "n/a"}</td><td>${f(s.det)}</td><td>${f(s.loc)}</td><td>${f(s.diag)}</td></tr>`;
      }).join("") + "</tbody></table>";
  }

  async function init() {
    try { index = await getJSON("data/index.json"); }
    catch { index = { runs: [], generation: [] }; }
    renderBuilds();
    await renderMatrix();
    await renderDiag();
    await renderModels();
    const first = BUILDS.find((b) => pickRun(b));
    if (first) await select(first);
    else $("bench-note").textContent = "No runs yet. Flash a build, record a run and it will appear here.";
    $("data-note").textContent = index.runs.length ? `Data from ${index.runs.length} runs on the real board, last on ${index.runs.map((r) => r.date).sort().pop().slice(0, 10)}.` : "";
    $("play").addEventListener("click", () => (playing ? stop() : play()));
    $("scrub").addEventListener("input", (e) => { stop(); setTime(view[0] + (e.target.value / 1000) * (view[1] - view[0])); });
  }
  init();
})();
