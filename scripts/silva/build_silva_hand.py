#!/usr/bin/env python3
"""make-a-viz test run: one chart of how many can't open a 1.37 N·m cap with the dominant vs the other hand.
Reuses the shared page shell and data prep (importing build_silva_options also rebuilds the earlier pages).
Usage: build_silva_hand.py PROJECT_ROOT"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import build_silva_options as O

out = Path(sys.argv[1]) / "vis-data/output"

BODY = """<div class="wrap" style="max-width:860px">
<h1 id="headline"></h1>
<p class="sub">180 healthy adults twisted bottle caps as hard as they could with each hand (Silva 2017). Each row compares how many of
30 people can't open a cap needing 1.37 N·m (the industry target) with their dominant hand vs their other hand, for example when the dominant hand is injured, busy or arthritic.</p>
<style>
.legendbar{display:flex;flex-wrap:wrap;gap:8px 22px;align-items:center;padding:10px 14px;margin:0 0 12px;font-size:12.5px;color:var(--ink2)}
.legendbar .it{display:inline-flex;align-items:center;gap:6px}.legendbar b{color:var(--ink);font-weight:600}
#v{overflow-x:auto} #v svg{min-width:560px}
.hint{display:none;color:var(--muted);font-size:12px;margin:4px 0 0} @media (max-width:640px){.hint{display:block}}
details{margin-top:12px} summary{cursor:pointer;color:var(--ink2);font-size:13px}
table{width:100%;border-collapse:collapse;font-size:12.5px;margin-top:8px}
th{text-align:left;color:var(--ink2);font-weight:500;border-bottom:1px solid var(--line);padding:5px 6px}
td{padding:5px 6px;border-bottom:1px solid var(--grid)} .num{text-align:right;font-variant-numeric:tabular-nums}
</style>
<div class="card legendbar" id="key"></div>
<div class="card"><div id="v"></div><p class="hint">Swipe sideways to see the whole chart →</p></div>
<details><summary>Show all the numbers</summary><div id="tbl"></div></details>
<p class="src">Data: Silva D.C. (2017) <i>Torque Forces on Soft Drinks PET Packaging</i>, Mendeley Data, doi:10.17632/yfmbp363rp.1, CC BY 4.0.
A person's torque = best of 2 tries, averaged over 5 bottles, for each hand. Six ambidextrous people count their stronger hand as dominant.
20 of the 180 were actually stronger with their non-dominant hand. Everyone was healthy, so people with arthritis will do worse.</p>
</div>"""

JS = O.COMMON_JS + r"""
const L=1.37, cant=(G,f)=>G.ppl.filter(p=>f(p)<L).length;
const dom=p=>p.cap, oth=p=>p.capN;
const tot=f=>GROUPS.reduce((s,G)=>s+cant(G,f),0), W56=GROUPS.find(G=>G.g===2&&G.s==="F");
d3.select("#headline").text(`With their other hand, ${cant(W56,oth)} of 30 women aged 56+ can't open a 1.37 N·m cap, up from ${cant(W56,dom)}`);
d3.select("#key").html(`<span class="it"><b>Age group</b> ${AGES.map((a,g)=>`<span class="sw" style="background:var(--a${g})"></span>${a}`).join(" ")}</span>
 <span class="it"><svg width="14" height="14" style="width:14px;height:14px"><circle cx="7" cy="7" r="5" fill="var(--panel)" stroke="var(--ink)" stroke-width="2"/></svg> dominant hand</span>
 <span class="it"><svg width="14" height="14" style="width:14px;height:14px"><circle cx="7" cy="7" r="5.5" fill="var(--ink)"/></svg> other hand</span>`);

const W=780,H=330,M={t:24,r:40,b:44,l:118},s=svg("#v",W,H);
const x=d3.scaleLinear().domain([0,30]).range([M.l,W-M.r]),y=d3.scaleBand().domain(GROUPS.map((G,i)=>i)).range([M.t,H-M.b]).padding(.3);
const yc=i=>y(i)+y.bandwidth()/2;
s.append("g").attr("class","grid").attr("transform",`translate(0,${H-M.b})`).call(d3.axisBottom(x).tickValues([0,5,10,15,20,25,30]).tickSize(-(H-M.t-M.b)).tickFormat(""));
s.append("g").attr("class","axis").attr("transform",`translate(0,${H-M.b})`).call(d3.axisBottom(x).tickValues([0,5,10,15,20,25,30]));
label(s,(W+M.l-M.r)/2,H-6,"People (of 30) who can't open a cap needing 1.37 N·m");
const rows=s.append("g").selectAll("g").data(GROUPS).join("g")
  .on("mousemove",(e,G)=>{const a=cant(G,dom),b=cant(G,oth),md=d3.median(G.ppl,dom),mo=d3.median(G.ppl,oth);
    showTip(e,`<b>${G.name}</b><br>Dominant hand: ${a} of 30 can't open it (median ${md.toFixed(2)} N·m)<br>Other hand: <b>${b} of 30</b> (median ${mo.toFixed(2)} N·m)<br>${b-a>0?`${b-a} more people shut out`:"no change"}`);})
  .on("mouseleave",hideTip);
rows.append("rect").attr("x",0).attr("width",W).attr("y",(G,i)=>y(i)-y.step()*y.paddingInner()/2).attr("height",y.step()).attr("fill","transparent");   // full-row hover target
rows.append("text").attr("class","ptitle").attr("x",M.l-12).attr("y",(G,i)=>yc(i)+4).attr("text-anchor","end").text(G=>G.name);
rows.append("line").attr("x1",G=>x(cant(G,dom))).attr("x2",G=>x(cant(G,oth))).attr("y1",(G,i)=>yc(i)).attr("y2",(G,i)=>yc(i))
  .attr("stroke",G=>`var(--a${G.g})`).attr("stroke-width",3);
rows.append("circle").attr("cx",G=>x(cant(G,dom))).attr("cy",(G,i)=>yc(i)).attr("r",7).attr("fill","var(--panel)").attr("stroke",G=>`var(--a${G.g})`).attr("stroke-width",2.5);
rows.append("circle").attr("cx",G=>x(cant(G,oth))).attr("cy",(G,i)=>yc(i)).attr("r",7).attr("fill",G=>`var(--a${G.g})`).attr("stroke","var(--panel)").attr("stroke-width",1.5);
const halo=sel=>sel.attr("stroke","var(--panel)").attr("stroke-width",4).attr("paint-order","stroke");
rows.append("text").attr("class","lbl").attr("x",G=>x(cant(G,dom))-12).attr("y",(G,i)=>yc(i)+4).attr("text-anchor","end").call(halo).text(G=>cant(G,dom));
rows.append("text").attr("class","lbl").attr("x",G=>x(cant(G,oth))+12).attr("y",(G,i)=>yc(i)+4).call(halo).text(G=>cant(G,oth));

const T=d3.select("#tbl").append("table");
T.append("thead").html(`<tr><th>Group</th><th class="num">Can't open · dominant</th><th class="num">Can't open · other hand</th><th class="num">More shut out</th><th class="num">Median torque · dominant</th><th class="num">Median · other</th></tr>`);
T.append("tbody").selectAll("tr").data(GROUPS).join("tr").html(G=>`<td><span class="sw" style="background:var(--a${G.g})"></span>${G.name}</td>
  <td class="num">${cant(G,dom)} / 30</td><td class="num">${cant(G,oth)} / 30</td><td class="num">+${cant(G,oth)-cant(G,dom)}</td>
  <td class="num">${d3.median(G.ppl,dom).toFixed(2)} N·m</td><td class="num">${d3.median(G.ppl,oth).toFixed(2)} N·m</td>`);
"""
(out / "silva-torque-other-hand.html").write_text(O.B.page("Other Hand Torque", BODY + O.EXTRA_CSS, JS), encoding="utf-8")
print("wrote silva-torque-other-hand.html")
