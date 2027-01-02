(function(){const s=document.createElement("link").relList;if(s&&s.supports&&s.supports("modulepreload"))return;for(const a of document.querySelectorAll('link[rel="modulepreload"]'))d(a);new MutationObserver(a=>{for(const o of a)if(o.type==="childList")for(const c of o.addedNodes)c.tagName==="LINK"&&c.rel==="modulepreload"&&d(c)}).observe(document,{childList:!0,subtree:!0});function i(a){const o={};return a.integrity&&(o.integrity=a.integrity),a.referrerPolicy&&(o.referrerPolicy=a.referrerPolicy),a.crossOrigin==="use-credentials"?o.credentials="include":a.crossOrigin==="anonymous"?o.credentials="omit":o.credentials="same-origin",o}function d(a){if(a.ep)return;a.ep=!0;const o=i(a);fetch(a.href,o)}})();async function z(){const e=await fetch(new URL("data.json",document.baseURI),{cache:"no-store"});if(!e.ok)throw new Error(`HTTP ${e.status}`);const s=await e.json();if(s.schema!==1||!Array.isArray(s.claims))throw new Error("unexpected data shape");return s}function O(e,s){try{const i=localStorage.getItem(e);if(!i)return s;const d=JSON.parse(i);return typeof d=="object"&&d!==null?{...s,...d}:s}catch{return s}}function E(e,s){try{localStorage.setItem(e,JSON.stringify(s))}catch{}}const C=window.matchMedia("(prefers-reduced-motion: reduce)");class j{constructor(s,i,d,a){this.steps=s,this.intervalMs=i,this.onStep=d,this.onState=a,document.addEventListener("visibilitychange",()=>{document.hidden&&this.pause()})}steps;intervalMs;onStep;onState;timer;step=0;play(){if(C.matches){this.jump(this.steps-1);return}this.timer===void 0&&(this.onState("playing"),this.timer=window.setInterval(()=>{if(this.step>=this.steps-1){this.stop("done");return}this.jump(this.step+1)},this.intervalMs))}pause(){this.timer!==void 0&&this.stop("paused")}reset(){this.stop("paused"),this.jump(0)}jump(s){this.step=Math.max(0,Math.min(s,this.steps-1)),this.onStep(this.step)}stop(s){window.clearInterval(this.timer),this.timer=void 0,this.onState(s)}}function q(e,s,i,d){const a={schema:1,package_version:i.package_version,data_sha256:i.data_sha256,claim_ids:d,exported_at:new Date().toISOString(),...s},o=new Blob([JSON.stringify(a,null,1)],{type:"application/json"}),c=document.createElement("a");c.href=URL.createObjectURL(o),c.download=e,c.click(),URL.revokeObjectURL(c.href)}const w="study-063-prefs",v=document.querySelector("#status"),S=document.querySelector("#error"),p=document.querySelector("#app"),u=e=>e.replace(/[&<>"]/g,s=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"})[s]),f=(e,s)=>e.claims.find(i=>i.id===s);function L(e,s,i){const c=(h,r)=>{const t=Math.PI*(1-Math.min(1,Math.max(0,h)));return[120+r*Math.cos(t),112-r*Math.sin(t)].map(n=>n.toFixed(1))},$=[0,.25,.5,.75,1].map(h=>{const[r,t]=c(h,92),[n,y]=c(h,82),[k,A]=c(h,106),M=h===0||h===1?`<text x="${k}" y="${Number(A)+4}" class="dial-tick">${h}</text>`:"";return`<line x1="${r}" y1="${t}" x2="${n}" y2="${y}" class="dial-tickline"/>${M}`}).join(""),[l,m]=c(e.set_code_num,74),[g,b]=c(e.set_text_num,62),x=s?`<line x1="120" y1="112" x2="${g}" y2="${b}" class="needle needle-text"/>`:"";return`<figure class="dial">
    <svg viewBox="0 0 240 132" role="img" aria-label="${u(i)}">
      <path d="M 28 112 A 92 92 0 0 1 212 112" class="dial-arc"/>
      ${$}${x}
      <line x1="120" y1="112" x2="${l}" y2="${m}" class="needle needle-code"/>
      <circle cx="120" cy="112" r="5" class="dial-hub"/>
    </svg>
    <figcaption>
      <span class="key key-code">Released code rule: mean SET <b class="num">${e.set_code}</b></span>
      ${s?`<span class="key key-text">Section 3.4 rule: mean SET <b class="num">${e.set_text}</b></span>`:""}
    </figcaption>
  </figure>`}function T(e){const l=r=>64+(r-.9)/.6*440,m=28+44*e.length+24,g=[1,1.1,1.2,1.3,1.4].map(r=>`<line x1="${l(r)}" y1="20" x2="${l(r)}" y2="${m-24}" class="grid"/>`).join(""),b=[1,1.2,1.4].map(r=>`<text x="${l(r)}" y="${m-6}" class="axis" text-anchor="middle">${r.toFixed(1)}</text>`).join(""),x=e.map((r,t)=>{const n=28+t*44+22;return`<text x="54" y="${n+4}" class="axis" text-anchor="end">${r.size}%</text>
      <line x1="${l(Number(r.ratio_text))}" y1="${n}" x2="${l(Number(r.ratio_code))}" y2="${n}" class="span"/>
      <circle cx="${l(Number(r.ratio_text))}" cy="${n}" r="6" class="mark-text"><title>Section 3.4 rule ${r.ratio_text}</title></circle>
      <rect x="${l(Number(r.figure_7a))-1.5}" y="${n-10}" width="3" height="20" class="mark-fig"><title>Figure 7a, read by eye, ${r.figure_7a}</title></rect>
      <circle cx="${l(Number(r.ratio_code))}" cy="${n}" r="6" class="mark-code"><title>Released code rule ${r.ratio_code}</title></circle>`}).join(""),h=e.map(r=>`${r.size}% cache: code rule ${r.ratio_code}, Section 3.4 rule ${r.ratio_text}, Figure 7a about ${r.figure_7a}`).join("; ");return`<div class="scroll-region" role="region" aria-label="Ratio chart" tabindex="0">
    <svg viewBox="0 0 520 ${m}" class="chart" role="img" aria-label="GCLOCK faults over LAC faults by cache size. ${u(h)}">${g}${x}${b}</svg>
  </div>
  <p class="legend"><span class="key key-code">Released code rule</span><span class="key key-text">Section 3.4 rule</span><span class="key key-fig">Figure 7a, read by eye</span></p>
`}function D(e){const s=e.faults,i=[s.gclock?`<dt>GCLOCK faults</dt><dd class="num">${s.gclock}</dd>`:"",s.lac_code?`<dt>LAC faults, code rule</dt><dd class="num">${s.lac_code}</dd>`:"",s.lac_text?`<dt>LAC faults, Section 3.4 rule</dt><dd class="num">${s.lac_text}</dd>`:""].join(""),d=e.ci95?`, 95% interval ${e.ci95[0]} to ${e.ci95[1]}`:", interval above 0.02";return`<dl class="pair-list">
    <dt>Figure 7a, read by eye</dt><dd class="num">${e.figure_7a}</dd>
    <dt>GCLOCK over LAC, code rule</dt><dd class="num">${e.ratio_code}</dd>
    <dt>GCLOCK over LAC, Section 3.4 rule</dt><dd class="num">${e.ratio_text}</dd>
    <dt>Difference D</dt><dd><span class="num">${e.diff}</span>${d}; positive in ${e.verdict_blocks} blocks</dd>
    ${i}
  </dl>${i?"":'<p class="note">Fault counts for this size are in the run files and not shown here; the site shows only values listed in the claims.</p>'}`}function N(e){const s=e.cases,i=s.map(t=>t.size),d=O(w,{size:"10",compare:"30"});let a=i.includes(String(d.size))?String(d.size):"10",o=i.includes(String(d.compare))&&d.compare!==a?String(d.compare):i.find(t=>t!==a);const c=s.find(t=>t.size==="10");p.innerHTML=`
  <section class="lead" aria-labelledby="q">
    <div class="lead-text">
      <h1 id="q">How much does LAC’s cache advantage depend on MaxDist?</h1>
      <p>On the same <strong>50,000 graph queries</strong> at 10% cache capacity, GCLOCK incurred <strong>1.213×</strong> LAC’s page faults using the released MaxDist rule and <strong>1.015×</strong> using the rule described in the paper.</p>
      <p><a class="action" href="#bench">Compare cache sizes and MaxDist rules</a></p>
      <details>
        <summary>See the original comparison and matched baseline</summary>
      <p class="paper-result"><span class="tag">The paper</span> Figure 7a reports that on the AMAZON graph with FR-ALL queries, GCLOCK takes about ${s.map(t=>t.figure_7a).join(", ")} times as many page faults as LAC at ${i.join(", ")}% cache.</p>
      <p class="finding"><span class="tag">Our reproduction</span> A Python reimplementation on the first 50,000 queries of the released trace gives ${s.map(t=>`<b class="num">${t.ratio_code}</b>`).join(", ")} with MaxDist as the released code sets it. A clean rerun reproduced every fault count exactly in 12 of 12 configurations.</p>
      <p class="control"><span class="tag">Control</span> GCLOCK runs on the same trace, layout and cache sizes, so each ratio compares the two policies on identical input.</p>
      </details>
    </div>
    <aside class="saved" aria-labelledby="saved-h">
      <h2 id="saved-h">Saved case: 10% cache, released code rule</h2>
      <dl class="pair-list">
        <dt>GCLOCK faults</dt><dd class="num">${c.faults.gclock}</dd>
        <dt>LAC faults</dt><dd class="num">${c.faults.lac_code}</dd>
        <dt>GCLOCK over LAC</dt><dd class="num">${c.ratio_code}</dd>
      </dl>
      ${L(c,!1,`Mean SET at 10% cache under the released code rule: ${c.set_code} on a scale from 0 to 1`)}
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
      <p>${u(f(e,"C3").text)}</p>
      <p>${u(f(e,"C9").text)} ${u(f(e,"C10").text)}</p>
    </section>
    <section class="half" aria-labelledby="ours-h">
      <h2 id="ours-h">Our study: MaxDist as written in Section 3.4, same trace and cache sizes</h2>
      <h3>The extension</h3>
      <p>The released code sets MaxDist with a logarithmic rule. Section 3.4 of the paper writes it as k minus s. We ran LAC both ways on the same input. This is a difference in setup between the text and the code, not an error in the figure: the figure reproduces with the code rule.</p>
      <h3>Result at 10% cache, the preregistered endpoint</h3>
      <p>${u(f(e,"C1").text)} ${u(f(e,"C2").text)}</p>
      <h3>Result at the other cache sizes</h3>
      <p>${u(f(e,"C5").text)} ${u(f(e,"C8").text)}</p>
      <h3>Why, measured by mean SET</h3>
      <p>${u(f(e,"C6").text)} With k minus s as the cap, SET stays near 0, so LAC loses its distance signal and behaves close to GCLOCK.</p>
    </section>
  </div>

  <section class="chart-sec" aria-labelledby="chart-h">
    <h2 id="chart-h">GCLOCK over LAC by cache size, first 50,000 queries: code rule, Section 3.4 rule and Figure 7a</h2>
    ${T(s)}
  </section>

  <section id="bench" class="bench" aria-labelledby="bench-h" tabindex="-1">
    <h2 id="bench-h">Cache-size bench: one size under both MaxDist rules</h2>
    <div class="bench-grid">
      <div class="size-list" role="group" aria-label="Cache size">
        ${i.map(t=>`<button type="button" class="size" data-size="${t}">${t}% cache</button>`).join("")}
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
        <select id="compare">${i.map(t=>`<option value="${t}">${t}% cache</option>`).join("")}</select>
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
      <p>${u(f(e,"C11").text)}</p>
      <p>${u(f(e,"C12").text)}</p>
      <p>The blocks share cache state across their boundaries, so the interval treats them as approximately independent. Figure 7a values were read by eye from a bar chart.</p>
    </details>
    <details><summary>Evidence</summary>
      <ul class="claims">${e.claims.map(t=>`<li><span class="num">${t.id}</span> ${u(t.text)}</li>`).join("")}</ul>
    </details>
    <details><summary>Sources and licenses</summary>
      <p>Paper: <a href="https://cs.uwaterloo.ca/~kdaudjee/LAC.pdf">LAC, PVLDB, CC BY-NC-ND</a>. Reference simulator: <a href="https://github.com/zeynepsaka/graphs-LAC">graphs-LAC</a>, no license found, read for reference only and not redistributed. Ordered datasets: the authors' Drive folder linked from that repository. Design review signs from unslop by Damir Sokolovsky, CC BY.</p>
    </details>
  </section>`;const $=t=>s.find(n=>n.size===t),l=[...p.querySelectorAll("button.size")],m=p.querySelector("#compare"),g=p.querySelector("#play"),b=p.querySelector("#playstate");function x(){const t=$(a),n=$(o);l.forEach(y=>y.setAttribute("aria-pressed",String(y.dataset.size===a))),p.querySelector("#sheet-h").textContent=`${a}% cache: evidence under both rules`,p.querySelector("#dialbox").innerHTML=L(t,!0,`Mean SET at ${a}% cache: released code rule ${t.set_code}, Section 3.4 rule ${t.set_text}, on a scale from 0 to 1`),p.querySelector("#evidence").innerHTML=D(t),[...m.options].forEach(y=>{y.disabled=y.value===a}),m.value=o,p.querySelector("#compare-out").innerHTML=`<div class="scroll-region" role="region" aria-label="Comparison table" tabindex="0"><table class="cmp"><caption>${a}% against ${o}% cache</caption>
      <thead><tr><th scope="col">Measure</th><th scope="col">${a}%</th><th scope="col">${o}%</th></tr></thead>
      <tbody>
        <tr><th scope="row">Code rule ratio</th><td>${t.ratio_code}</td><td>${n.ratio_code}</td></tr>
        <tr><th scope="row">Section 3.4 rule ratio</th><td>${t.ratio_text}</td><td>${n.ratio_text}</td></tr>
        <tr><th scope="row">Difference D</th><td>${t.diff}</td><td>${n.diff}</td></tr>
        <tr><th scope="row">Mean SET, code rule</th><td>${t.set_code}</td><td>${n.set_code}</td></tr>
        <tr><th scope="row">Mean SET, Section 3.4 rule</th><td>${t.set_text}</td><td>${n.set_text}</td></tr>
      </tbody></table></div>`,E(w,{size:a,compare:o})}function h(t){a=t,o===a&&(o=i.find(n=>n!==a)),x()}l.forEach(t=>t.addEventListener("click",()=>{r.pause(),h(t.dataset.size)})),m.addEventListener("change",()=>{o=m.value,x()});const r=new j(i.length,1200,t=>h(i[t]),t=>{b.textContent=t,g.textContent=t==="playing"?"Pause":"Play the four sizes"});g.hidden=C.matches,b.hidden=C.matches,g.addEventListener("click",()=>{b.textContent==="playing"?r.pause():(a===i[i.length-1]&&r.reset(),r.play())}),p.querySelector("#export").addEventListener("click",()=>{const t=$(a),n=$(o),y=t.faults.gclock?["C1","C2","C3","C4","C5","C6","C7","C8"]:["C1","C2","C3","C4","C5","C6"];q(`lac-case-${a}pct.json`,{case:t,compare_with:n},e,y)}),x()}async function _(){v.setAttribute("aria-busy","true"),v.textContent="Loading saved results",v.hidden=!1,S.hidden=!0;try{const e=await z();if(!Array.isArray(e.cases)||e.cases.length===0)throw new Error("no cases");N(e),p.hidden=!1,p.setAttribute("data-ready",""),v.setAttribute("aria-busy","false"),v.textContent="Saved results loaded"}catch{v.setAttribute("aria-busy","false"),v.textContent="",S.hidden=!1}}document.querySelector("#retry").addEventListener("click",()=>{_()});_();
