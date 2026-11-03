#!/usr/bin/env python3
"""Build silva-torque-dashboard-v3.html: the v2 views after the design-principles review (Decide step).
Reuses the shared JS/CSS from build_silva_options.py (importing it also rebuilds the earlier pages).
Usage: build_silva_v3.py PROJECT_ROOT"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import build_silva_options as O

out = Path(sys.argv[1]) / "vis-data/output"

BODY = """<div class="wrap">
<h1 id="headline"></h1>
<p class="sub">180 healthy adults twisted the caps of five 2-litre bottles as hard as they could with their dominant hand (Silva 2017).
Set how much torque a cap needs to open. The dashboard shows who is shut out, and how much extra torque an opening aid such as the Adaptive Lattice Kit must add.</p>
<style>
.bar{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center;margin:0 0 12px}
.seg{display:inline-flex;border:1px solid var(--line);border-radius:8px;overflow:hidden;flex-wrap:wrap}
.seg button{background:var(--panel);color:var(--ink);border:0;border-left:1px solid var(--line);padding:6px 10px;font:inherit;font-size:13px;cursor:pointer}
.seg button:first-child{border-left:0}.seg button[aria-pressed="true"]{background:var(--ink);color:var(--bg)}
input[type=range]{width:220px;accent-color:var(--lim)} .big{font-size:18px;font-weight:650;font-variant-numeric:tabular-nums;min-width:86px}
.g2{display:grid;grid-template-columns:3fr 2fr;gap:12px;margin-bottom:12px}
.legendbar{display:flex;flex-wrap:wrap;gap:8px 22px;align-items:center;padding:10px 14px;margin:0 0 12px;font-size:12.5px;color:var(--ink2)}
.legendbar .it{display:inline-flex;align-items:center;gap:6px;flex-wrap:wrap}.legendbar b{color:var(--ink);font-weight:600}
.legendbar svg{display:inline-block;overflow:visible}
.cnt{fill:var(--ink);font-size:15px;font-weight:700}.cnts{fill:var(--ink2);font-size:12px}
.rlab{fill:var(--ink);font-size:12px;font-weight:600;font-variant-numeric:tabular-nums}.rhead{fill:var(--ink2);font-size:11px}
.status{margin:-4px 0 10px;font-size:13px;color:var(--ink2);min-height:20px}
.status button{background:none;border:1px solid var(--line);border-radius:6px;color:var(--ink);font:inherit;font-size:12px;padding:1px 8px;margin-left:6px;cursor:pointer}
[tabindex]:focus-visible{outline:2px solid var(--sel);outline-offset:2px;border-radius:4px}
details{margin-top:12px} summary{cursor:pointer;color:var(--ink2);font-size:13px}
table{width:100%;border-collapse:collapse;font-size:12.5px;margin-top:8px}
th{text-align:left;color:var(--ink2);font-weight:500;border-bottom:1px solid var(--line);padding:5px 6px}
td{padding:5px 6px;border-bottom:1px solid var(--grid)} .num{text-align:right;font-variant-numeric:tabular-nums}
tbody tr{cursor:pointer} tbody tr:hover,tbody tr.on{background:var(--grid)}
@media (max-width:860px){.g2{grid-template-columns:1fr}#v3 svg{max-width:520px}}
/* Narrow screens: keep text legible by giving each chart a minimum width; the chart scrolls sideways inside its card, never the page. */
#v1,#v2,#v3,#v4{overflow-x:auto;-webkit-overflow-scrolling:touch}
#v1 svg,#v4 svg{min-width:780px} #v2 svg{min-width:540px} #v3 svg{min-width:400px}
.hint{display:none;color:var(--muted);font-size:12px;margin:4px 0 0}
@media (max-width:820px){.hint{display:block}}
</style>
<div class="bar"><span>Torque needed to open:</span>
 <input type="range" id="slider" min="0.8" max="2.4" step="0.01" aria-label="Required opening torque in N·m"><span class="big" id="lv"></span>
 <div class="seg" id="presets" role="group" aria-label="Named limits"></div><span class="note" id="limwhat" style="margin:0"></span></div>
<div class="card legendbar" id="key" aria-label="Legend"></div>
<p class="status" id="status" aria-live="polite"></p>
<div class="card" style="margin-bottom:12px"><h2 id="t1"></h2>
 <p class="note">One figure per person, weakest on the left. Hover a figure to see that person in every view: where they get shut out (2), the extra torque they'd need (3), and the bottles they can't open (4).</p><div id="v1"></div><p class="hint">Swipe sideways to see the whole chart →</p></div>
<div class="g2">
 <div class="card"><h2>2 · Each stricter limit shuts out women much faster than men</h2>
 <p class="note">Share of each group who can't open the cap as the torque it needs goes up. Lines are traced from every person's
 measured torque; dots mark the three named limits. ▼ marks your setting.</p><div id="v2"></div><p class="hint">Swipe sideways to see the whole chart →</p></div>
 <div class="card"><h2>3 · Extra torque an opening aid must add</h2>
 <p class="note">So that 95% of the group can open the cap at your setting. With 30 people per group, the weakest 5% is about the 2nd–3rd weakest person, so treat these as estimates.</p><div id="v3"></div></div>
</div>
<div class="card"><h2>4 · Taller caps shut fewer people out</h2>
 <p class="note">The same people on five 2 L bottles (outlines traced from the dataset's drawings; filled = the cap). Cells show the share who can't reach your setting.
 The right column compares the 15 mm caps with the 12.5 mm caps. Cap height and body shape change together across these bottles, so this is a likely link, not a proven cause.</p><div id="v4"></div><p class="hint">Swipe sideways to see the whole chart →</p></div>
<details><summary>Show all the numbers</summary><div id="tbl"></div>
<h3 style="font-size:14px;margin:16px 0 4px">All 180 people</h3><div id="ptbl"></div></details>
<p class="src">Data: Silva D.C. (2017) <i>Torque Forces on Soft Drinks PET Packaging</i>, Mendeley Data, doi:10.17632/yfmbp363rp.1, CC BY 4.0: 180 adults (30 per age × sex group),
5 bottle models, both hands, 2 tries each. A person's torque = best of 2 tries with the dominant hand, averaged over the 5 bottles. Everyone was healthy (no musculoskeletal symptoms
in the past 12 months), so people with arthritis will do worse. Named limits from the project's literature table (analysis/opening_torque_dataset.csv). The "56+" sheet includes one 55-year-old.</p>
</div>"""

JS = O.COMMON_JS + r"""
let L=1.37, sel=null;                       // no default selection: every group starts at full strength
// Linked highlighting: hovering any group previews it everywhere; clicking pins it (sel). focus() = what's highlighted now.
let hovG=null, hovP=null;
const same=(a,b)=>!!(a&&b&&!a.all&&!b.all&&a.g===b.g&&a.s===b.s);
const focus=()=>hovG||sel, isSel=G=>same(G,focus()), on=G=>!focus()||isSel(G);
function select(G){if(G.all)return;sel=same(G,sel)?null:{g:G.g,s:G.s};update();}
function hover(G){const n=G&&!G.all?{g:G.g,s:G.s}:null;if(!same(n,hovG)&&(n||hovG)){hovG=n;update();}}
const grpOf=p=>GROUPS.find(G=>G.g===p.g&&G.s===p.s);
// Keyboard parity with the mouse: Tab to a group = hover it, Enter/Space = pin it.
function kbd(sel,G){sel.attr("tabindex",0).attr("role","button").attr("aria-label",`${G.name}: highlight in every view`)
  .on("focus",()=>hover(G)).on("blur",()=>hover(null))
  .on("keydown",e=>{if(e.key==="Enter"||e.key===" "){e.preventDefault();select(G);}});}
function setL(v){L=v;slider.property("value",L);update();}
const slider=d3.select("#slider").property("value",L).on("input",function(){L=+this.value;update();});
d3.select("#presets").selectAll("button").data(LIMITS).join("button").text(d=>`${d.v} · ${d.name}`).on("click",(e,d)=>setL(d.v));
const below=(G,f=p=>p.cap)=>G.ppl.filter(p=>f(p)<L).length;
const p5=G=>d3.quantile(G.ppl.map(p=>p.cap).sort(d3.ascending),.05);
const extra=G=>Math.max(0,L/p5(G)-1);     // extra torque as a fraction: 0 = none needed
const sgn=v=>(v>0?"+":v<0?"−":"±")+Math.abs(v);

// ---- legend
const icon=(fill,stroke)=>`<svg width="12" height="18" viewBox="0 0 17 26" style="width:12px;height:18px"><path d="${PERSON}" fill="${fill}" stroke="${stroke}" stroke-width="1.4"/></svg>`;
d3.select("#key").html(`
 <span class="it"><b>Age group</b> ${AGES.map((a,g)=>`<span class="sw" style="background:var(--a${g})"></span>${a}`).join(" ")}</span>
 <span class="it">${icon("var(--a1)","none")} can't open it ${icon("none","var(--muted)")} can open it</span>
 <span class="it"><b>Share shut out</b> 0% <span style="display:inline-block;width:110px;height:10px;border-radius:2px;background:linear-gradient(90deg,var(--o1),var(--o5),var(--o9))"></span> 100%</span>
 <span class="it"><svg width="12" height="10" style="width:12px;height:10px"><path d="M0,0H12L6,9Z" fill="var(--lim)"/></svg> your setting</span>
 <span class="it"><svg width="16" height="22" viewBox="0 0 120 330" style="width:16px;height:22px"><rect x="44" y="0" width="31" height="15" fill="var(--ink)"/><path d="M47 15 L47 22 Q10 80 8 140 L8 320 L112 320 L112 140 Q110 80 73 22 L73 15" fill="none" stroke="var(--ink2)" stroke-width="7"/></svg> filled = bottle cap</span>`);

// ---- 1 people
const W1=1120,H1=196,s1=svg("#v1",W1,H1),cw=W1/3,gp=4;
const waf=GROUPS.map((G,i)=>{const ox=(i%3)*cw+4,oy=Math.floor(i/3)*98,g=s1.append("g").style("cursor","pointer").on("click",()=>select(G))
    .on("mouseenter",()=>hover(G)).on("mouseleave",()=>hover(null));
  kbd(g,G);
  const ppl=[...G.ppl].sort((a,b)=>a.cap-b.cap);
  g.append("text").attr("class","ptitle").attr("x",ox).attr("y",oy+14).text(G.name);
  const cnt=g.append("text").attr("x",ox+120).attr("y",oy+15);
  const cells=g.selectAll("path").data(ppl).join("path").attr("d",PERSON).attr("pointer-events","bounding-box")
    .attr("transform",(p,j)=>`translate(${ox+(j%15)*(PW+gp)},${oy+24+Math.floor(j/15)*(PH+gp)})`)
    .on("mouseenter",(e,p)=>showPerson(p))
    .on("mousemove",(e,p)=>showTip(e,`<b>${p.s==="F"?"Woman":"Man"}, ${p.age}</b><br>Can twist <b>${p.cap.toFixed(2)} N·m</b> (other hand ${p.capN.toFixed(2)})<br>
      ${p.cap<L?`Can't open a ${L.toFixed(2)} N·m cap: needs +${Math.round((L/p.cap-1)*100)}% more torque`:`Can open a ${L.toFixed(2)} N·m cap`}<br>
      Bottles A–E: ${p.dom.map((v,k)=>`${"ABCDE"[k]} ${v.toFixed(2)}${v<L?"✗":"✓"}`).join(" · ")}`))
    .on("mouseleave",()=>{hideTip();hidePerson();});
  return {G,cells,cnt,g};});

// ---- 2 line panels (Women | Men): share who can't open vs required torque, exact step curves from the data
const W2=660,H2=320,M2={t:40,r:48,b:42,l:46},gap2=62,pw2=(W2-M2.l-M2.r-gap2)/2;
const s2=svg("#v2",W2,H2), y2=d3.scaleLinear().domain([0,1]).range([H2-M2.b,M2.t]);
const shareBelow2=(G,t)=>G.ppl.filter(p=>p.cap<t).length/G.ppl.length;
const lines2=[], dots2=[], pan2=[];
["F","M"].forEach((sx,k)=>{
  const x0=M2.l+k*(pw2+gap2), x=d3.scaleLinear().domain([0.6,2.0]).range([x0,x0+pw2]);
  s2.append("g").attr("class","grid").attr("transform",`translate(${x0},0)`).call(d3.axisLeft(y2).ticks(5).tickSize(-pw2).tickFormat(""));
  s2.append("g").attr("class","axis").attr("transform",`translate(${x0},0)`).call(d3.axisLeft(y2).ticks(5).tickFormat(k?"":d3.format(".0%")));
  s2.append("g").attr("class","axis").attr("transform",`translate(0,${H2-M2.b})`).call(d3.axisBottom(x).tickValues([0.6,1.1,1.37,1.8,2.0]).tickFormat(d=>d===1.37?"1.37":d.toFixed(1)));
  s2.append("text").attr("class","ptitle").attr("x",x0).attr("y",M2.t-22).text(SEX[sx]);
  // named limits: short ticks above the panel, labelled once in the women panel
  LIMITS.forEach((d,c)=>s2.append("line").attr("x1",x(d.v)).attr("x2",x(d.v)).attr("y1",M2.t-8).attr("y2",M2.t).attr("stroke","var(--ink2)"));
  const mark=s2.append("path").attr("d","M-6,-9H6L0,0Z").attr("fill","var(--lim)").attr("pointer-events","none");
  pan2.push({sx,x,mark});
  GROUPS.filter(G=>G.s===sx).forEach(G=>{
    const v=G.ppl.map(p=>p.cap).sort(d3.ascending), pts=[[0.6,shareBelow2(G,0.6)],...v.filter(c=>c>0.6&&c<2).map(c=>[c,shareBelow2(G,c+1e-9)]),[2.0,shareBelow2(G,2.0)]];
    const g=s2.append("g").style("cursor","pointer").on("click",()=>select(G)).on("mouseenter",()=>hover(G)).on("mouseleave",()=>{hideTip();hover(null);})
      .on("mousemove",e=>{const t=Math.max(0.6,Math.min(2,x.invert(d3.pointer(e,s2.node())[0])));
        showTip(e,`<b>${G.name}</b><br>At ${t.toFixed(2)} N·m: ${Math.round(shareBelow2(G,t)*30)} of 30 can't open it (${pct(shareBelow2(G,t))})`);});
    const path=d3.line().curve(d3.curveStepAfter).x(d=>x(d[0])).y(d=>y2(d[1]))(pts);
    g.append("path").attr("d",path).attr("fill","none").attr("stroke","transparent").attr("stroke-width",24);   // ~24px hover target (skill guideline)
    const line=g.append("path").attr("d",path).attr("fill","none").attr("stroke",`var(--a${G.g})`).attr("stroke-width",2.5);
    LIMITS.forEach(d=>{const sh=shareBelow2(G,d.v);
      dots2.push({G,lim:d.v,sh,x:x(d.v),y:y2(sh),dot:g.append("circle").attr("cx",x(d.v)).attr("cy",y2(sh)).attr("r",4.5).attr("fill",`var(--a${G.g})`).attr("stroke","var(--panel)").attr("stroke-width",1.5)});});
    // end label: age group, at the right edge
    g.append("text").attr("class","lbl").attr("x",x(2.0)+6).attr("y",y2(shareBelow2(G,2.0))+4).text(AGES[G.g]).attr("data-end",sx);
    lines2.push({G,g,line});});});
label(s2,(W2+M2.l-M2.r)/2,H2-6,"Torque the cap needs to open (N·m) · ticks above mark 1.1 · 1.37 · 1.8");
s2.append("text").attr("class","alabel").attr("transform","rotate(-90)").attr("x",-(H2-M2.b+M2.t)/2).attr("y",12).attr("text-anchor","middle").text("Can't open it");
// value labels for the dots, nudged apart within each panel × limit so none overlap
const vlab2=s2.append("g").attr("pointer-events","none");
d3.groups(dots2,d=>d.G.s+d.lim).forEach(([,ds])=>{ds.sort((a,b)=>b.y-a.y);let last=1e9;   // bottom-up: crowded labels move up, never into the axis
  ds.forEach(d=>{d.ly=Math.min(d.y+4,last-12);last=d.ly;
    d.lab=vlab2.append("text").attr("class","rlab").attr("x",d.x-8).attr("y",d.ly).attr("text-anchor","end").style("font-size","11px")
      .attr("stroke","var(--panel)").attr("stroke-width",4).attr("paint-order","stroke").text(Math.round(d.sh*100));});});
// end labels nudged apart too
["F","M"].forEach(sx=>{const ends=s2.selectAll(`text[data-end="${sx}"]`).nodes().map(n=>({n,y:+n.getAttribute("y")})).sort((a,b)=>a.y-b.y);
  let last=-1e9;ends.forEach(e=>{const y=Math.max(e.y,last+12);e.n.setAttribute("y",y);last=y;});});
// person marker: a ring where this person sits on their group's line (their own torque)
const pm2=s2.append("g").attr("pointer-events","none").style("display","none");
pm2.append("line").attr("stroke","var(--sel)").attr("stroke-width",2.5);
pm2.append("text").attr("class","lbl").attr("text-anchor","middle").attr("stroke","var(--panel)").attr("stroke-width",4).attr("paint-order","stroke");
function markPerson2(p){if(!p){pm2.style("display","none");return;}
  const pn=pan2.find(q=>q.sx===p.s),px=pn.x(Math.max(0.6,Math.min(2,p.cap)));
  pm2.style("display",null);pm2.select("line").attr("x1",px).attr("x2",px).attr("y1",M2.t).attr("y2",H2-M2.b);
  pm2.select("text").attr("x",px+5).attr("y",H2-M2.b-8).attr("text-anchor","start").text(`this person ${p.cap.toFixed(2)}`);}

// ---- 3 extra torque, honest zero baseline
const W3=440,H3=290,M3={t:40,r:70,b:36,l:104},s3=svg("#v3",W3,H3);
const y3=d3.scaleBand().domain(GROUPS.map((G,i)=>i)).range([M3.t,H3-M3.b]).padding(.28),x3=d3.scaleLinear().domain([0,2]).range([M3.l,W3-M3.r]);
s3.append("g").attr("class","grid").attr("transform",`translate(0,${H3-M3.b})`).call(d3.axisBottom(x3).ticks(4).tickSize(-(H3-M3.t-M3.b)).tickFormat(""));
s3.append("g").attr("class","axis").attr("transform",`translate(0,${H3-M3.b})`).call(d3.axisBottom(x3).ticks(4).tickFormat(d=>"+"+d3.format(".0%")(d)));
s3.append("g").attr("class","axis").attr("transform",`translate(${M3.l},0)`).call(d3.axisLeft(y3).tickSize(0).tickFormat(i=>GROUPS[i].name)).select("path").remove();
s3.append("line").attr("x1",x3(0)).attr("x2",x3(0)).attr("y1",M3.t).attr("y2",H3-M3.b).attr("stroke","var(--ink2)");
label(s3,(W3+M3.l-M3.r)/2,H3-4,"Extra torque needed (vs the group's weakest 5%)");
const b3=s3.append("g").selectAll("g").data(GROUPS).join("g").style("cursor","pointer").on("click",(e,G)=>select(G)).on("mouseenter",(e,G)=>hover(G))
  .on("mousemove",(e,G)=>showTip(e,`<b>${G.name}</b><br>Weakest 5% ≈ ${p5(G).toFixed(2)} N·m<br>${extra(G)>0?`Needs +${Math.round(extra(G)*100)}% to reach ${L.toFixed(2)} N·m`:`Already reaches ${L.toFixed(2)} N·m`}`))
  .on("mouseleave",()=>{hideTip();hover(null);});
// full-row hit area so the whole row (not just the bar) is hoverable
b3.append("rect").attr("x",0).attr("y",(G,i)=>y3(i)-y3.step()*y3.paddingInner()/2).attr("width",W3).attr("height",y3.step()).attr("fill","transparent");
b3.each(function(G){kbd(d3.select(this),G);});
b3.append("rect").attr("class","bar").attr("x",x3(0)).attr("y",(G,i)=>y3(i)).attr("height",y3.bandwidth()).attr("rx",3);
b3.append("text").attr("class","lbl").attr("y",(G,i)=>y3(i)+y3.bandwidth()/2+4);
// person marker: where this one person sits on their group's row
const pm3=s3.append("g").attr("pointer-events","none").style("display","none");
pm3.append("line").attr("stroke","var(--sel)").attr("stroke-width",2.5);
pm3.append("text").attr("class","lbl").attr("text-anchor","middle");

// ---- 4 bottles: everyone + groups, cap-height groups bracketed, effect column on the right
const ROWS4=[{all:true,name:"Everyone (180)",ppl:P,g:1},...GROUPS];
const W4=1120,H4=420,M4={t:150,r:150,b:44,l:118},s4=svg("#v4",W4,H4),gapBC=26;
const xb=d3.scaleBand().domain([..."ABCDE"]).range([M4.l,W4-M4.r-gapBC]).padding(.06);
const x4=m=>xb(m)+(m>"B"?gapBC:0);
const y4=d3.scaleBand().domain(ROWS4.map((R,i)=>i)).range([M4.t,H4-M4.b]).padding(.1);
const cells4=s4.append("g").selectAll("g").data(ROWS4.flatMap((R,i)=>[..."ABCDE"].map((m,k)=>({R,i,m,k})))).join("g");
cells4.append("rect").attr("x",d=>x4(d.m)).attr("y",d=>y4(d.i)).attr("width",xb.bandwidth()).attr("height",y4.bandwidth()).attr("rx",2)
  .style("cursor",d=>d.R.all?null:"pointer").on("click",(e,d)=>select(d.R)).on("mouseenter",(e,d)=>hover(d.R))
  .on("mousemove",(e,d)=>showTip(e,`<b>${d.R.name}, bottle ${d.m}</b> (${BOTTLES[d.m].cap} mm cap)<br>${pct(d.v)} (${Math.round(d.v*d.R.ppl.length)} of ${d.R.ppl.length}) can't reach ${L.toFixed(2)} N·m`))
  .on("mouseleave",()=>{hideTip();hover(null);});
cells4.append("text").attr("x",d=>x4(d.m)+xb.bandwidth()/2).attr("y",d=>y4(d.i)+y4.bandwidth()/2+4).attr("text-anchor","middle").attr("font-size",12).attr("pointer-events","none");
s4.append("line").attr("x1",M4.l).attr("x2",W4-M4.r).attr("y1",y4(1)-y4.step()*y4.paddingInner()/2).attr("y2",y4(1)-y4.step()*y4.paddingInner()/2).attr("stroke","var(--line)");
const bx=s4.append("g");
[..."ABCDE"].forEach(m=>{const cx=x4(m)+xb.bandwidth()/2;drawBottle(bx,m,cx,28,.3);
  bx.append("text").attr("class","ptitle").attr("x",cx).attr("y",M4.t-6).attr("text-anchor","middle").text("Bottle "+m);
  bx.append("rect").attr("x",x4(m)).attr("y",30).attr("width",xb.bandwidth()).attr("height",M4.t-30).attr("fill","transparent")
    .on("mousemove",e=>showTip(e,`<b>Bottle ${m}</b>: ${BOTTLES[m].desc}<br>Cap Ø31 × ${BOTTLES[m].cap} mm tall`)).on("mouseleave",hideTip);});
[[["A","B"],"12.5 mm caps"],[["C","D","E"],"15 mm caps"]].forEach(([ms,t])=>{const a=x4(ms[0])+4,b=x4(ms[ms.length-1])+xb.bandwidth()-4;
  bx.append("path").attr("d",`M${a},22V14H${b}V22`).attr("fill","none").attr("stroke","var(--ink2)");
  bx.append("text").attr("class","ptitle").attr("x",(a+b)/2).attr("y",9).attr("text-anchor","middle").text(t);});
const ylab4=s4.append("g").attr("class","axis").attr("transform",`translate(${M4.l},0)`).call(d3.axisLeft(y4).tickSize(0).tickFormat(i=>ROWS4[i].name));ylab4.select("path").remove();
ylab4.selectAll(".tick").style("cursor","pointer").on("click",(e,i)=>select(ROWS4[i])).on("mouseenter",(e,i)=>hover(ROWS4[i])).on("mouseleave",()=>hover(null));
// person marker: outline the bottles this one person can't open, on their group's row
const pm4=s4.append("g").attr("pointer-events","none");
s4.append("text").attr("class","rhead").attr("x",W4-M4.r+14).attr("y",M4.t-22).text("Taller cap vs short cap");
s4.append("text").attr("class","rhead").attr("x",W4-M4.r+14).attr("y",M4.t-8).text("(share shut out)");
const capShare=(R,ks)=>d3.mean(ks,k=>R.ppl.filter(p=>p.dom[k]<L).length/R.ppl.length);
const eff4=s4.append("g").selectAll("text").data(ROWS4).join("text").attr("class","rlab").attr("x",W4-M4.r+14).attr("y",(R,i)=>y4(i)+y4.bandwidth()/2+4)
  .style("cursor",R=>R.all?null:"pointer").on("click",(e,R)=>select(R)).on("mouseenter",(e,R)=>hover(R))
  .on("mousemove",(e,R)=>showTip(e,`<b>${R.name}</b><br>Shut out on 12.5 mm caps (A, B): ${pct(capShare(R,[0,1]))}<br>Shut out on 15 mm caps (C, D, E): ${pct(capShare(R,[2,3,4]))}`))
  .on("mouseleave",()=>{hideTip();hover(null);});

// ---- person-level linking: hovering one figure shows that person in views 2, 3 and 4
function showPerson(p){hovP=p;markPerson2(p);const G=grpOf(p),i=GROUPS.indexOf(G);
  const need=p.cap<L?L/p.cap-1:0,xx=x3(Math.min(need,2));
  pm3.style("display",null);pm3.select("line").attr("x1",xx).attr("x2",xx).attr("y1",y3(i)-5).attr("y2",y3(i)+y3.bandwidth()+5);
  pm3.select("text").attr("x",xx).attr("y",y3(i)-8).text(need>0?`this person +${Math.round(need*100)}%`:"this person: none");
  pm4.selectAll("rect").data([..."ABCDE"].map((m,k)=>({m,k})).filter(d=>p.dom[d.k]<L)).join("rect")
    .attr("x",d=>x4(d.m)+1).attr("y",y4(i+1)+1).attr("width",xb.bandwidth()-2).attr("height",y4.bandwidth()-2).attr("rx",2)
    .attr("fill","none").attr("stroke","var(--sel)").attr("stroke-width",2.5);
  hover(G);}
function hidePerson(){hovP=null;markPerson2(null);pm2.style("display","none");pm3.style("display","none");pm4.selectAll("rect").remove();hover(null);}

// ---- numbers table (appendix)
const T=d3.select("#tbl").append("table");
T.append("thead").html(`<tr><th>Group</th><th class="num">Median torque</th><th class="num">Weakest 5%</th><th class="num">Can't open · dominant hand</th><th class="num">Can't open · other hand</th><th class="num">Extra torque needed</th></tr>`);
const tb=T.append("tbody");
// every person's values, so nothing is readable only through a tooltip
const PT=d3.select("#ptbl").append("table");
PT.append("thead").html(`<tr><th>Group</th><th class="num">Age</th><th>Hand</th><th class="num">Torque, dominant (N·m)</th><th class="num">Other hand</th>
  <th class="num">A</th><th class="num">B</th><th class="num">C</th><th class="num">D</th><th class="num">E</th><th class="num" id="pth"></th></tr>`);
const ptRows=PT.append("tbody").selectAll("tr").data(GROUPS.flatMap(G=>[...G.ppl].sort((a,b)=>a.cap-b.cap).map(p=>({G,p})))).join("tr")
  .html(({G,p})=>`<td>${G.name}</td><td class="num">${p.age}</td><td>${p.hd}</td><td class="num">${p.cap.toFixed(2)}</td><td class="num">${p.capN.toFixed(2)}</td>
    ${p.dom.map(v=>`<td class="num">${v.toFixed(2)}</td>`).join("")}<td class="num ok"></td>`);

function update(){
  const lim=LIMITS.find(d=>Math.abs(d.v-L)<.005), Ls=L.toFixed(2);
  d3.select("#lv").text(Ls+" N·m");
  d3.selectAll("#presets button").attr("aria-pressed",d=>Math.abs(d.v-L)<.005?"true":"false");
  d3.select("#limwhat").text(lim?lim.what:"custom setting");
  const old=GROUPS.find(G=>G.g===2&&G.s==="F"),nOld=below(old),nAll=GROUPS.reduce((s,G)=>s+below(G),0);
  d3.select("#headline").text(`At ${Ls} N·m, ${nOld} of 30 women aged 56+ can't twist the cap open`);
  d3.select("#t1").text(`1 · ${nAll} of 180 people can't open a ${Ls} N·m cap`);
  // 1 people
  waf.forEach(w=>{const n=below(w.G);
    w.cnt.html(`<tspan class="cnt">${n} of 30</tspan><tspan class="cnts"> can't open it</tspan>`);
    w.g.style("opacity",on(w.G)?1:.3);
    w.cells.attr("fill",p=>p.cap<L?`var(--a${w.G.g})`:"none").attr("stroke",p=>p.cap<L?"none":"var(--muted)").attr("stroke-width",1.2);});
  // 2 line panels
  lines2.forEach(l=>{l.g.style("opacity",on(l.G)?1:.2);l.line.attr("stroke-width",isSel(l.G)?4:2.5);});
  dots2.forEach(d=>d.lab.style("opacity",on(d.G)?1:.2));
  pan2.forEach(pn=>pn.mark.attr("transform",`translate(${pn.x(Math.max(0.6,Math.min(2,L)))},${M2.t-2})`));
  // 3 extra torque
  b3.style("opacity",G=>on(G)?1:.3);
  b3.select(".bar").attr("width",G=>Math.max(0,x3(Math.min(extra(G),2))-x3(0))).attr("fill",G=>`var(--a${G.g})`).attr("stroke",G=>isSel(G)?"var(--sel)":"none").attr("stroke-width",1.5);
  b3.select("text").attr("x",G=>x3(Math.min(extra(G),2))+6).text(G=>extra(G)>0?`+${Math.round(extra(G)*100)}%`:"none needed");
  // 4 bottles
  cells4.each(d=>{d.v=d.R.ppl.filter(p=>p.dom[d.k]<L).length/d.R.ppl.length;});
  const on4=R=>R.all||on(R);
  cells4.select("rect").attr("fill",d=>oramp(d.v)).style("opacity",d=>on4(d.R)?1:.25);
  cells4.select("text").attr("fill",d=>on4(d.R)?inkOn(d.v):"var(--muted)").text(d=>pct(d.v));
  eff4.text(R=>{const sh=k=>R.ppl.filter(p=>p.dom[k]<L).length/R.ppl.length,
      d=Math.round((d3.mean([2,3,4],sh)-d3.mean([0,1],sh))*100);return `${sgn(d)} pts`;}).style("opacity",R=>on4(R)?1:.35);
  ylab4.selectAll(".tick text").style("font-weight",i=>(!ROWS4[i].all&&isSel(ROWS4[i]))||ROWS4[i].all?700:400);
  // people table: can each person open a cap at the setting?
  d3.select("#pth").text(`Opens ${Ls}?`);
  ptRows.select(".ok").text(({p})=>p.cap>=L?"yes":"no");
  // table
  d3.select("#status").html(sel?`Following <b>${GROUPS.find(G=>same(G,sel)).name}</b> in every view <button id="clr">clear</button>`
    :`<span style="color:var(--muted)">Hover any group to highlight it everywhere; click to pin it.</span>`);
  d3.select("#clr").on("click",()=>{sel=null;update();});
  tb.selectAll("tr").data(GROUPS).join("tr").each(function(G){if(!this.hasAttribute("tabindex"))kbd(d3.select(this),G);}).classed("on",isSel).on("click",(e,G)=>select(G)).on("mouseenter",(e,G)=>hover(G)).on("mouseleave",()=>hover(null))
    .html(G=>`<td><span class="sw" style="background:var(--a${G.g})"></span>${G.name}</td><td class="num">${d3.median(G.ppl,p=>p.cap).toFixed(2)} N·m</td>
      <td class="num">${p5(G).toFixed(2)} N·m</td><td class="num">${below(G)} / 30</td><td class="num">${below(G,p=>p.capN)} / 30</td>
      <td class="num">${extra(G)>0?"+"+Math.round(extra(G)*100)+"%":"none"}</td>`);
}
update();
"""
(out / "silva-torque-dashboard-v3.html").write_text(O.B.page("Cap Torque Dashboard", BODY + O.EXTRA_CSS, JS), encoding="utf-8")
print("wrote silva-torque-dashboard-v3.html")
