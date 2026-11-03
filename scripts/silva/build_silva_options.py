#!/usr/bin/env python3
"""Build the chart-type gallery (silva-torque-options.html) and the chosen dashboard (silva-torque-dashboard-v2.html).
Reuses the data prep and page shell from build_silva.py. Usage: build_silva_options.py PROJECT_ROOT"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import build_silva as B  # also rebuilds v1 (identical output)

out = Path(sys.argv[1]) / "vis-data/output"

EXTRA_CSS = """<style>
:root{--o1:#fde4d6;--o5:#eb6834;--o9:#7a2a0b;--neg:#e34948}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--o1:#3a2419;--o5:#d95926;--o9:#ffc7a8;--neg:#e66767}}
:root[data-theme="dark"]{--o1:#3a2419;--o5:#d95926;--o9:#ffc7a8;--neg:#e66767}
.gal{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.verdict{display:inline-block;font-size:11.5px;font-weight:600;border-radius:999px;padding:1px 8px;margin-left:6px;border:1px solid var(--line)}
.keep{background:var(--ink);color:var(--bg)}.maybe{background:var(--grid)}.drop{color:var(--muted);text-decoration:line-through}
.pc{display:grid;grid-template-columns:1fr 1fr;gap:6px 12px;font-size:12.5px;color:var(--ink2);margin:6px 0 8px}
.pc b{color:var(--ink)}
.dirs{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
.wf rect{fill:var(--grid);stroke:var(--line)} .wf text{fill:var(--ink2);font-size:10px}
h3{font-size:18px;margin:26px 0 8px}
@media (max-width:860px){.gal,.dirs,.pc{grid-template-columns:1fr}}
</style>"""

# Shared JS: groups, ramps and small helpers for both pages.
COMMON_JS = r"""
const GROUPS=[];["F","M"].forEach(s=>[0,1,2].forEach(g=>GROUPS.push({g,s,name:`${SEX[s]} ${AGES[g]}`,ppl:P.filter(p=>p.g===g&&p.s===s)})));
// One-hue orange ramp for "share who can't reach" (sequential). Read colours from CSS so dark mode swaps cleanly.
const css=v=>getComputedStyle(document.documentElement).getPropertyValue(v).trim();
const oramp=t=>d3.interpolateLab(css("--o1"),css("--o9"))(Math.max(0,Math.min(1,t)));
// Text colour follows the cell's actual lightness, so it stays readable in both themes (the dark-mode ramp runs dark→light).
const inkOn=t=>d3.lab(oramp(t)).l>62?"#0b0b0b":"#fff";
function svg(sel,W,H){return d3.select(sel).append("svg").attr("viewBox",`0 0 ${W} ${H}`);}
function yAxis(s,y,x0,w,fmt,ticks=5){s.append("g").attr("class","grid").attr("transform",`translate(${x0},0)`).call(d3.axisLeft(y).ticks(ticks).tickSize(-w).tickFormat(""));
  s.append("g").attr("class","axis").attr("transform",`translate(${x0},0)`).call(d3.axisLeft(y).ticks(ticks).tickFormat(fmt));}
function xAxisB(s,x,y0,fmt,ticks){s.append("g").attr("class","axis").attr("transform",`translate(0,${y0})`).call(fmt===null?d3.axisBottom(x):d3.axisBottom(x).ticks(ticks||6).tickFormat(fmt||null));}
function label(s,x,y,t,anchor="middle",rot){const e=s.append("text").attr("class","alabel").attr("text-anchor",anchor).text(t);
  if(rot)e.attr("transform",`rotate(-90)`).attr("x",-y).attr("y",x);else e.attr("x",x).attr("y",y);return e;}
const limLine=(s,x1,x2,y1,y2)=>s.append("line").attr("class","limline").attr("x1",x1).attr("x2",x2).attr("y1",y1).attr("y2",y2);
const shortName=G=>`${G.s==="F"?"W":"M"} ${AGES[G.g]}`;
// Little-person glyph in a 17 × 26 box: round head plus shoulders. Filled = can't reach, outlined = can.
const PERSON="M8.5 .8a4.2 4.2 0 1 0 .01 0Z M2 26V16a6.5 6 0 0 1 13 0V26Z", PW=17, PH=26;
// The five Silva bottles, traced from the technical drawings in the dataset (mm). prof = [depth from top, full width].
const BOTTLES={
 A:{cap:12.5,desc:"rounded shoulder, ribbed straight body",prof:[[19,26],[45,62],[75,96],[100,104],[118,101],[300,101],[312,90],[318,70]]},
 B:{cap:12.5,desc:"straight cone shoulder, plain body",prof:[[24,26],[102,101],[265,101],[305,98],[318,70]]},
 C:{cap:15,desc:"hourglass grip, Ø88 mm waist",prof:[[21,26],[45,80],[72,104],[110,96],[150,88],[195,96],[240,105],[300,105],[320,72]]},
 D:{cap:15,desc:"gentle waist, Ø95 mm",prof:[[21,26],[55,80],[100,102],[140,98],[170,95],[210,98],[240,102],[300,102],[320,72]]},
 E:{cap:15,desc:"smooth bullet shoulder, plain body",prof:[[21,26],[40,60],[80,90],[140,102],[300,102],[320,72]]}};
// Draws one bottle outline (cap filled) with its top-centre at (cx, y0), k px per mm.
function drawBottle(g,m,cx,y0,k){const b=BOTTLES[m],p=[[b.cap,26],...b.prof];
  const side=d3.line().curve(d3.curveMonotoneY).x(d=>d[0]).y(d=>d[1]);
  const right=p.map(([y,w])=>[cx+w/2*k,y0+y*k]),left=p.map(([y,w])=>[cx-w/2*k,y0+y*k]).reverse();
  g.append("path").attr("d",side(right)+"L"+side(left).slice(1)+"Z").attr("fill","none").attr("stroke","var(--ink2)").attr("stroke-width",1.2);
  g.append("rect").attr("x",cx-15.5*k).attr("y",y0).attr("width",31*k).attr("height",b.cap*k).attr("rx",1.5).attr("fill","var(--ink)");}
"""

# ------------------------------------------------------------------ gallery
GAL_BODY = """<div class="wrap">
<h1>Design options: who can't twist a cap open hard enough?</h1>
<p class="sub">Eleven chart types and three dashboard designs for one question, all drawn from the real Silva 2017 data
(180 people, dominant hand, best of 2 tries averaged over 5 bottles). The fixed reference limit here is <b>1.37 N·m</b> (industry max target).
Each chart says what it shows well, what it hides, and whether it made the cut.</p>
<h3>Part 1 · Chart types</h3><div class="gal" id="gal"></div>
<h3>Part 2 · Three dashboard designs</h3><div class="dirs" id="dirs"></div>
<h3>The choice</h3>
<div class="card" id="choice"></div>
<p class="src">Data: Silva D.C. (2017) Torque Forces on Soft Drinks PET Packaging, Mendeley Data, doi:10.17632/yfmbp363rp.1, CC BY 4.0.</p></div>"""

GAL_JS = COMMON_JS + r"""
const L=1.37, W=520, H=250;
const CHARTS=[
 {id:"bars",t:"1 · Grouped bars: share below the limit",v:"maybe",
  good:"One number per group; anyone can read it; zero baseline.",hide:"Only one limit at a time; doesn't show how far short people fall.",
  why:"Fine, but the waffle says the same thing and feels more human. Its numbers live on in the tiles and table."},
 {id:"ecdf",t:"2 · Cumulative curves (ECDF)",v:"drop",
  good:"Every limit at once; the exact share at any torque.",hide:"Hard to read cold: a first-time reader has to learn what the curve means.",
  why:"Accurate but not readable cold. The heatmap (7) gives the same 'every limit' view and is easier to read."},
 {id:"strip",t:"3 · Strip plot: every person, by group",v:"maybe",
  good:"Real people; spread and overlap between groups; outliers visible.",hide:"Shares must be counted by eye; dots pile up in the middle.",
  why:"Good texture, but the waffle shows individuals and makes counting trivial."},
 {id:"box",t:"4 · Box plots with the limit line",v:"drop",
  good:"Compact median and spread; familiar to engineers.",hide:"Hides the share below the limit, which is the question; 30 people per box is thin.",
  why:"Answers 'what is typical', not 'who falls short'."},
 {id:"waffle",t:"5 · Waffle: 30 people per group, filled = can't reach",v:"keep",
  good:"Instantly countable ('14 of 30'); about people, not abstractions; works for non-experts.",hide:"One limit at a time (fine with a filter); exact torque values only on hover.",
  why:"The strongest opening image: it makes the answer concrete. Made it the hero view."},
 {id:"cleve",t:"6 · Dot plot: share below each of the three limits",v:"maybe",
  good:"All three named limits per group on one line; compact.",hide:"Only the three named limits, nothing in between; needs a shape key.",
  why:"Close second to the heatmap; the heatmap also covers limits in between."},
 {id:"heat",t:"7 · Heatmap: group × limit (0.8–2.4 N·m)",v:"keep",
  good:"The whole design space in one glance: where each group crosses 50%, for any limit.",hide:"Colour reads approximately; needs numbers or tooltips for exact shares.",
  why:"Replaces the curves: same information, easier to read, and it doubles as a lookup table for setting a design target."},
 {id:"slope",t:"8 · Slope chart: dominant vs other hand",v:"drop",
  good:"Shows the drop when you can't use your strong hand.",hide:"A side question; another axis to learn.",
  why:"Kept as a number in the tiles and table rather than a whole view."},
 {id:"ridge",t:"9 · Ridgelines: torque distribution per group",v:"drop",
  good:"Shape of each distribution; eye-catching.",hide:"Smoothing invents detail with n=30; area below the line is hard to judge.",
  why:"Pretty, but with 30 people per group the smoothing is mostly invented."},
 {id:"div",t:"10 · Diverging bars: median minus the limit",v:"drop",
  good:"Above or below the limit at a glance; correct use of a diverging scale around a real midpoint.",hide:"Only the median person, so the weakest people (the design target) disappear.",
  why:"Misleading here: at 1.37 N·m every group's median clears the limit, yet 47% of women 56+ fall short. Inclusive design targets the weak end, not the median."},
 {id:"bottle",t:"11 · Heatmap: group × bottle design",v:"keep",
  good:"Which bottle shapes help which groups; same people across designs, so it's a fair comparison.",hide:"Only these 5 PET bottles; no dimensions in the data.",
  why:"The design lever for the Lattice Kit: geometry changes how much torque people can apply."}];
const gal=d3.select("#gal");
CHARTS.forEach(c=>{const card=gal.append("div").attr("class","card");
  card.append("h2").html(`${c.t}<span class="verdict ${c.v}">${{keep:"keep",maybe:"maybe",drop:"drop"}[c.v]}</span>`);
  card.append("div").attr("class","pc").html(`<div><b>Shows well:</b> ${c.good}</div><div><b>Hides:</b> ${c.hide}</div>`);
  card.append("div").attr("id","c-"+c.id);
  card.append("p").attr("class","note").html(`<b>Verdict:</b> ${c.why}`);});

const below=G=>G.ppl.filter(p=>p.cap<L).length/G.ppl.length;
// 1 bars
{const s=svg("#c-bars",W,H),M={t:18,r:8,b:34,l:40},x=d3.scaleBand().domain(GROUPS.map((G,i)=>i)).range([M.l,W-M.r]).padding(.28),y=d3.scaleLinear().domain([0,1]).range([H-M.b,M.t]);
 yAxis(s,y,M.l,W-M.l-M.r,d3.format(".0%"));xAxisB(s,x,H-M.b,null);s.selectAll(".axis text").filter(function(){return /^\d$/.test(this.textContent)}).text(i=>shortName(GROUPS[i]));
 s.selectAll("rect.d").data(GROUPS).join("rect").attr("class",G=>"f"+G.g).attr("x",(G,i)=>x(i)).attr("width",x.bandwidth()).attr("y",G=>y(below(G))).attr("height",G=>y(0)-y(below(G))).attr("rx",3);
 s.selectAll("text.v").data(GROUPS).join("text").attr("class","lbl").attr("text-anchor","middle").attr("x",(G,i)=>x(i)+x.bandwidth()/2).attr("y",G=>y(below(G))-5).text(G=>pct(below(G)));}
// 2 ecdf
{const s=svg("#c-ecdf",W,H),M={t:20,r:8,b:34,l:40},pw=(W-M.l-M.r-20)/2,y=d3.scaleLinear().domain([0,1]).range([H-M.b,M.t]);
 ["F","M"].forEach((sx,k)=>{const x0=M.l+k*(pw+20),x=d3.scaleLinear().domain([0.5,3.2]).range([x0,x0+pw]);
  yAxis(s,y,x0,pw,k?"":d3.format(".0%"));xAxisB(s,x,H-M.b,undefined,4);s.append("text").attr("class","ptitle").attr("x",x0).attr("y",11).text(SEX[sx]);
  limLine(s,x(L),x(L),M.t,H-M.b);
  GROUPS.filter(G=>G.s===sx).forEach(G=>{const v=G.ppl.map(p=>p.cap).sort(d3.ascending),pts=[[0.5,0],...v.map((c,i)=>[c,(i+1)/v.length]),[3.2,1]];
   s.append("path").attr("fill","none").attr("class","k"+G.g).attr("stroke-width",2).attr("d",d3.line().curve(d3.curveStepAfter).x(d=>x(d[0])).y(d=>y(d[1]))(pts));});});
 label(s,(W+M.l)/2,H-4,"Torque the person can apply (N·m)");}
// 3 strip
{const s=svg("#c-strip",W,H),M={t:10,r:8,b:34,l:40},x=d3.scaleBand().domain(GROUPS.map((G,i)=>i)).range([M.l,W-M.r]).padding(.2),y=d3.scaleLinear().domain([0,3.4]).range([H-M.b,M.t]);
 yAxis(s,y,M.l,W-M.l-M.r,d3.format(".1f"));xAxisB(s,x,H-M.b,null);s.selectAll(".axis text").filter(function(){return /^\d$/.test(this.textContent)}).text(i=>shortName(GROUPS[i]));
 limLine(s,M.l,W-M.r,y(L),y(L));
 GROUPS.forEach((G,i)=>s.append("g").selectAll("circle").data(G.ppl).join("circle").attr("class","f"+G.g).attr("stroke","var(--panel)")
   .attr("cx",(p,j)=>x(i)+x.bandwidth()/2+((j*7919)%100/100-.5)*x.bandwidth()*.8).attr("cy",p=>y(p.cap)).attr("r",3.5).attr("fill-opacity",p=>p.cap<L?1:.4));
 label(s,12,(H-M.b+M.t)/2,"Torque (N·m)","middle",true);}
// 4 box
{const s=svg("#c-box",W,H),M={t:10,r:8,b:34,l:40},x=d3.scaleBand().domain(GROUPS.map((G,i)=>i)).range([M.l,W-M.r]).padding(.35),y=d3.scaleLinear().domain([0,3.4]).range([H-M.b,M.t]);
 yAxis(s,y,M.l,W-M.l-M.r,d3.format(".1f"));xAxisB(s,x,H-M.b,null);s.selectAll(".axis text").filter(function(){return /^\d$/.test(this.textContent)}).text(i=>shortName(GROUPS[i]));
 GROUPS.forEach((G,i)=>{const v=G.ppl.map(p=>p.cap).sort(d3.ascending),q=[.25,.5,.75].map(k=>d3.quantile(v,k)),cx=x(i)+x.bandwidth()/2,bw=x.bandwidth();
  s.append("line").attr("x1",cx).attr("x2",cx).attr("y1",y(v[0])).attr("y2",y(v[v.length-1])).attr("stroke","var(--ink2)");
  s.append("rect").attr("class","f"+G.g).attr("x",cx-bw/2).attr("width",bw).attr("y",y(q[2])).attr("height",y(q[0])-y(q[2])).attr("rx",3);
  s.append("line").attr("x1",cx-bw/2).attr("x2",cx+bw/2).attr("y1",y(q[1])).attr("y2",y(q[1])).attr("stroke","var(--panel)").attr("stroke-width",2.5);});
 limLine(s,M.l,W-M.r,y(L),y(L));label(s,12,(H-M.b+M.t)/2,"Torque (N·m)","middle",true);}
// 5 waffle
{const s=svg("#c-waffle",W,H),cw=W/3,ch=(H-10)/2,k=.72,gp=3;
 GROUPS.forEach((G,i)=>{const ox=(i%3)*cw+12,oy=Math.floor(i/3)*ch+6,ppl=[...G.ppl].sort((a,b)=>a.cap-b.cap),n=ppl.filter(p=>p.cap<L).length;
  s.append("text").attr("class","ptitle").attr("x",ox).attr("y",oy+12).text(G.name);
  s.append("text").attr("class","lbl").attr("x",ox).attr("y",oy+28).text(`${n} of 30 can't`);
  s.append("g").selectAll("path").data(ppl).join("path").attr("d",PERSON)
   .attr("transform",(p,j)=>`translate(${ox+(j%10)*(PW*k+gp)},${oy+34+Math.floor(j/10)*(PH*k+gp)}) scale(${k})`)
   .attr("class",p=>p.cap<L?"f"+G.g:null).attr("fill",p=>p.cap<L?null:"none").attr("stroke",p=>p.cap<L?"none":`var(--a${G.g})`).attr("stroke-width",1.6);});}
// 6 cleveland
{const s=svg("#c-cleve",W,H),M={t:26,r:16,b:30,l:110},y=d3.scaleBand().domain(GROUPS.map((G,i)=>i)).range([M.t,H-M.b]).padding(.4),x=d3.scaleLinear().domain([0,1]).range([M.l,W-M.r]);
 s.append("g").attr("class","grid").attr("transform",`translate(0,${H-M.b})`).call(d3.axisBottom(x).ticks(5).tickSize(-(H-M.t-M.b)).tickFormat(""));
 xAxisB(s,x,H-M.b,d3.format(".0%"),5);
 s.append("g").attr("class","axis").attr("transform",`translate(${M.l},0)`).call(d3.axisLeft(y).tickSize(0).tickFormat(i=>GROUPS[i].name)).select("path").remove();
 const sym=[d3.symbolCircle,d3.symbolDiamond,d3.symbolSquare];
 GROUPS.forEach((G,i)=>{const v=LIMITS.map(l=>G.ppl.filter(p=>p.cap<l.v).length/30),cy=y(i)+y.bandwidth()/2;
  s.append("line").attr("x1",x(v[0])).attr("x2",x(v[2])).attr("y1",cy).attr("y2",cy).attr("stroke","var(--line)").attr("stroke-width",3);
  v.forEach((d,k)=>s.append("path").attr("class","f"+G.g).attr("stroke","var(--panel)").attr("d",d3.symbol(sym[k],70)()).attr("transform",`translate(${x(d)},${cy})`));});
 s.append("text").attr("class","alabel").attr("x",M.l).attr("y",12).text("● 1.1 N·m   ◆ 1.37 N·m   ■ 1.8 N·m — share who can't reach");}
// 7 heatmap group x limit
const LIMS=d3.range(0.8,2.41,0.1).map(v=>+v.toFixed(1));
{const s=svg("#c-heat",W,H),M={t:10,r:8,b:34,l:110},x=d3.scaleBand().domain(LIMS).range([M.l,W-M.r]).padding(.06),y=d3.scaleBand().domain(GROUPS.map((G,i)=>i)).range([M.t,H-M.b]).padding(.06);
 GROUPS.forEach((G,i)=>LIMS.forEach(l=>{const v=G.ppl.filter(p=>p.cap<l).length/30;
  s.append("rect").attr("x",x(l)).attr("y",y(i)).attr("width",x.bandwidth()).attr("height",y.bandwidth()).attr("rx",2).attr("fill",oramp(v));
  if([1.1,1.4,1.8].includes(l))s.append("text").attr("x",x(l)+x.bandwidth()/2).attr("y",y(i)+y.bandwidth()/2+4).attr("text-anchor","middle").attr("font-size",10).attr("fill",inkOn(v)).text(Math.round(v*100));}));
 s.append("g").attr("class","axis").attr("transform",`translate(0,${H-M.b})`).call(d3.axisBottom(x).tickValues(LIMS.filter((l,i)=>i%2===0)));
 s.append("g").attr("class","axis").attr("transform",`translate(${M.l},0)`).call(d3.axisLeft(y).tickSize(0).tickFormat(i=>GROUPS[i].name)).select("path").remove();
 label(s,(W+M.l)/2,H-4,"Required opening torque (N·m) · cell = % who can't reach it");}
// 8 slope
{const s=svg("#c-slope",W,H),M={t:20,r:120,b:24,l:120},y=d3.scaleLinear().domain([0,1]).range([H-M.b,M.t]);
 yAxis(s,y,M.l,W-M.l-M.r,d3.format(".0%"));
 [["Dominant hand",M.l],["Other hand",W-M.r]].forEach(([t,xx])=>s.append("text").attr("class","ptitle").attr("x",xx).attr("y",12).attr("text-anchor","middle").text(t));
 GROUPS.forEach(G=>{const a=G.ppl.filter(p=>p.cap<L).length/30,b=G.ppl.filter(p=>p.capN<L).length/30;
  s.append("line").attr("x1",M.l).attr("x2",W-M.r).attr("y1",y(a)).attr("y2",y(b)).attr("class","k"+G.g).attr("stroke-width",2);
  s.append("circle").attr("cx",W-M.r).attr("cy",y(b)).attr("r",3.5).attr("class","f"+G.g);
  s.append("text").attr("class","alabel").attr("x",W-M.r+8).attr("y",y(b)+4).text(`${G.name} ${pct(b)}`);});}
// 9 ridgelines (KDE)
{const s=svg("#c-ridge",W,H),M={t:14,r:8,b:30,l:110},x=d3.scaleLinear().domain([0.3,3.4]).range([M.l,W-M.r]),y=d3.scaleBand().domain(GROUPS.map((G,i)=>i)).range([M.t,H-M.b]).paddingInner(0);
 xAxisB(s,x,H-M.b,undefined,6);
 s.append("g").attr("class","axis").attr("transform",`translate(${M.l},0)`).call(d3.axisLeft(y).tickSize(0).tickFormat(i=>GROUPS[i].name)).select("path").remove();
 const xs=d3.range(0.3,3.4,0.03),kde=(v,bw=.18)=>xs.map(t=>[t,d3.mean(v,c=>Math.exp(-.5*((t-c)/bw)**2)/(bw*Math.sqrt(2*Math.PI)))]);
 GROUPS.forEach((G,i)=>{const d=kde(G.ppl.map(p=>p.cap)),base=y(i)+y.bandwidth(),hy=d3.scaleLinear().domain([0,1.4]).range([base,base-y.bandwidth()*1.6]);
  s.append("path").attr("class","f"+G.g).attr("fill-opacity",.75).attr("stroke","var(--panel)").attr("d",d3.area().x(p=>x(p[0])).y0(base).y1(p=>hy(p[1]))(d));});
 limLine(s,x(L),x(L),M.t,H-M.b);label(s,(W+M.l)/2,H-2,"Torque (N·m), smoothed");}
// 10 diverging margin
{const s=svg("#c-div",W,H),M={t:10,r:30,b:34,l:110},y=d3.scaleBand().domain(GROUPS.map((G,i)=>i)).range([M.t,H-M.b]).padding(.3),x=d3.scaleLinear().domain([-0.6,1]).range([M.l,W-M.r]);
 s.append("g").attr("class","grid").attr("transform",`translate(0,${H-M.b})`).call(d3.axisBottom(x).ticks(6).tickSize(-(H-M.t-M.b)).tickFormat(""));
 xAxisB(s,x,H-M.b,d=>(d>0?"+":"")+d.toFixed(1),6);
 s.append("g").attr("class","axis").attr("transform",`translate(${M.l},0)`).call(d3.axisLeft(y).tickSize(0).tickFormat(i=>GROUPS[i].name)).select("path").remove();
 s.append("line").attr("x1",x(0)).attr("x2",x(0)).attr("y1",M.t).attr("y2",H-M.b).attr("stroke","var(--ink2)");
 GROUPS.forEach((G,i)=>{const m=d3.median(G.ppl,p=>p.cap)-L;
  s.append("rect").attr("x",Math.min(x(0),x(m))).attr("width",Math.abs(x(m)-x(0))).attr("y",y(i)).attr("height",y.bandwidth()).attr("rx",3).attr("fill",m<0?"var(--neg)":"var(--a1)");
  s.append("text").attr("class","lbl").attr("x",x(m)+(m<0?-4:4)).attr("y",y(i)+y.bandwidth()/2+4).attr("text-anchor",m<0?"end":"start").text((m>0?"+":"")+m.toFixed(2));});
 label(s,(W+M.l)/2,H-4,"Median torque minus 1.37 N·m (N·m) · red = median person falls short");}
// 11 bottle heatmap
{const s=svg("#c-bottle",W,H),M={t:10,r:8,b:34,l:110},x=d3.scaleBand().domain([..."ABCDE"]).range([M.l,W-M.r]).padding(.06),y=d3.scaleBand().domain(GROUPS.map((G,i)=>i)).range([M.t,H-M.b]).padding(.06);
 GROUPS.forEach((G,i)=>[..."ABCDE"].forEach((m,k)=>{const v=G.ppl.filter(p=>p.dom[k]<L).length/30;
  s.append("rect").attr("x",x(m)).attr("y",y(i)).attr("width",x.bandwidth()).attr("height",y.bandwidth()).attr("rx",2).attr("fill",oramp(v));
  s.append("text").attr("x",x(m)+x.bandwidth()/2).attr("y",y(i)+y.bandwidth()/2+4).attr("text-anchor","middle").attr("font-size",11).attr("fill",inkOn(v)).text(pct(v));}));
 s.append("g").attr("class","axis").attr("transform",`translate(0,${H-M.b})`).call(d3.axisBottom(x).tickFormat(m=>`Bottle ${m} (${BOTTLES[m].cap} mm cap)`));
 s.append("g").attr("class","axis").attr("transform",`translate(${M.l},0)`).call(d3.axisLeft(y).tickSize(0).tickFormat(i=>GROUPS[i].name)).select("path").remove();
 label(s,(W+M.l)/2,H-4,"% who can't reach 1.37 N·m on each bottle");}

// ---- dashboard directions (wireframes)
const DIRS=[
 {t:"A · Analyst",who:"For: engineers who already read distribution charts.",
  box:[[0,0,100,10,"limit buttons"],[0,13,32,12,"tile"],[34,13,32,12,"tile"],[68,13,32,12,"tile"],[0,28,60,34,"cumulative curves"],[62,28,38,34,"people × age"],[0,65,60,22,"boost bars"],[62,65,38,22,"bottle bars"],[0,90,100,10,"table"]],
  good:"Complete and exact; this is v1.",bad:"The lead chart (cumulative curves) needs explaining; too much for a proposal reader."},
 {t:"B · Story poster",who:"For: a design review or proposal page, read once, top to bottom.",
  box:[[0,0,100,12,"headline sentence"],[0,15,100,40,"waffle: 180 people"],[0,58,48,28,"one bar chart"],[52,58,48,28,"one quote / photo"],[0,89,100,11,"source note"]],
  good:"Gets the point across in 10 seconds; very human.",bad:"Nothing to explore; can't help choose a design target."},
 {t:"C · Sizing tool",who:"For: you, using it to set the Lattice Kit's torque target.",
  box:[[0,0,100,10,"limit slider + presets"],[0,13,100,30,"waffle (hero)"],[0,46,60,30,"heatmap group × limit"],[62,46,38,30,"boost needed"],[0,79,60,21,"bottle × group heatmap"],[62,79,38,21,"table"]],
  good:"Answers the question and turns it into a target (×boost) for any limit; opens with the human view.",bad:"More controls; the heatmap colour needs printed numbers to be exact."}];
const dirs=d3.select("#dirs");
DIRS.forEach(d=>{const c=dirs.append("div").attr("class","card");c.append("h2").text(d.t);c.append("p").attr("class","note").text(d.who);
  const s=c.append("svg").attr("class","wf").attr("viewBox","0 0 200 160");
  d.box.forEach(([x,y,w,h,t])=>{s.append("rect").attr("x",x*2).attr("y",y*1.6).attr("width",w*2-2).attr("height",h*1.6-2).attr("rx",3);
    s.append("text").attr("x",x*2+4).attr("y",y*1.6+11).text(t);});
  c.append("div").attr("class","pc").html(`<div><b>Good:</b> ${d.good}</div><div><b>Weak:</b> ${d.bad}</div>`);});
d3.select("#choice").html(`<p style="margin:0 0 6px"><b>Chosen: design C (sizing tool)</b>, opening with the waffle from design B. The purpose is to size the Adaptive Lattice Kit,
so the dashboard must turn "who can't" into "how much boost". It also has to read cold for a reviewer.</p>
<p class="note" style="margin:0"><b>Views:</b> waffle (5), heatmap group × limit (7), boost bars, bottle × group heatmap (11), table.
<b>Dropped:</b> cumulative curves (hard to read), box plots and diverging bars (show the median, but the weakest users are the design target),
ridgelines (smoothing invents detail at n=30), slope (now a number in the table). <b>One filter:</b> a limit slider (0.8–2.4 N·m) with the three named limits as presets.
<b>Colour:</b> blue ramp = age group (ordered), one-hue orange = share who can't reach (sequential), dashed black line = the limit (no red, so it never competes with the orange).</p>`);
"""
(out / "silva-torque-options.html").write_text(B.page("Cap Torque Options", GAL_BODY + EXTRA_CSS, GAL_JS), encoding="utf-8")

# ------------------------------------------------------------------ dashboard v2 (design C)
DB_BODY = """<div class="wrap">
<h1>Nearly half of women 56+ can't twist a cap to the industry target</h1>
<p class="sub">180 healthy adults twisted the caps of five 2-litre bottles as hard as they could (Silva 2017). Set the torque a cap needs to open.
The dashboard shows who can't produce it with their dominant hand, and how much boost an opening aid such as the Adaptive Lattice Kit must give.</p>
<style>
.bar{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center;margin:0 0 14px}
.seg{display:inline-flex;border:1px solid var(--line);border-radius:8px;overflow:hidden;flex-wrap:wrap}
.seg button{background:var(--panel);color:var(--ink);border:0;border-left:1px solid var(--line);padding:6px 10px;font:inherit;font-size:13px;cursor:pointer}
.seg button:first-child{border-left:0}.seg button[aria-pressed="true"]{background:var(--ink);color:var(--bg)}
input[type=range]{width:220px;accent-color:var(--lim)} .big{font-size:18px;font-weight:650;font-variant-numeric:tabular-nums;min-width:86px}
.g2{display:grid;grid-template-columns:3fr 2fr;gap:12px;margin-bottom:12px}
table{width:100%;border-collapse:collapse;font-size:12.5px}
th{text-align:left;color:var(--ink2);font-weight:500;border-bottom:1px solid var(--line);padding:5px 6px}
td{padding:5px 6px;border-bottom:1px solid var(--grid)} .num{text-align:right;font-variant-numeric:tabular-nums}
tbody tr{cursor:pointer} tbody tr:hover,tbody tr.on{background:var(--grid)}
.legendbar{display:flex;flex-wrap:wrap;gap:8px 22px;align-items:center;padding:10px 14px;margin:0 0 12px;font-size:12.5px;color:var(--ink2)}
.legendbar .it{display:inline-flex;align-items:center;gap:6px;flex-wrap:wrap}.legendbar b{color:var(--ink);font-weight:600}
.legendbar svg{display:inline-block;overflow:visible}
@media (max-width:860px){.g2{grid-template-columns:1fr}}
</style>
<div class="bar"><span>Torque needed to open:</span>
 <input type="range" id="slider" min="0.8" max="2.4" step="0.01" aria-label="Required opening torque in N·m"><span class="big" id="lv"></span>
 <div class="seg" id="presets" role="group" aria-label="Named limits"></div><span class="note" id="limwhat" style="margin:0"></span></div>
<div class="card legendbar" id="key" aria-label="Legend"></div>
<div class="card" style="margin-bottom:12px"><h2 id="h1"></h2>
 <p class="note">Each figure is one person, weakest on the left. <b>Filled = can't reach the torque.</b> Hover for their numbers; click a group to follow it.</p>
 <div id="v1"></div></div>
<div class="g2">
 <div class="card"><h2>2 · Where each group tips over</h2>
 <p class="note">Share who can't reach each required torque (darker = more people shut out). The black-and-white outline marks your setting.</p><div id="v2"></div></div>
 <div class="card"><h2>3 · Boost an opening aid must give</h2>
 <p class="note">Torque multiplier so that 95% of the group can reach your setting (setting ÷ the group's 5th percentile). Hatched = already enough.</p><div id="v3"></div></div>
</div>
<div class="g2">
 <div class="card"><h2>4 · Bottles with taller caps shut fewer people out</h2>
 <p class="note">Same people, five 2 L bottles (outlines traced from the dataset's drawings; filled = the cap). Cells show the share who can't reach your setting on each.
 A and B have 12.5 mm caps; C, D and E have 15 mm caps, and people twisted about 21% harder on them. The data can't separate cap height from body shape, so this is a likely link, not a proven cause.</p><div id="v4"></div></div>
 <div class="card"><h2>All groups</h2><div id="tbl"></div></div>
</div>
<p class="src">Data: Silva D.C. (2017) <i>Torque Forces on Soft Drinks PET Packaging</i>, Mendeley Data, doi:10.17632/yfmbp363rp.1, CC BY 4.0: 180 adults (30 per age × sex group),
5 bottle models, both hands, 2 tries each. A person's torque = best of 2 tries with the dominant hand, averaged over the 5 bottles. Everyone was healthy (no musculoskeletal symptoms
in the past 12 months), so people with arthritis will do worse. Named limits from the project's literature table (analysis/opening_torque_dataset.csv). The "56+" sheet includes one 55-year-old.</p>
</div>"""

DB_JS = COMMON_JS + r"""
let L=1.37, sel={g:2,s:"F"};
const isSel=G=>sel&&sel.g===G.g&&sel.s===G.s, on=G=>!sel||isSel(G);
function select(G){sel=isSel(G)?null:{g:G.g,s:G.s};update();}
const slider=d3.select("#slider").property("value",L).on("input",function(){L=+this.value;update();});
d3.select("#presets").selectAll("button").data(LIMITS).join("button").text(d=>`${d.v} · ${d.name}`).on("click",(e,d)=>{L=d.v;slider.property("value",L);update();});
const boost=G=>Math.max(1,L/d3.quantile(G.ppl.map(p=>p.cap).sort(d3.ascending),.05));
const below=(G,f=p=>p.cap)=>G.ppl.filter(p=>f(p)<L).length;

// ---- legend: every encoding on the page, explained once
const icon=(fill,stroke)=>`<svg width="12" height="18" viewBox="0 0 17 26" style="width:12px;height:18px"><path d="${PERSON}" fill="${fill}" stroke="${stroke}" stroke-width="1.6"/></svg>`;
d3.select("#key").html(`
 <span class="it"><b>Age group</b> ${AGES.map((a,g)=>`<span class="sw" style="background:var(--a${g})"></span>${a}`).join(" ")}</span>
 <span class="it">${icon("var(--a2)","none")} can't reach the setting ${icon("none","var(--a2)")} can reach it</span>
 <span class="it"><b>Share who can't reach</b> 0% <span style="display:inline-block;width:110px;height:10px;border-radius:2px;background:linear-gradient(90deg,var(--o1),var(--o5),var(--o9))"></span> 100%</span>
 <span class="it"><svg width="22" height="12" style="width:22px;height:12px"><rect x="1" y="1" width="20" height="10" rx="2" fill="none" stroke="var(--lim)" stroke-width="2.5"/><rect x="1" y="1" width="20" height="10" rx="2" fill="none" stroke="var(--panel)" stroke-width="1"/></svg> your setting</span>
 <span class="it"><svg width="22" height="12" style="width:22px;height:12px"><defs><pattern id="kh" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="5" stroke="var(--muted)" stroke-width="1.5"/></pattern></defs><rect width="22" height="12" rx="2" fill="url(#kh)"/></svg> no boost needed</span>
 <span class="it"><svg width="16" height="22" viewBox="0 0 120 330" style="width:16px;height:22px"><rect x="44" y="0" width="31" height="15" fill="var(--ink)"/><path d="M47 15 L47 22 Q10 80 8 140 L8 320 L112 320 L112 140 Q110 80 73 22 L73 15" fill="none" stroke="var(--ink2)" stroke-width="7"/></svg> filled = bottle cap</span>`);

// ---- 1 waffle
const W1=1120,H1=190,s1=svg("#v1",W1,H1),cw=W1/3,gp=4;
const waf=GROUPS.map((G,i)=>{const ox=(i%3)*cw+4,oy=Math.floor(i/3)*95,g=s1.append("g").style("cursor","pointer").on("click",()=>select(G));
  const ppl=[...G.ppl].sort((a,b)=>a.cap-b.cap);
  g.append("text").attr("class","ptitle").attr("x",ox).attr("y",oy+14).text(G.name);
  const cnt=g.append("text").attr("class","lbl").attr("x",ox+150).attr("y",oy+14);
  const cells=g.selectAll("path").data(ppl).join("path").attr("d",PERSON).attr("pointer-events","bounding-box")
    .attr("transform",(p,j)=>`translate(${ox+(j%15)*(PW+gp)},${oy+22+Math.floor(j/15)*(PH+gp)})`)
    .attr("stroke",`var(--a${G.g})`).attr("stroke-width",1.4)
    .on("mousemove",(e,p)=>showTip(e,`<b>${p.s==="F"?"Woman":"Man"}, ${p.age}</b><br>Typical torque <b>${p.cap.toFixed(2)} N·m</b> (other hand ${p.capN.toFixed(2)})<br>
      ${p.cap<L?`Can't reach ${L.toFixed(2)} N·m: needs ×${(L/p.cap).toFixed(2)}`:`Reaches ${L.toFixed(2)} N·m`}`)).on("mouseleave",hideTip);
  return {G,cells,cnt,g};});

// ---- 2 heatmap group x limit
const LIMS=d3.range(0.8,2.41,0.1).map(v=>+v.toFixed(1));
const W2=660,H2=250,M2={t:8,r:8,b:36,l:110},s2=svg("#v2",W2,H2);
const x2=d3.scaleBand().domain(LIMS).range([M2.l,W2-M2.r]).padding(.06),y2=d3.scaleBand().domain(GROUPS.map((G,i)=>i)).range([M2.t,H2-M2.b]).padding(.08);
const heat=s2.append("g").selectAll("g").data(GROUPS.flatMap((G,i)=>LIMS.map(l=>({G,i,l,v:G.ppl.filter(p=>p.cap<l).length/30})))).join("g");
heat.append("rect").attr("x",d=>x2(d.l)).attr("y",d=>y2(d.i)).attr("width",x2.bandwidth()).attr("height",y2.bandwidth()).attr("rx",2).attr("fill",d=>oramp(d.v))
  .on("mousemove",(e,d)=>showTip(e,`<b>${d.G.name}</b><br>${pct(d.v)} can't reach ${d.l.toFixed(1)} N·m`)).on("mouseleave",hideTip)
  .on("click",(e,d)=>{L=d.l;slider.property("value",L);update();});
heat.append("text").attr("x",d=>x2(d.l)+x2.bandwidth()/2).attr("y",d=>y2(d.i)+y2.bandwidth()/2+3.5).attr("text-anchor","middle").attr("font-size",9.5)
  .attr("pointer-events","none").attr("fill",d=>inkOn(d.v)).text(d=>Math.round(d.v*100));
s2.append("g").attr("class","axis").attr("transform",`translate(0,${H2-M2.b})`).call(d3.axisBottom(x2).tickValues(LIMS.filter((l,i)=>i%2===0)));
const ylab2=s2.append("g").attr("class","axis").attr("transform",`translate(${M2.l},0)`).call(d3.axisLeft(y2).tickSize(0).tickFormat(i=>GROUPS[i].name));ylab2.select("path").remove();
ylab2.selectAll(".tick").style("cursor","pointer").on("click",(e,i)=>select(GROUPS[i]));
label(s2,(W2+M2.l)/2,H2-4,"Required opening torque (N·m) · cells show % who can't reach it");
// Two-tone ring (dark outer, light inner) so the setting reads on both pale and dark cells, without relying on hue.
const mark2=s2.append("g").attr("pointer-events","none");
mark2.append("rect").attr("fill","none").attr("stroke","var(--lim)").attr("stroke-width",4).attr("rx",3);
mark2.append("rect").attr("fill","none").attr("stroke","var(--panel)").attr("stroke-width",1.5).attr("rx",3);

// ---- 3 boost
const W3=440,H3=250,M3={t:8,r:56,b:30,l:110},s3=svg("#v3",W3,H3);
s3.append("defs").append("pattern").attr("id","hatch").attr("width",6).attr("height",6).attr("patternUnits","userSpaceOnUse").attr("patternTransform","rotate(45)")
  .append("line").attr("x1",0).attr("y1",0).attr("x2",0).attr("y2",6).attr("stroke","var(--muted)").attr("stroke-width",1.5);
const y3=d3.scaleBand().domain(GROUPS.map((G,i)=>i)).range([M3.t,H3-M3.b]).padding(.28),x3=d3.scaleLinear().domain([1,3.4]).range([M3.l,W3-M3.r]);
s3.append("g").attr("class","grid").attr("transform",`translate(0,${H3-M3.b})`).call(d3.axisBottom(x3).ticks(6).tickSize(-(H3-M3.t-M3.b)).tickFormat(""));
s3.append("g").attr("class","axis").attr("transform",`translate(0,${H3-M3.b})`).call(d3.axisBottom(x3).ticks(6).tickFormat(d=>"×"+d3.format(".1f")(d)));
s3.append("g").attr("class","axis").attr("transform",`translate(${M3.l},0)`).call(d3.axisLeft(y3).tickSize(0).tickFormat(i=>GROUPS[i].name)).select("path").remove();
const b3=s3.append("g").selectAll("g").data(GROUPS).join("g").style("cursor","pointer").on("click",(e,G)=>select(G));
b3.append("rect").attr("x",x3(1)).attr("y",(G,i)=>y3(i)).attr("height",y3.bandwidth()).attr("rx",3);
b3.append("text").attr("class","lbl").attr("y",(G,i)=>y3(i)+y3.bandwidth()/2+4);

// ---- 4 bottle heatmap
const W4=660,H4=370,M4={t:112,r:8,b:44,l:110},s4=svg("#v4",W4,H4);
const x4=d3.scaleBand().domain([..."ABCDE"]).range([M4.l,W4-M4.r]).padding(.06),y4=d3.scaleBand().domain(GROUPS.map((G,i)=>i)).range([M4.t,H4-M4.b]).padding(.08);
const cells4=s4.append("g").selectAll("g").data(GROUPS.flatMap((G,i)=>[..."ABCDE"].map((m,k)=>({G,i,m,k})))).join("g");
cells4.append("rect").attr("x",d=>x4(d.m)).attr("y",d=>y4(d.i)).attr("width",x4.bandwidth()).attr("height",y4.bandwidth()).attr("rx",2)
  .on("mousemove",(e,d)=>showTip(e,`<b>${d.G.name}, bottle ${d.m}</b><br>${pct(d.v)} can't reach ${L.toFixed(2)} N·m`)).on("mouseleave",hideTip);
cells4.append("text").attr("x",d=>x4(d.m)+x4.bandwidth()/2).attr("y",d=>y4(d.i)+y4.bandwidth()/2+4).attr("text-anchor","middle").attr("font-size",11.5).attr("pointer-events","none");
const ax4=s4.append("g").attr("class","axis").attr("transform",`translate(0,${H4-M4.b})`).call(d3.axisBottom(x4).tickFormat(m=>"Bottle "+m));
ax4.selectAll(".tick text").append("tspan").attr("x",0).attr("dy","1.25em").text(m=>`${BOTTLES[m].cap} mm cap`);
const bg4=s4.append("g");
[..."ABCDE"].forEach(m=>{const cx=x4(m)+x4.bandwidth()/2;drawBottle(bg4,m,cx,6,.3);
  bg4.append("rect").attr("x",x4(m)).attr("y",0).attr("width",x4.bandwidth()).attr("height",M4.t-6).attr("fill","transparent")
    .on("mousemove",e=>showTip(e,`<b>Bottle ${m}</b>: ${BOTTLES[m].desc}<br>Cap Ø31 × ${BOTTLES[m].cap} mm tall`)).on("mouseleave",hideTip);});
const ylab4=s4.append("g").attr("class","axis").attr("transform",`translate(${M4.l},0)`).call(d3.axisLeft(y4).tickSize(0).tickFormat(i=>GROUPS[i].name));ylab4.select("path").remove();
ylab4.selectAll(".tick").style("cursor","pointer").on("click",(e,i)=>select(GROUPS[i]));

// ---- table
const T=d3.select("#tbl").append("table");
T.append("thead").html(`<tr><th>Group</th><th class="num">Median</th><th class="num">5th pct</th><th class="num">Can't · dominant</th><th class="num">Can't · other hand</th><th class="num">Boost</th></tr>`);
const tb=T.append("tbody");

function update(){
  const lim=LIMITS.find(d=>Math.abs(d.v-L)<.005);
  d3.select("#lv").text(L.toFixed(2)+" N·m");
  d3.selectAll("#presets button").attr("aria-pressed",d=>Math.abs(d.v-L)<.005?"true":"false");
  d3.select("#limwhat").text(lim?lim.what:"custom setting");
  const nAll=GROUPS.reduce((s,G)=>s+below(G),0);
  d3.select("#h1").text(`1 · ${nAll} of 180 people can't reach ${L.toFixed(2)} N·m`);
  // waffle
  waf.forEach(w=>{const n=below(w.G);w.cnt.text(`${n} of 30 can't`);
    w.g.style("opacity",on(w.G)?1:.35);
    w.cells.attr("fill",p=>p.cap<L?`var(--a${w.G.g})`:"none").attr("stroke-width",isSel(w.G)?2:1.4);});
  // heatmap
  // Fade only the cell colour for unselected groups; their numbers switch to muted ink so they stay legible.
  heat.select("rect").style("opacity",d=>on(d.G)?1:.3);
  heat.select("text").attr("fill",d=>on(d.G)?inkOn(d.v):"var(--muted)");
  const li=LIMS.reduce((b,l)=>Math.abs(l-L)<Math.abs(b-L)?l:b,LIMS[0]);
  mark2.selectAll("rect").attr("x",x2(li)-1).attr("y",M2.t-1).attr("width",x2.bandwidth()+2).attr("height",H2-M2.b-M2.t+2);
  ylab2.selectAll(".tick text").style("font-weight",i=>isSel(GROUPS[i])?700:400);
  // boost
  b3.each(function(G){const b=boost(G),g=d3.select(this),w=Math.max(4,x3(Math.min(b,3.4))-x3(1));
    g.select("rect").attr("width",w).attr("fill",b<=1.0001?"url(#hatch)":`var(--a${G.g})`).attr("stroke",isSel(G)?"var(--sel)":"none").attr("stroke-width",1.5).style("opacity",on(G)?1:.3);
    g.select("text").attr("x",x3(1)+w+6).style("opacity",on(G)?1:.4).text(b<=1.0001?"already enough":"×"+b.toFixed(2));});
  // bottles
  cells4.each(d=>{d.v=d.G.ppl.filter(p=>p.dom[d.k]<L).length/30;});
  cells4.select("rect").style("opacity",d=>on(d.G)?1:.3);
  cells4.select("rect").attr("fill",d=>oramp(d.v));
  cells4.select("text").attr("fill",d=>on(d.G)?inkOn(d.v):"var(--muted)").text(d=>pct(d.v));
  ylab4.selectAll(".tick text").style("font-weight",i=>isSel(GROUPS[i])?700:400);
  // table
  tb.selectAll("tr").data(GROUPS).join("tr").classed("on",isSel).on("click",(e,G)=>select(G))
    .html(G=>{const c=G.ppl.map(p=>p.cap).sort(d3.ascending);
      return `<td><span class="sw" style="background:var(--a${G.g})"></span>${G.name}</td><td class="num">${d3.median(c).toFixed(2)}</td><td class="num">${d3.quantile(c,.05).toFixed(2)}</td>
      <td class="num">${below(G)} / 30</td><td class="num">${below(G,p=>p.capN)} / 30</td><td class="num">×${boost(G).toFixed(2)}</td>`;});
}
update();
"""
(out / "silva-torque-dashboard-v2.html").write_text(B.page("Cap Torque Sizing", DB_BODY + EXTRA_CSS, DB_JS), encoding="utf-8")
print("wrote silva-torque-options.html and silva-torque-dashboard-v2.html")
