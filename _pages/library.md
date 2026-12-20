---
title: "Library"
layout: single
permalink: /library/
author_profile: false
---

Memorable machine learning and AI research papers I've read, along with their abstracts and the main lessons I learned. Full books and non-fiction live on [StoryGraph](https://app.thestorygraph.com/profile/sriramreads){:target="_blank"}.

<a class="btn btn--primary btn--small" href="https://github.com/sri-ram-swaminathan/sri-ram-swaminathan.github.io/issues/new?template=add-paper.yml">+ Add paper</a>

<style>
  .lib-controls { display:flex; gap:.5em; margin:1.5em 0 .75em; }
  .lib-controls input { flex:1; margin:0; }
  .lib-controls select { width:auto; margin:0; }
  .lib-tags { display:flex; flex-wrap:wrap; gap:.35em; margin-bottom:1em; font-size:.75em; }
  .lib-tag { cursor:pointer; border:1px solid #d0d0d0; border-radius:4px; padding:0 .5em; user-select:none; }
  .lib-tag.on { background:#494e52; border-color:#494e52; color:#fff; }
  .lib-count { font-size:.75em; color:#7a8288; margin-bottom:.5em; }
  .lib-item { border-top:1px solid #f2f3f3; }
  .lib-item summary { list-style:none; cursor:pointer; display:grid; grid-template-columns:7.5em 1fr; gap:.25em 1em; padding:.9em 0; }
  .lib-item summary::-webkit-details-marker { display:none; }
  .lib-date { font-size:.8em; color:#7a8288; padding-top:.15em; }
  .lib-title { font-weight:bold; }
  .lib-meta { font-size:.75em; color:#7a8288; }
  .lib-body { margin-left:8.5em; padding-bottom:1em; font-size:.9em; }
  .lib-body h4 { margin:.75em 0 .25em; font-size:.75em; text-transform:uppercase; letter-spacing:.05em; color:#7a8288; }
  .lib-body p { margin:0; white-space:pre-wrap; }
  @media (max-width:600px) { .lib-item summary { grid-template-columns:1fr; } .lib-body { margin-left:0; } }
  #lib-legend i { display:inline-block; width:.7em; height:.7em; border-radius:50%; margin-right:.4em; }
  #lib-graph { border:1px solid #f2f3f3; border-radius:4px; height:520px; overflow:hidden; }
</style>

<div class="lib-controls">
  <input id="lib-q" type="search" placeholder="Search titles, abstracts, notes…">
  <select id="lib-sort">
    <option value="read">Date read</option>
    <option value="year">Year</option>
  </select>
</div>
<div class="lib-tags" id="lib-tags"></div>
<div class="lib-count" id="lib-count"></div>
<div id="lib-list"></div>

## Map

<p class="lib-meta">Each dot is a paper, coloured by area. Hover to see its topics, click to open it.</p>
<div class="lib-meta" id="lib-legend" style="display:flex;flex-wrap:wrap;gap:.4em 1.2em;margin-bottom:.5em"></div>
<div id="lib-graph"></div>

<script src="https://cdn.jsdelivr.net/npm/force-graph@1"></script>
<script>
(function () {
  const papers = {{ site.data.papers | jsonify }}.map(p => ({ ...p, tags: p.tags || [] }));
  const $ = id => document.getElementById(id);
  const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;", "'":"&#39;" }[c]));
  const dmy = iso => iso ? iso.split("-").reverse().join("-") : "";
  const state = { q: "", sort: "read", tags: new Set(), shown: new Set() };
  function render() {
    const q = state.q.toLowerCase();
    const key = { read: p => p.read || "", year: p => p.year || 0 }[state.sort];
    const list = papers.filter(p =>
      [...state.tags].every(t => p.tags.includes(t)) &&
      (!q || [p.title, p.authors, p.abstract, p.learnings, p.tags.join(" ")].join(" ").toLowerCase().includes(q))
    ).sort((a, b) => (key(b) > key(a)) - (key(b) < key(a)));
    state.shown = new Set(list.map(p => p.id));
    const allTags = [...new Set(papers.flatMap(p => p.tags))].sort();
    $("lib-tags").innerHTML = allTags.map(t => `<span class="lib-tag ${state.tags.has(t) ? "on" : ""}" data-t="${esc(t)}">${esc(t)}</span>`).join("");
    $("lib-count").textContent = `${list.length} of ${papers.length} papers`;
    $("lib-list").innerHTML = list.map(p => `
      <details class="lib-item" id="lib-${p.id}">
        <summary>
          <div class="lib-date">${dmy(p.read)}</div>
          <div>
            <div class="lib-title">${esc(p.title)}</div>
            <div class="lib-meta">${esc(p.authors)}${p.year ? " · " + p.year : ""}</div>
            <div class="lib-meta">${p.tags.map(t => "#" + esc(t)).join(" ")}</div>
          </div>
        </summary>
        <div class="lib-body">
          ${p.abstract ? `<h4>Abstract</h4><p>${esc(p.abstract)}</p>` : ""}
          ${p.learnings ? `<h4>What I learnt</h4><p>${esc(p.learnings)}</p>` : ""}
          ${p.url ? `<p style="margin-top:.75em"><a href="${esc(p.url)}" target="_blank" rel="noopener">Read paper →</a></p>` : ""}
        </div>
      </details>`).join("");
  }
  function toggleTag(t) { state.tags.has(t) ? state.tags.delete(t) : state.tags.add(t); render(); }
  $("lib-q").oninput = e => { state.q = e.target.value; render(); };
  $("lib-sort").onchange = e => { state.sort = e.target.value; render(); };
  $("lib-tags").onclick = e => e.target.dataset.t && toggleTag(e.target.dataset.t);
  render();
  if (typeof ForceGraph === "undefined") return;
  const el = $("lib-graph");
  const faint = "#e0e0e0";
  const AREAS = [
    { name: "Remote sensing", color: "#2a9d6f", tags: ["remote-sensing","crop-yield","crop-type-classification","canopy-height","biodiversity","tree-species","agriculture","forestry","sentinel-2","sar"] },
    { name: "World models & robotics", color: "#e07a2f", tags: ["world-models","robotics","reinforcement-learning","dreamer","subgoals","generalist-policies","imagination-training","offline-rl"] },
    { name: "Time series", color: "#8e5cc2", tags: ["time-series","event-prediction","survival-analysis"] },
    { name: "LLMs & agents", color: "#3b82c4", tags: ["llms","agents","harness-optimization","task-decomposition","fine-tuning","legal-ai"] },
  ];
  const OTHER = { name: "Other", color: "#8a949a", tags: [] };
  const areaOf = p => AREAS.map(a => [a, p.tags.filter(t => a.tags.includes(t)).length]).reduce((m, x) => x[1] > m[1] ? x : m, [OTHER, 0])[0];
  $("lib-legend").innerHTML = [...new Set(papers.map(areaOf))].map(a => `<span><i style="background:${a.color}"></i>${esc(a.name)}</span>`).join("");
  const nodes = papers.map(p => ({ id: p.id, area: areaOf(p), title: p.title, tags: p.tags }));
  const links = [];
  nodes.forEach((a, i) => nodes.slice(i + 1).forEach(b => {
    const shared = a.tags.filter(t => b.tags.includes(t)).length;
    if (shared >= 2 || (shared >= 1 && a.area === b.area)) links.push({ source: a.id, target: b.id });
  }));
  const on = n => state.shown.has(n.id);
  let fitted = false;
  const graph = ForceGraph()(el)
    .width(el.clientWidth).height(el.clientHeight)
    .backgroundColor("rgba(0,0,0,0)")
    .graphData({ nodes, links })
    .autoPauseRedraw(false)
    .cooldownTicks(120)
    .linkColor(() => faint)
    .nodeRelSize(6)
    .nodeColor(n => on(n) ? n.area.color : faint)
    .nodeLabel(n => `<div style="font:12px sans-serif;max-width:260px"><b>${esc(n.title)}</b><br><span style="color:${n.area.color}">${esc(n.area.name)}</span><br>${n.tags.map(t => "#" + esc(t)).join(" ")}</div>`)
    .onNodeHover(n => { el.style.cursor = n ? "pointer" : ""; })
    .onNodeClick(n => {
      const d = $("lib-" + n.id); if (!d) return;
      d.open = true; d.scrollIntoView({ behavior: "smooth", block: "center" });
    })
    .onEngineStop(() => { if (!fitted) { fitted = true; graph.zoomToFit(400, 40); } });
  graph.d3Force("charge").strength(-250);
  graph.d3Force("link").distance(50);
  addEventListener("resize", () => graph.width(el.clientWidth));
})();
</script>
