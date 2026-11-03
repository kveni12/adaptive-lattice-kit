#!/usr/bin/env python3
"""Build the Silva cap-torque sketches and dashboard as self-contained HTML (data + D3 inlined).
Usage: build_silva.py PROJECT_ROOT"""
import csv, json, sys, collections
from pathlib import Path

root = Path(sys.argv[1])
d3 = (root / "vis-data/lib/d3.v7.min.js").read_text(encoding="utf-8")
tidy = root / "accessible-cosmetic-packaging/data/silva-pet-torque/opening_torque_tidy.csv"
out = root / "vis-data/output"

best = collections.defaultdict(float)
meta = {}
for r in csv.DictReader(open(tidy, encoding="utf-8")):
    k = (r["participant"], r["model"], r["hand"])
    best[k] = max(best[k], float(r["torque_nm"]))
    meta[r["participant"]] = r

people = []
for p, m in meta.items():
    dom = m["hand_dominance"]
    def pick(model, which):
        if dom == "ambidextrous":  # no dominant hand: best hand counts as dominant, other as non-dominant
            a, b = best[(p, model, "right")], best[(p, model, "left")]
            return max(a, b) if which == "dom" else min(a, b)
        h = dom if which == "dom" else ("left" if dom == "right" else "right")
        return best[(p, model, h)]
    people.append(dict(id=p, g=["18-29", "30-55", "56+"].index(m["age_group"]), s=m["sex"], age=int(m["age"]),
                       hd=dom, dom=[round(pick(x, "dom"), 3) for x in "ABCDE"],
                       non=[round(pick(x, "non"), 3) for x in "ABCDE"]))
DATA = json.dumps(people, separators=(",", ":"))

STYLE = """
:root{color-scheme:light;--bg:#fcfcfb;--panel:#fff;--ink:#0b0b0b;--ink2:#52514e;--muted:#8a8984;--grid:#e9e8e3;--line:#d6d5cf;
--a0:#86b6ef;--a1:#2a78d6;--a2:#104281;--lim:#0b0b0b;--sel:#0b0b0b}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){color-scheme:dark;--bg:#1a1a19;--panel:#222221;--ink:#f0efec;--ink2:#c3c2b7;
--muted:#8f8e86;--grid:#30302d;--line:#44443f;--a0:#184f95;--a1:#3987e5;--a2:#9ec5f4;--lim:#f0efec;--sel:#f0efec}}
:root[data-theme="dark"]{color-scheme:dark;--bg:#1a1a19;--panel:#222221;--ink:#f0efec;--ink2:#c3c2b7;--muted:#8f8e86;--grid:#30302d;
--line:#44443f;--a0:#184f95;--a1:#3987e5;--a2:#9ec5f4;--lim:#f0efec;--sel:#f0efec}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.45 -apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif}
.wrap{max-width:1180px;margin:0 auto;padding:24px 16px 48px}
h1{font-size:24px;line-height:1.25;margin:0 0 6px} h2{font-size:16px;margin:0 0 2px}
.sub{color:var(--ink2);margin:0 0 16px;max-width:860px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:14px 14px 10px;min-width:0}
.note{color:var(--ink2);font-size:12.5px;margin:2px 0 8px}
.src{color:var(--muted);font-size:12px;margin-top:18px}
svg{display:block;width:100%;height:auto;overflow:visible}
.axis text{fill:var(--ink2);font-size:11px}.axis path,.axis line{stroke:var(--line)}
.grid line{stroke:var(--grid)}.grid path{display:none}
.alabel{fill:var(--ink2);font-size:11.5px}.ptitle{fill:var(--ink);font-size:12.5px;font-weight:600}
.lbl{fill:var(--ink);font-size:11.5px;font-weight:600}
.f0{fill:var(--a0)}.f1{fill:var(--a1)}.f2{fill:var(--a2)}.k0{stroke:var(--a0)}.k1{stroke:var(--a1)}.k2{stroke:var(--a2)}
.limline{stroke:var(--lim);stroke-width:2;stroke-dasharray:6 3}.limtxt{fill:var(--lim);font-size:11px;font-weight:600}
.tip{position:fixed;pointer-events:none;background:var(--panel);color:var(--ink);border:1px solid var(--line);border-radius:8px;
padding:8px 10px;font-size:12.5px;box-shadow:0 4px 14px rgba(0,0,0,.15);opacity:0;max-width:320px;z-index:9}
.sw{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:6px;vertical-align:-1px}
"""

def page(title, body, script):
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><style>{STYLE}</style></head>
<body>{body}<div class="tip" id="tip"></div>
<script>{d3}</script>
<script>
const P={DATA};
const AGES=["18–29","30–55","56+"], SEX={{F:"Women",M:"Men"}};
const LIMITS=[{{v:1.1,name:"Arthritis Australia",what:"caps above 1.1 N·m often exceed frail, elderly and arthritic users"}},
  {{v:1.37,name:"Industry target",what:"max industry target for a ROPP closure (Yoxall 2004)"}},
  {{v:1.8,name:"Korean regulation max",what:"top of the 0.70–1.80 N·m range Korean rules allow"}}];
const mean=a=>a.reduce((s,x)=>s+x,0)/a.length;
P.forEach(p=>{{p.cap=mean(p.dom);p.capN=mean(p.non);}});  // typical-bottle capability: mean over 5 bottles of best trial
const tip=d3.select("#tip");
function showTip(ev,html){{tip.html(html).style("opacity",1);const w=tip.node().offsetWidth,h=tip.node().offsetHeight;
  let x=ev.clientX+14,y=ev.clientY+14;if(x+w>innerWidth-8)x=ev.clientX-w-14;if(y+h>innerHeight-8)y=ev.clientY-h-14;
  tip.style("left",x+"px").style("top",y+"px");}}
function hideTip(){{tip.style("opacity",0);}}
const pct=x=>d3.format(".0%")(x);
const grp=(g,s)=>P.filter(p=>p.g===g&&p.s===s);
const shareBelow=(arr,L,f=p=>p.cap)=>arr.filter(p=>f(p)<L).length/arr.length;
{script}
</script></body></html>"""

# ------------------------------------------------------------------ sketches
SK_BODY = """<div class="wrap">
<h1>Sketches: who can't twist a cap open hard enough?</h1>
<p class="sub">Three different charts for one question. Data: 180 healthy adults (Silva 2017), best of two tries with the dominant hand, averaged over five 2 L PET bottles.
Reference limit here: <b>1.37 N·m</b>, the industry max target.</p>
<div class="card"><h2>A · Bars: share of each group below 1.37 N·m</h2>
<p class="note"><b>Shows well:</b> one number per group, easy to compare, zero baseline. <b>Hides:</b> everything about the limit choice: move the limit and every bar changes,
and it doesn't show how far short people fall.</p><div id="a"></div></div><br>
<div class="card"><h2>B · Cumulative curves: share of each group who can't reach a given torque</h2>
<p class="note"><b>Shows well:</b> the answer for <i>every</i> limit at once. Read up from any limit to see the share who fall short. <b>Hides:</b> individual people; it takes a moment to learn to read.</p>
<div id="b"></div></div><br>
<div class="card"><h2>C · Every person: torque against age</h2>
<p class="note"><b>Shows well:</b> real people, the spread within an age group, and the overlap between sexes. <b>Hides:</b> shares are hard to count by eye; the 56+ band is wide (55–87).</p>
<div id="c"></div></div>
<p class="note" style="margin-top:14px"><b>Recommendation:</b> B carries the answer (it works for any limit). Keep C to make it about people. Turn A into tiles and a table rather than a chart.</p>
<p class="src">Data: Silva D.C. (2017) Torque Forces on Soft Drinks PET Packaging, Mendeley Data, doi:10.17632/yfmbp363rp.1, CC BY 4.0.</p></div>"""

SK_JS = r"""
const L=1.37, W=1120;
// A
{const H=260,M={t:16,r:16,b:40,l:48},s=d3.select("#a").append("svg").attr("viewBox",`0 0 ${W} ${H}`);
 const cats=[];["F","M"].forEach(sx=>[0,1,2].forEach(g=>cats.push({g,sx,v:shareBelow(grp(g,sx),L)})));
 const x=d3.scaleBand().domain(cats.map((c,i)=>i)).range([M.l,W-M.r]).padding(.3),y=d3.scaleLinear().domain([0,1]).range([H-M.b,M.t]);
 s.append("g").attr("class","grid").attr("transform",`translate(${M.l},0)`).call(d3.axisLeft(y).ticks(5).tickSize(-(W-M.l-M.r)).tickFormat(""));
 s.append("g").attr("class","axis").attr("transform",`translate(${M.l},0)`).call(d3.axisLeft(y).ticks(5).tickFormat(d3.format(".0%")));
 s.append("g").attr("class","axis").attr("transform",`translate(0,${H-M.b})`).call(d3.axisBottom(x).tickFormat(i=>`${SEX[cats[i].sx]} ${AGES[cats[i].g]}`));
 s.selectAll("rect.b").data(cats).join("rect").attr("class",c=>"f"+c.g).attr("x",(c,i)=>x(i)).attr("width",x.bandwidth()).attr("y",c=>y(c.v)).attr("height",c=>y(0)-y(c.v)).attr("rx",3);
 s.selectAll("text.v").data(cats).join("text").attr("class","lbl").attr("text-anchor","middle").attr("x",(c,i)=>x(i)+x.bandwidth()/2).attr("y",c=>y(c.v)-5).text(c=>pct(c.v));}
// B
{const H=300,M={t:24,r:16,b:40,l:48},pw=(W-M.l-M.r-40)/2,s=d3.select("#b").append("svg").attr("viewBox",`0 0 ${W} ${H}`);
 ["F","M"].forEach((sx,k)=>{const x0=M.l+k*(pw+40),x=d3.scaleLinear().domain([0.5,3.2]).range([x0,x0+pw]),y=d3.scaleLinear().domain([0,1]).range([H-M.b,M.t]);
  s.append("g").attr("class","grid").attr("transform",`translate(${x0},0)`).call(d3.axisLeft(y).ticks(5).tickSize(-pw).tickFormat(""));
  s.append("g").attr("class","axis").attr("transform",`translate(${x0},0)`).call(d3.axisLeft(y).ticks(5).tickFormat(d3.format(".0%")));
  s.append("g").attr("class","axis").attr("transform",`translate(0,${H-M.b})`).call(d3.axisBottom(x).ticks(6));
  s.append("text").attr("class","ptitle").attr("x",x0).attr("y",12).text(SEX[sx]);
  s.append("text").attr("class","alabel").attr("x",x0+pw/2).attr("y",H-6).attr("text-anchor","middle").text("Torque the person can apply (N·m)");
  s.append("line").attr("class","limline").attr("x1",x(L)).attr("x2",x(L)).attr("y1",M.t).attr("y2",H-M.b);
  [0,1,2].forEach(g=>{const v=grp(g,sx).map(p=>p.cap).sort(d3.ascending),pts=[[0.5,0],...v.map((c,i)=>[c,(i+1)/v.length]),[3.2,1]];
   s.append("path").attr("fill","none").attr("class","k"+g).attr("stroke-width",2).attr("d",d3.line().curve(d3.curveStepAfter).x(d=>x(d[0])).y(d=>y(d[1]))(pts));});});}
// C
{const H=300,M={t:16,r:16,b:40,l:48},s=d3.select("#c").append("svg").attr("viewBox",`0 0 ${W} ${H}`);
 const x=d3.scaleLinear().domain([15,90]).range([M.l,W-M.r]),y=d3.scaleLinear().domain([0,3.4]).range([H-M.b,M.t]);
 s.append("g").attr("class","grid").attr("transform",`translate(${M.l},0)`).call(d3.axisLeft(y).ticks(6).tickSize(-(W-M.l-M.r)).tickFormat(""));
 s.append("g").attr("class","axis").attr("transform",`translate(${M.l},0)`).call(d3.axisLeft(y).ticks(6));
 s.append("g").attr("class","axis").attr("transform",`translate(0,${H-M.b})`).call(d3.axisBottom(x));
 s.append("text").attr("class","alabel").attr("x",(W+M.l)/2).attr("y",H-6).attr("text-anchor","middle").text("Age (years)  ·  ● women  ▲ men");
 s.append("line").attr("class","limline").attr("x1",M.l).attr("x2",W-M.r).attr("y1",y(L)).attr("y2",y(L));
 s.selectAll("path.p").data(P).join("path").attr("class",p=>"f"+p.g).attr("stroke","var(--panel)").attr("fill-opacity",.85)
  .attr("d",p=>d3.symbol(p.s==="F"?d3.symbolCircle:d3.symbolTriangle,60)()).attr("transform",p=>`translate(${x(p.age)},${y(p.cap)})`);}
"""
(out / "silva-torque-sketches.html").write_text(page("Cap Torque Sketches", SK_BODY, SK_JS), encoding="utf-8")

# ------------------------------------------------------------------ dashboard
DB_BODY = """<div class="wrap">
<h1>Most women can't twist a cap as hard as the rules allow</h1>
<p class="sub">180 healthy adults twisted the caps of five 2-litre bottles as hard as they could (Silva 2017). Pick a cap-opening limit below. Every view shows who
can't produce that much torque with their dominant hand, and how much help they would need. Read the tiles, then the curves, then the people, then the bottles.</p>
<style>
.bar{display:flex;flex-wrap:wrap;gap:10px 16px;align-items:center;margin:0 0 14px}
.seg{display:inline-flex;border:1px solid var(--line);border-radius:8px;overflow:hidden;flex-wrap:wrap}
.seg button{background:var(--panel);color:var(--ink);border:0;border-left:1px solid var(--line);padding:6px 12px;font:inherit;cursor:pointer}
.seg button:first-child{border-left:0}.seg button[aria-pressed="true"]{background:var(--ink);color:var(--bg)}
.legend{display:flex;gap:12px;flex-wrap:wrap;color:var(--ink2);font-size:12.5px}
.tiles{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-bottom:12px}
.tile{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:12px 14px}
.tile .k{color:var(--ink2);font-size:12.5px}.tile .v{font-size:28px;font-weight:650}.tile .v small{font-size:13px;font-weight:500;color:var(--ink2)}
.g2{display:grid;grid-template-columns:3fr 2fr;gap:12px;margin-bottom:12px}
table{width:100%;border-collapse:collapse;font-size:12.5px}
th{text-align:left;color:var(--ink2);font-weight:500;border-bottom:1px solid var(--line);padding:5px 6px}
td{padding:5px 6px;border-bottom:1px solid var(--grid)} .num{text-align:right;font-variant-numeric:tabular-nums}
tbody tr{cursor:pointer} tbody tr:hover,tbody tr.on{background:var(--grid)}
@media (max-width:860px){.g2{grid-template-columns:1fr}.tiles{grid-template-columns:1fr}}
</style>
<div class="bar"><span>Cap-opening limit:</span><div class="seg" id="filter" role="group" aria-label="Choose a cap-opening torque limit"></div>
<span class="note" id="limwhat" style="margin:0"></span></div>
<div class="tiles" id="tiles"></div>
<div class="g2">
 <div class="card"><h2>1 · Share of each group who can't reach a given torque</h2>
 <p class="note">Read up from the dashed line: that's the share who fall short of the limit. Further right = stronger. Click a line or table row to follow one group.</p>
 <div class="legend" id="legend"></div><div id="v1"></div></div>
 <div class="card"><h2>2 · Each person, by age</h2>
 <p class="note">● women ▲ men. Below the dashed line = can't reach the limit. Hover for that person's five bottles.</p><div id="v2"></div></div>
</div>
<div class="g2">
 <div class="card"><h2 id="v3t">3 · How much stronger each group needs to be</h2>
 <p class="note">The torque boost an opener or grip aid must give so that 95% of the group reach the limit (limit ÷ the group's 5th percentile). Hatched = already enough.</p><div id="v3"></div></div>
 <div class="card"><h2 id="v4t"></h2><p class="note">The same people on each bottle design. Bottle shape changes how hard people can twist, because the other hand grips the body.</p><div id="v4"></div></div>
</div>
<div class="card"><h2>All groups</h2><div id="tbl"></div></div>
<p class="src">Data: Silva D.C. (2017) <i>Torque Forces on Soft Drinks PET Packaging</i>, Mendeley Data, doi:10.17632/yfmbp363rp.1, CC BY 4.0: 180 adults (30 per age × sex group),
5 bottle models, both hands, 2 tries each. A person's torque = best of 2 tries, averaged over the 5 bottles. Everyone was healthy (no musculoskeletal symptoms in the past 12 months), so people with
arthritis will do worse. Limits from the project's literature table (analysis/opening_torque_dataset.csv). The "56+" sheet includes one 55-year-old.</p>
</div>"""

DB_JS = r"""
let L=1.37, sel={g:2,s:"F"};
const isSel=(g,s)=>sel&&sel.g===g&&sel.s===s;
d3.select("#filter").selectAll("button").data(LIMITS).join("button").text(d=>`${d.v} N·m · ${d.name}`)
  .on("click",(e,d)=>{L=d.v;update();});
d3.select("#legend").html(AGES.map((a,g)=>`<span><span class="sw" style="background:var(--a${g})"></span>${a}</span>`).join("")+
  `<span><svg width="18" height="10" style="display:inline;width:18px;vertical-align:0"><line x1="0" x2="18" y1="5" y2="5" class="limline"/></svg> limit</span>`);
function select(g,s){sel=(sel&&sel.g===g&&sel.s===s)?null:{g,s};update();}

// ---- View 1: cumulative curves, women | men
const W1=660,H1=300,M1={t:22,r:12,b:40,l:44},gap1=28,pw=(W1-M1.l-M1.r-gap1)/2;
const s1=d3.select("#v1").append("svg").attr("viewBox",`0 0 ${W1} ${H1}`);
const y1=d3.scaleLinear().domain([0,1]).range([H1-M1.b,M1.t]);
const pan1=["F","M"].map((sx,k)=>{const x0=M1.l+k*(pw+gap1),x=d3.scaleLinear().domain([0.5,3.2]).range([x0,x0+pw]);
  s1.append("g").attr("class","grid").attr("transform",`translate(${x0},0)`).call(d3.axisLeft(y1).ticks(5).tickSize(-pw).tickFormat(""));
  s1.append("g").attr("class","axis").attr("transform",`translate(${x0},0)`).call(d3.axisLeft(y1).ticks(5).tickFormat(k?"":d3.format(".0%")));
  s1.append("g").attr("class","axis").attr("transform",`translate(0,${H1-M1.b})`).call(d3.axisBottom(x).ticks(5));
  s1.append("text").attr("class","ptitle").attr("x",x0).attr("y",12).text(SEX[sx]);
  const lim=s1.append("g");
  const lines=[0,1,2].map(g=>{const v=grp(g,sx).map(p=>p.cap).sort(d3.ascending),pts=[[0.5,0],...v.map((c,i)=>[c,(i+1)/v.length]),[3.2,1]];
    const path=s1.append("path").attr("fill","none").attr("class","k"+g).attr("stroke-width",2).attr("d",d3.line().curve(d3.curveStepAfter).x(d=>x(d[0])).y(d=>y1(d[1]))(pts));
    const hit=s1.append("path").attr("fill","none").attr("stroke","transparent").attr("stroke-width",12).attr("d",path.attr("d")).style("cursor","pointer")
      .on("click",()=>select(g,sx))
      .on("mousemove",e=>{const t=x.invert(d3.pointer(e)[0]);showTip(e,`<b>${SEX[sx]} ${AGES[g]}</b><br>${pct(shareBelow(grp(g,sx),t))} can't reach ${t.toFixed(2)} N·m`);})
      .on("mouseleave",hideTip);
    return {g,path};});
  return {sx,x,lim,lines};});
s1.append("text").attr("class","alabel").attr("x",(W1+M1.l)/2).attr("y",H1-6).attr("text-anchor","middle").text("Torque the person can apply (N·m)");

// ---- View 2: people by age, women | men
const W2=440,H2=300,M2={t:22,r:10,b:40,l:40},gap2=20,pw2=(W2-M2.l-M2.r-gap2)/2;
const s2=d3.select("#v2").append("svg").attr("viewBox",`0 0 ${W2} ${H2}`);
const y2=d3.scaleLinear().domain([0,3.4]).range([H2-M2.b,M2.t]);
const pan2=["F","M"].map((sx,k)=>{const x0=M2.l+k*(pw2+gap2),x=d3.scaleLinear().domain([15,90]).range([x0,x0+pw2]);
  s2.append("g").attr("class","grid").attr("transform",`translate(${x0},0)`).call(d3.axisLeft(y2).ticks(6).tickSize(-pw2).tickFormat(""));
  s2.append("g").attr("class","axis").attr("transform",`translate(${x0},0)`).call(d3.axisLeft(y2).ticks(6).tickFormat(k?"":d3.format(".1f")));
  s2.append("g").attr("class","axis").attr("transform",`translate(0,${H2-M2.b})`).call(d3.axisBottom(x).ticks(4));
  s2.append("text").attr("class","ptitle").attr("x",x0).attr("y",12).text(SEX[sx]);
  return {sx,x,lim:s2.append("line").attr("class","limline")};});
s2.append("text").attr("class","alabel").attr("transform","rotate(-90)").attr("x",-(H2-M2.b+M2.t)/2).attr("y",11).attr("text-anchor","middle").text("Torque (N·m)");
s2.append("text").attr("class","alabel").attr("x",(W2+M2.l)/2).attr("y",H2-6).attr("text-anchor","middle").text("Age (years)");
const dots=s2.append("g").selectAll("path").data(P).join("path").attr("class",p=>"f"+p.g).attr("stroke","var(--panel)").attr("stroke-width",1)
  .attr("d",p=>d3.symbol(p.s==="F"?d3.symbolCircle:d3.symbolTriangle,54)())
  .attr("transform",p=>{const pn=pan2[p.s==="F"?0:1];return `translate(${pn.x(p.age)},${y2(p.cap)})`;})
  .style("cursor","pointer").on("click",(e,p)=>select(p.g,p.s))
  .on("mousemove",(e,p)=>showTip(e,`<b>${p.s==="F"?"Woman":"Man"}, ${p.age}</b> · ${p.hd==="ambidextrous"?"ambidextrous":p.hd+"-handed"}<br>
     Typical torque <b>${p.cap.toFixed(2)} N·m</b> (other hand ${p.capN.toFixed(2)})<br>Bottles A–E: ${p.dom.map(v=>v.toFixed(2)).join(" · ")}<br>
     ${p.cap<L?`<b>Can't reach ${L} N·m</b>, needs ×${(L/p.cap).toFixed(2)}`:`Reaches ${L} N·m`}`)).on("mouseleave",hideTip);

// ---- View 3: boost needed per group
const W3=660,H3=250,M3={t:14,r:60,b:24,l:110};
const s3=d3.select("#v3").append("svg").attr("viewBox",`0 0 ${W3} ${H3}`);
const defs=s3.append("defs").append("pattern").attr("id","hatch").attr("width",6).attr("height",6).attr("patternUnits","userSpaceOnUse").attr("patternTransform","rotate(45)");
defs.append("line").attr("x1",0).attr("y1",0).attr("x2",0).attr("y2",6).attr("stroke","var(--muted)").attr("stroke-width",1.5);
const rows3=[];["F","M"].forEach(sx=>[2,1,0].forEach(g=>rows3.push({g,sx})));
const yb=d3.scaleBand().domain(rows3.map((r,i)=>i)).range([M3.t,H3-M3.b]).paddingInner(.28);
const xb=d3.scaleLinear().domain([1,2.4]).range([M3.l,W3-M3.r]);
s3.append("g").attr("class","grid").attr("transform",`translate(0,${H3-M3.b})`).call(d3.axisBottom(xb).ticks(7).tickSize(-(H3-M3.t-M3.b)).tickFormat(""));
s3.append("g").attr("class","axis").attr("transform",`translate(0,${H3-M3.b})`).call(d3.axisBottom(xb).ticks(7).tickFormat(d=>"×"+d3.format(".1f")(d)));
s3.append("g").attr("class","axis").attr("transform",`translate(${M3.l},0)`).call(d3.axisLeft(yb).tickSize(0).tickFormat(i=>`${SEX[rows3[i].sx]} ${AGES[rows3[i].g]}`)).select("path").remove();
const bars3=s3.append("g").selectAll("g").data(rows3).join("g").style("cursor","pointer").on("click",(e,r)=>select(r.g,r.sx));
bars3.append("rect").attr("class","bar").attr("y",(r,i)=>yb(i)).attr("height",yb.bandwidth()).attr("rx",3);
bars3.append("text").attr("class","lbl").attr("y",(r,i)=>yb(i)+yb.bandwidth()/2+4);

// ---- View 4: bottles for the selected group
const W4=440,H4=250,M4={t:14,r:10,b:40,l:44};
const s4=d3.select("#v4").append("svg").attr("viewBox",`0 0 ${W4} ${H4}`);
const x4=d3.scaleBand().domain([..."ABCDE"]).range([M4.l,W4-M4.r]).padding(.3),y4=d3.scaleLinear().domain([0,1]).range([H4-M4.b,M4.t]);
s4.append("g").attr("class","grid").attr("transform",`translate(${M4.l},0)`).call(d3.axisLeft(y4).ticks(5).tickSize(-(W4-M4.l-M4.r)).tickFormat(""));
s4.append("g").attr("class","axis").attr("transform",`translate(${M4.l},0)`).call(d3.axisLeft(y4).ticks(5).tickFormat(d3.format(".0%")));
s4.append("g").attr("class","axis").attr("transform",`translate(0,${H4-M4.b})`).call(d3.axisBottom(x4).tickFormat(m=>"Bottle "+m));
s4.append("text").attr("class","alabel").attr("x",(W4+M4.l)/2).attr("y",H4-6).attr("text-anchor","middle").text("Share who can't reach the limit on this bottle");
const bars4=s4.append("g"), lab4=s4.append("g");

// ---- table
const T=d3.select("#tbl").append("table");
T.append("thead").html(`<tr><th>Group</th><th class="num">n</th><th class="num">Median (N·m)</th><th class="num">5th pct (N·m)</th>
  <th class="num">Can't reach · dominant hand</th><th class="num">Can't reach · other hand</th><th class="num">Boost for 95%</th></tr>`);
const tb=T.append("tbody");

function boost(arr){const p5=d3.quantile(arr.map(p=>p.cap).sort(d3.ascending),.05);return Math.max(1,L/p5);}
function update(){
  const lim=LIMITS.find(d=>d.v===L);
  d3.selectAll("#filter button").attr("aria-pressed",d=>d.v===L?"true":"false");
  d3.select("#limwhat").text(lim.what);
  // tiles
  const W=P.filter(p=>p.s==="F"),M=P.filter(p=>p.s==="M"),old=grp(2,"F");
  d3.select("#tiles").selectAll(".tile").data([
    {k:"Women 56+ who can't reach it",v:shareBelow(old,L),o:shareBelow(old,L,p=>p.capN)},
    {k:"All women who can't reach it",v:shareBelow(W,L),o:shareBelow(W,L,p=>p.capN)},
    {k:"All men who can't reach it",v:shareBelow(M,L),o:shareBelow(M,L,p=>p.capN)}]).join("div").attr("class","tile")
    .html(d=>`<div class="k">${d.k} · ${L} N·m</div><div class="v">${pct(d.v)} <small>· ${pct(d.o)} with the other hand</small></div>`);
  // view 1
  pan1.forEach(pn=>{pn.lim.selectAll("*").remove();
    pn.lim.append("line").attr("class","limline").attr("x1",pn.x(L)).attr("x2",pn.x(L)).attr("y1",M1.t).attr("y2",H1-M1.b);
    const labs=[0,1,2].map(g=>({g,v:shareBelow(grp(g,pn.sx),L)})).map(d=>({...d,y:y1(d.v)})).sort((a,b)=>b.y-a.y);
    for(let i=1;i<labs.length;i++)labs[i].ly=Math.min(labs[i].y,(labs[i-1].ly??labs[i-1].y)-13);  // nudge labels apart
    labs.forEach(d=>{const ly=d.ly??d.y;
      pn.lim.append("circle").attr("cx",pn.x(L)).attr("cy",d.y).attr("r",isSel(d.g,pn.sx)?5:3.5).attr("class","f"+d.g).attr("stroke","var(--panel)").attr("stroke-width",1.5);
      pn.lim.append("text").attr("class","lbl").attr("x",pn.x(L)-7).attr("y",ly+4).attr("text-anchor","end").style("opacity",!sel||isSel(d.g,pn.sx)?1:.35).text(pct(d.v));});
    pn.lines.forEach(l=>l.path.attr("stroke-width",isSel(l.g,pn.sx)?3.5:2).attr("stroke-opacity",!sel||isSel(l.g,pn.sx)?1:.25));});
  // view 2
  pan2.forEach(pn=>pn.lim.attr("x1",pn.x(15)).attr("x2",pn.x(90)).attr("y1",y2(L)).attr("y2",y2(L)));
  dots.attr("fill-opacity",p=>(sel&&!isSel(p.g,p.s))?.12:(p.cap<L?1:.35)).attr("stroke",p=>p.cap<L?"var(--panel)":"none");
  // view 3
  bars3.each(function(r){const b=boost(grp(r.g,r.sx)),g=d3.select(this),on=!sel||isSel(r.g,r.sx);
    g.select("rect").attr("x",xb(1)).attr("width",Math.max(4,xb(b)-xb(1))).attr("fill",b<=1.0001?"url(#hatch)":`var(--a${r.g})`).style("opacity",on?1:.3)
      .attr("stroke",isSel(r.g,r.sx)?"var(--sel)":"none").attr("stroke-width",1.5);
    g.select("text").attr("x",xb(1)+Math.max(4,xb(b)-xb(1))+6).style("opacity",on?1:.4).text(b<=1.0001?"already enough":"×"+b.toFixed(2));});
  // view 4
  const G=sel?grp(sel.g,sel.s):P;
  d3.select("#v4t").text(`4 · Bottle shape: ${sel?SEX[sel.s]+" "+AGES[sel.g]:"everyone"}`);
  const b4=[..."ABCDE"].map((m,i)=>({m,v:G.filter(p=>p.dom[i]<L).length/G.length}));
  bars4.selectAll("rect").data(b4).join("rect").attr("x",d=>x4(d.m)).attr("width",x4.bandwidth()).attr("rx",3)
    .attr("fill",sel?`var(--a${sel.g})`:"var(--a1)").attr("y",d=>y4(d.v)).attr("height",d=>y4(0)-y4(d.v))
    .on("mousemove",(e,d)=>showTip(e,`Bottle ${d.m}: <b>${pct(d.v)}</b> of ${sel?SEX[sel.s].toLowerCase()+" "+AGES[sel.g]:"everyone"} can't reach ${L} N·m`)).on("mouseleave",hideTip);
  lab4.selectAll("text").data(b4).join("text").attr("class","lbl").attr("text-anchor","middle").attr("x",d=>x4(d.m)+x4.bandwidth()/2).attr("y",d=>y4(d.v)-5).text(d=>pct(d.v));
  // table
  tb.selectAll("tr").data(rows3).join("tr").classed("on",r=>isSel(r.g,r.sx)).on("click",(e,r)=>select(r.g,r.sx))
    .html(r=>{const a=grp(r.g,r.sx),c=a.map(p=>p.cap).sort(d3.ascending);
      return `<td><span class="sw" style="background:var(--a${r.g})"></span>${SEX[r.sx]} ${AGES[r.g]}</td><td class="num">${a.length}</td>
      <td class="num">${d3.median(c).toFixed(2)}</td><td class="num">${d3.quantile(c,.05).toFixed(2)}</td>
      <td class="num">${pct(shareBelow(a,L))}</td><td class="num">${pct(shareBelow(a,L,p=>p.capN))}</td><td class="num">×${boost(a).toFixed(2)}</td>`;});
}
update();
"""
(out / "silva-torque-dashboard.html").write_text(page("Cap Torque Gap", DB_BODY, DB_JS), encoding="utf-8")
print("wrote silva-torque-sketches.html and silva-torque-dashboard.html")
