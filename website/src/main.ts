import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

interface Case {
  size: string;
  ratio_code: string;
  ratio_text: string;
  diff: string;
  set_code: string;
  set_text: string;
  set_code_num: number;
  set_text_num: number;
  figure_7a: string;
  verdict_blocks: string;
  ci95?: [string, string];
  faults: { gclock?: string; lac_code?: string; lac_text?: string };
}

const PREFS_KEY = "study-063-prefs";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

const esc = (s: string) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]!);
const claim = (data: StudyData, id: string) => data.claims.find((c) => c.id === id)!;

// The SET dial: a half clock arc from 0 to 1, one needle per MaxDist rule.
function dial(c: Case, both: boolean, label: string): string {
  const cx = 120, cy = 112, r = 92;
  const at = (v: number, len: number) => {
    const a = Math.PI * (1 - Math.min(1, Math.max(0, v)));
    return [cx + len * Math.cos(a), cy - len * Math.sin(a)].map((n) => n.toFixed(1));
  };
  const ticks = [0, 0.25, 0.5, 0.75, 1].map((t) => {
    const [x1, y1] = at(t, r), [x2, y2] = at(t, r - 10), [lx, ly] = at(t, r + 14);
    const text = t === 0 || t === 1 ? `<text x="${lx}" y="${Number(ly) + 4}" class="dial-tick">${t}</text>` : "";
    return `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" class="dial-tickline"/>${text}`;
  }).join("");
  const [ax, ay] = at(c.set_code_num, r - 18);
  const [tx, ty] = at(c.set_text_num, r - 30);
  const textNeedle = both ? `<line x1="${cx}" y1="${cy}" x2="${tx}" y2="${ty}" class="needle needle-text"/>` : "";
  return `<figure class="dial">
    <svg viewBox="0 0 240 132" role="img" aria-label="${esc(label)}">
      <path d="M ${cx - r} ${cy} A ${r} ${r} 0 0 1 ${cx + r} ${cy}" class="dial-arc"/>
      ${ticks}${textNeedle}
      <line x1="${cx}" y1="${cy}" x2="${ax}" y2="${ay}" class="needle needle-code"/>
      <circle cx="${cx}" cy="${cy}" r="5" class="dial-hub"/>
    </svg>
    <figcaption>
      <span class="key key-code">Released code rule: mean SET <b class="num">${c.set_code}</b></span>
      ${both ? `<span class="key key-text">Section 3.4 rule: mean SET <b class="num">${c.set_text}</b></span>` : ""}
    </figcaption>
  </figure>`;
}

function chart(cases: Case[]): string {
  const lo = 0.9, hi = 1.5, w = 520, left = 64, right = 16, rowH = 44, top = 28;
  const x = (v: number) => left + ((v - lo) / (hi - lo)) * (w - left - right);
  const h = top + rowH * cases.length + 24;
  const grid = [1.0, 1.1, 1.2, 1.3, 1.4].map((g) => `<line x1="${x(g)}" y1="${top - 8}" x2="${x(g)}" y2="${h - 24}" class="grid"/>`).join("");
  const axis = [1.0, 1.2, 1.4].map((g) => `<text x="${x(g)}" y="${h - 6}" class="axis" text-anchor="middle">${g.toFixed(1)}</text>`).join("");
  const rows = cases.map((c, i) => {
    const y = top + i * rowH + rowH / 2;
    return `<text x="${left - 10}" y="${y + 4}" class="axis" text-anchor="end">${c.size}%</text>
      <line x1="${x(Number(c.ratio_text))}" y1="${y}" x2="${x(Number(c.ratio_code))}" y2="${y}" class="span"/>
      <circle cx="${x(Number(c.ratio_text))}" cy="${y}" r="6" class="mark-text"><title>Section 3.4 rule ${c.ratio_text}</title></circle>
      <rect x="${x(Number(c.figure_7a)) - 1.5}" y="${y - 10}" width="3" height="20" class="mark-fig"><title>Figure 7a, read by eye, ${c.figure_7a}</title></rect>
      <circle cx="${x(Number(c.ratio_code))}" cy="${y}" r="6" class="mark-code"><title>Released code rule ${c.ratio_code}</title></circle>`;
  }).join("");
  const desc = cases.map((c) => `${c.size}% cache: code rule ${c.ratio_code}, Section 3.4 rule ${c.ratio_text}, Figure 7a about ${c.figure_7a}`).join("; ");
  return `<div class="scroll-region" role="region" aria-label="Ratio chart" tabindex="0">
    <svg viewBox="0 0 ${w} ${h}" class="chart" role="img" aria-label="GCLOCK faults over LAC faults by cache size. ${esc(desc)}">${grid}${rows}${axis}</svg>
  </div>
  <p class="legend"><span class="key key-code">Released code rule</span><span class="key key-text">Section 3.4 rule</span><span class="key key-fig">Figure 7a, read by eye</span></p>
`;
}

function evidence(c: Case): string {
  const f = c.faults;
  const faults = [
    f.gclock ? `<dt>GCLOCK faults</dt><dd class="num">${f.gclock}</dd>` : "",
    f.lac_code ? `<dt>LAC faults, code rule</dt><dd class="num">${f.lac_code}</dd>` : "",
    f.lac_text ? `<dt>LAC faults, Section 3.4 rule</dt><dd class="num">${f.lac_text}</dd>` : "",
  ].join("");
  const ci = c.ci95 ? `, 95% interval ${c.ci95[0]} to ${c.ci95[1]}` : ", interval above 0.02";
  return `<dl class="pair-list">
    <dt>Figure 7a, read by eye</dt><dd class="num">${c.figure_7a}</dd>
    <dt>GCLOCK over LAC, code rule</dt><dd class="num">${c.ratio_code}</dd>
    <dt>GCLOCK over LAC, Section 3.4 rule</dt><dd class="num">${c.ratio_text}</dd>
    <dt>Difference D</dt><dd><span class="num">${c.diff}</span>${ci}; positive in ${c.verdict_blocks} blocks</dd>
    ${faults}
  </dl>${faults ? "" : `<p class="note">Fault counts for this size are in the run files and not shown here; the site shows only values listed in the claims.</p>`}`;
}

function render(data: StudyData): void {
  const cases = data.cases as Case[];
  const sizes = cases.map((c) => c.size);
  const prefs = readPrefs(PREFS_KEY, { size: "10", compare: "30" });
  let size = sizes.includes(String(prefs.size)) ? String(prefs.size) : "10";
  let compare = sizes.includes(String(prefs.compare)) && prefs.compare !== size ? String(prefs.compare) : sizes.find((s) => s !== size)!;
  const ten = cases.find((c) => c.size === "10")!;

  app.innerHTML = `
  <section class="lead" aria-labelledby="q">
    <div class="lead-text">
      <h1 id="q">How much does LAC’s cache advantage depend on MaxDist?</h1>
      <p>On the same <strong>50,000 graph queries</strong> at 10% cache capacity, GCLOCK incurred <strong>1.213×</strong> LAC’s page faults using the released MaxDist rule and <strong>1.015×</strong> using the rule described in the paper.</p>
      <p><a class="action" href="#bench">Compare cache sizes and MaxDist rules</a></p>
      <details>
        <summary>See the original comparison and matched baseline</summary>
      <p class="paper-result"><span class="tag">The paper</span> Figure 7a reports that on the AMAZON graph with FR-ALL queries, GCLOCK takes about ${cases.map((c) => c.figure_7a).join(", ")} times as many page faults as LAC at ${sizes.join(", ")}% cache.</p>
      <p class="finding"><span class="tag">Our reproduction</span> A Python reimplementation on the first 50,000 queries of the released trace gives ${cases.map((c) => `<b class="num">${c.ratio_code}</b>`).join(", ")} with MaxDist as the released code sets it. A clean rerun reproduced every fault count exactly in 12 of 12 configurations.</p>
      <p class="control"><span class="tag">Control</span> GCLOCK runs on the same trace, layout and cache sizes, so each ratio compares the two policies on identical input.</p>
      </details>
    </div>
    <aside class="saved" aria-labelledby="saved-h">
      <h2 id="saved-h">Saved case: 10% cache, released code rule</h2>
      <dl class="pair-list">
        <dt>GCLOCK faults</dt><dd class="num">${ten.faults.gclock}</dd>
        <dt>LAC faults</dt><dd class="num">${ten.faults.lac_code}</dd>
        <dt>GCLOCK over LAC</dt><dd class="num">${ten.ratio_code}</dd>
      </dl>
      ${dial(ten, false, `Mean SET at 10% cache under the released code rule: ${ten.set_code} on a scale from 0 to 1`)}
    </aside>
  </section>

  <div class="halves">
    <section class="half" aria-labelledby="paper-h">
      <h2 id="paper-h">The paper: LAC on the AMAZON graph, Figure 7a setting</h2>
      <h3>What it set out to do</h3>
      <p>Graph queries read pages in an order that a general cache does not expect. LAC (Korkmaz, Özsu and Daudjee) adds a locality signal to clock replacement so a page that upcoming traversals will need soon is less likely to be evicted.</p>
      <h3>Method in plain terms</h3>
      <p>A clock hand sweeps the buffer frames. GCLOCK keeps a hit counter per frame and evicts a frame whose counter has run down. LAC adds a scaled distance SET between 0 and 1 for each page, computed as a distance count divided by a cap called MaxDist, and uses it in the eviction weight.</p>
      <h3>What we reproduced and how close</h3>
      <p>${esc(claim(data, "C3").text)}</p>
      <p>${esc(claim(data, "C9").text)} ${esc(claim(data, "C10").text)}</p>
    </section>
    <section class="half" aria-labelledby="ours-h">
      <h2 id="ours-h">Our study: MaxDist as written in Section 3.4, same trace and cache sizes</h2>
      <h3>The extension</h3>
      <p>The released code sets MaxDist with a logarithmic rule. Section 3.4 of the paper writes it as k minus s. We ran LAC both ways on the same input. This is a difference in setup between the text and the code, not an error in the figure: the figure reproduces with the code rule.</p>
      <h3>Result at 10% cache, the preregistered endpoint</h3>
      <p>${esc(claim(data, "C1").text)} ${esc(claim(data, "C2").text)}</p>
      <h3>Result at the other cache sizes</h3>
      <p>${esc(claim(data, "C5").text)} ${esc(claim(data, "C8").text)}</p>
      <h3>Why, measured by mean SET</h3>
      <p>${esc(claim(data, "C6").text)} With k minus s as the cap, SET stays near 0, so LAC loses its distance signal and behaves close to GCLOCK.</p>
    </section>
  </div>

  <section class="chart-sec" aria-labelledby="chart-h">
    <h2 id="chart-h">GCLOCK over LAC by cache size, first 50,000 queries: code rule, Section 3.4 rule and Figure 7a</h2>
    ${chart(cases)}
  </section>

  <section id="bench" class="bench" aria-labelledby="bench-h" tabindex="-1">
    <h2 id="bench-h">Cache-size bench: one size under both MaxDist rules</h2>
    <div class="bench-grid">
      <div class="size-list" role="group" aria-label="Cache size">
        ${sizes.map((s) => `<button type="button" class="size" data-size="${s}">${s}% cache</button>`).join("")}
        <div class="play-row">
          <button type="button" id="play">Play the four sizes</button>
          <span id="playstate" class="muted" aria-live="polite">paused</span>
        </div>
      </div>
      <div class="sheet">
        <h3 id="sheet-h"></h3>
        <div id="dialbox"></div>
        <div id="evidence"></div>
      </div>
      <div class="compare">
        <label for="compare">Compare with</label>
        <select id="compare">${sizes.map((s) => `<option value="${s}">${s}% cache</option>`).join("")}</select>
        <div id="compare-out"></div>
        <button type="button" id="export">Export this case as JSON</button>
        <p class="muted">The file carries the package version, the data hash and the claim ids. Check it with <code>python3 tools/check_export.py file.json</code>.</p>
      </div>
    </div>
  </section>

  <section class="more" aria-labelledby="more-h">
    <h2 id="more-h">Methods, limits, evidence and sources</h2>
    <details><summary>Methods</summary>
      <p>Python reimplementation of the released simulator with float32 counters emulated. Input: the authors' Gorder layout of the AMAZON graph and the released FR-ALL trace. Each configuration runs the first 50,000 queries in 10 blocks of 5,000; D is the mean per-block difference between the two ratios. The protocol was sealed before the run.</p>
    </details>
    <details><summary>Limits</summary>
      <p>${esc(claim(data, "C11").text)}</p>
      <p>${esc(claim(data, "C12").text)}</p>
      <p>The blocks share cache state across their boundaries, so the interval treats them as approximately independent. Figure 7a values were read by eye from a bar chart.</p>
    </details>
    <details><summary>Evidence</summary>
      <ul class="claims">${data.claims.map((c) => `<li><span class="num">${c.id}</span> ${esc(c.text)}</li>`).join("")}</ul>
    </details>
    <details><summary>Sources and licenses</summary>
      <p>Paper: <a href="https://cs.uwaterloo.ca/~kdaudjee/LAC.pdf">LAC, PVLDB, CC BY-NC-ND</a>. Reference simulator: <a href="https://github.com/zeynepsaka/graphs-LAC">graphs-LAC</a>, no license found, read for reference only and not redistributed. Ordered datasets: the authors' Drive folder linked from that repository. Design review signs from unslop by Damir Sokolovsky, CC BY.</p>
    </details>
  </section>`;

  const byId = (s: string) => cases.find((c) => c.size === s)!;
  const sizeButtons = [...app.querySelectorAll<HTMLButtonElement>("button.size")];
  const select = app.querySelector<HTMLSelectElement>("#compare")!;
  const playBtn = app.querySelector<HTMLButtonElement>("#play")!;
  const playState = app.querySelector<HTMLElement>("#playstate")!;

  function update(): void {
    const c = byId(size), o = byId(compare);
    sizeButtons.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.size === size)));
    app.querySelector("#sheet-h")!.textContent = `${size}% cache: evidence under both rules`;
    app.querySelector("#dialbox")!.innerHTML = dial(c, true, `Mean SET at ${size}% cache: released code rule ${c.set_code}, Section 3.4 rule ${c.set_text}, on a scale from 0 to 1`);
    app.querySelector("#evidence")!.innerHTML = evidence(c);
    [...select.options].forEach((op) => { op.disabled = op.value === size; });
    select.value = compare;
    app.querySelector("#compare-out")!.innerHTML = `<div class="scroll-region" role="region" aria-label="Comparison table" tabindex="0"><table class="cmp"><caption>${size}% against ${compare}% cache</caption>
      <thead><tr><th scope="col">Measure</th><th scope="col">${size}%</th><th scope="col">${compare}%</th></tr></thead>
      <tbody>
        <tr><th scope="row">Code rule ratio</th><td>${c.ratio_code}</td><td>${o.ratio_code}</td></tr>
        <tr><th scope="row">Section 3.4 rule ratio</th><td>${c.ratio_text}</td><td>${o.ratio_text}</td></tr>
        <tr><th scope="row">Difference D</th><td>${c.diff}</td><td>${o.diff}</td></tr>
        <tr><th scope="row">Mean SET, code rule</th><td>${c.set_code}</td><td>${o.set_code}</td></tr>
        <tr><th scope="row">Mean SET, Section 3.4 rule</th><td>${c.set_text}</td><td>${o.set_text}</td></tr>
      </tbody></table></div>`;
    writePrefs(PREFS_KEY, { size, compare });
  }

  function choose(s: string): void {
    size = s;
    if (compare === size) compare = sizes.find((x) => x !== size)!;
    update();
  }

  sizeButtons.forEach((b) => b.addEventListener("click", () => { playback.pause(); choose(b.dataset.size!); }));
  select.addEventListener("change", () => { compare = select.value; update(); });

  const playback = new Playback(sizes.length, 1200, (i) => choose(sizes[i]), (s) => {
    playState.textContent = s;
    playBtn.textContent = s === "playing" ? "Pause" : "Play the four sizes";
  });
  playBtn.hidden = reducedMotion.matches;
  playState.hidden = reducedMotion.matches;
  playBtn.addEventListener("click", () => {
    if (playState.textContent === "playing") playback.pause();
    else { if (size === sizes[sizes.length - 1]) playback.reset(); playback.play(); }
  });

  app.querySelector("#export")!.addEventListener("click", () => {
    const c = byId(size), o = byId(compare);
    const ids = c.faults.gclock ? ["C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8"] : ["C1", "C2", "C3", "C4", "C5", "C6"];
    downloadJson(`lac-case-${size}pct.json`, { case: c, compare_with: o }, data, ids);
  });

  update();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.hidden = false;
  errorBox.hidden = true;
  try {
    const data = await loadData();
    if (!Array.isArray(data.cases) || data.cases.length === 0) throw new Error("no cases");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
