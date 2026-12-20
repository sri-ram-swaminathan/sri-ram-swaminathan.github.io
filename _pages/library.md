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

<p class="lib-meta">Papers and the topics they share. Drag, zoom, click a paper to open it or a topic to filter.</p>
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
  const ink = getComputedStyle(document.body).color;
  const accent = getComputedStyle(document.querySelector(".page__content a") || document.body).color;
  const faint = "#e0e0e0";
  const tags = [...new Set(papers.flatMap(p => p.tags))];
  const nodes = [
    ...papers.map(p => ({ id: "p" + p.id, pid: p.id, type: "paper", label: p.title })),
    ...tags.map(t => ({ id: "t" + t, tag: t, type: "tag", label: "#" + t, deg: papers.filter(p => p.tags.includes(t)).length })),
  ];
  const links = papers.flatMap(p => p.tags.map(t => ({ source: "p" + p.id, target: "t" + t })));
  const on = n => n.type === "paper" ? state.shown.has(n.pid) : papers.some(p => state.shown.has(p.id) && p.tags.includes(n.tag));
  let fitted = false, hover = null;
  const near = n => hover && (n === hover || links.some(l => (l.source.id ?? l.source) === hover.id && (l.target.id ?? l.target) === n.id || (l.target.id ?? l.target) === hover.id && (l.source.id ?? l.source) === n.id));
  const graph = ForceGraph()(el)
    .width(el.clientWidth).height(el.clientHeight)
    .backgroundColor("rgba(0,0,0,0)")
    .graphData({ nodes, links })
    .autoPauseRedraw(false)
    .cooldownTicks(120)
    .linkColor(() => faint)
    .nodeLabel(n => n.type === "paper" ? n.label : "")
    .onNodeHover(n => { hover = n; el.style.cursor = n ? "pointer" : ""; })
    .nodeCanvasObject((n, ctx, s) => {
      const r = n.type === "paper" ? 5 : 2.5 + Math.min(n.deg, 6);
      ctx.beginPath(); ctx.arc(n.x, n.y, r, 0, 2 * Math.PI);
      ctx.fillStyle = !on(n) ? faint : n.type === "paper" ? ink : accent;
      ctx.fill();
      if (near(n) || (n.type === "tag" ? n.deg >= 2 || s > 2.2 : s > 2.2)) {
        const text = n.label.length > 32 ? n.label.slice(0, 30) + "…" : n.label;
        ctx.font = `${11 / s}px sans-serif`;
        ctx.textAlign = "center";
        ctx.fillStyle = on(n) ? "#7a8288" : faint;
        ctx.fillText(text, n.x, n.y + r + 11 / s);
      }
    })
    .nodePointerAreaPaint((n, color, ctx) => { ctx.fillStyle = color; ctx.beginPath(); ctx.arc(n.x, n.y, 8, 0, 2 * Math.PI); ctx.fill(); })
    .onNodeClick(n => {
      if (n.type === "tag") return toggleTag(n.tag);
      const d = $("lib-" + n.pid); if (!d) return;
      d.open = true; d.scrollIntoView({ behavior: "smooth", block: "center" });
    })
    .onEngineStop(() => { if (!fitted) { fitted = true; graph.zoomToFit(400, 40); } });
  graph.d3Force("charge").strength(-450);
  graph.d3Force("link").distance(70);
  addEventListener("resize", () => graph.width(el.clientWidth));
})();
</script>
