#!/usr/bin/env python3
"""Reshape Silva 2017 opening_force.ods into one tidy row per measurement, and profile it.
Usage: silva_tidy.py ODS_PATH OUT_CSV"""
import csv, sys, statistics as st, collections, re
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from ods_dump import sheets

src, out = sys.argv[1], sys.argv[2]
MODELS, HANDS, TRIALS = "ABCDE", ["right", "left"], ["M01", "M02"]
rows, issues = [], []
for name, sh in sheets(src):
    m = re.fullmatch(r"(\d+)(?:-(\d+))?([FM])", name)
    group = name[:-1] + ("+" if not m.group(2) else "")
    sex = m.group(3)
    for r in sh[3:]:
        if not r or not r[0].strip().isdigit():
            continue
        pid, birth, age, dom = r[0], r[1], r[2], r[3]
        vals = r[4:24]
        if len(vals) < 20 or any(v.strip() == "" for v in vals):
            issues.append(f"{name} id {pid}: {20 - sum(1 for v in vals if v.strip())} missing values")
        dom_hand = {"Right-Handed": "right", "Left-Handed": "left"}.get(dom, "ambidextrous")
        for k, v in enumerate(vals):
            if v.strip() == "":
                continue
            model, hand, trial = MODELS[k // 4], HANDS[(k // 2) % 2], TRIALS[k % 2]
            rows.append(dict(participant=f"{name}-{int(pid):02d}", age_group=group, sex=sex, age=int(age),
                             birth_date=birth, hand_dominance=dom_hand, model=model, hand=hand,
                             dominant_hand_used="yes" if hand == dom_hand else ("n/a" if dom_hand == "ambidextrous" else "no"),
                             trial=trial, torque_nm=float(v)))

with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader(); w.writerows(rows)

P = {r["participant"]: r for r in rows}
print(f"{len(rows)} measurements, {len(P)} participants -> {out}")
print("issues:", issues or "no missing values")
print("participants by sheet:", collections.Counter(r["participant"][:-3] for r in P.values()))
for g in sorted(set(r["age_group"] for r in rows)):
    ages = [r["age"] for r in P.values() if r["age_group"] == g]
    print(f"  age {g}: min {min(ages)} max {max(ages)} median {st.median(ages)}")
print("hand dominance:", collections.Counter(r["hand_dominance"] for r in P.values()))
t = sorted(r["torque_nm"] for r in rows)
print(f"torque N·m: min {t[0]} p5 {t[len(t)//20]} median {st.median(t)} p95 {t[19*len(t)//20]} max {t[-1]}")
print("lowest 5:", sorted(rows, key=lambda r: r["torque_nm"])[:5])
# trial-to-trial: big gaps between M01 and M02 flag possible slips
key = lambda r: (r["participant"], r["model"], r["hand"])
pairs = collections.defaultdict(dict)
for r in rows: pairs[key(r)][r["trial"]] = r["torque_nm"]
gaps = sorted(((abs(v["M01"] - v["M02"]), k, v) for k, v in pairs.items()), reverse=True)
print("largest trial gaps:", gaps[:5])
print("trial r:", round(st.correlation([v["M01"] for v in pairs.values()], [v["M02"] for v in pairs.values()]), 3))
# person max (best of either hand/trial/model) -> capability
pmax = collections.defaultdict(float); pdom = collections.defaultdict(float)
for r in rows:
    pmax[r["participant"]] = max(pmax[r["participant"]], r["torque_nm"])
for (g, s) in sorted(set((r["age_group"], r["sex"]) for r in rows)):
    v = sorted(pmax[p] for p, r in P.items() if r["age_group"] == g and r["sex"] == s)
    print(f"  best-ever torque {g}{s}: median {st.median(v):.2f} min {v[0]:.2f}")
print("median by model:", {m: round(st.median(r["torque_nm"] for r in rows if r["model"] == m), 3) for m in MODELS})
print("median by hand used dominant?:", {d: round(st.median(r["torque_nm"] for r in rows if r["dominant_hand_used"] == d), 3) for d in ("yes", "no", "n/a")})
print("median by sex:", {s: round(st.median(r["torque_nm"] for r in rows if r["sex"] == s), 3) for s in "FM"})
print("median by group:", {g: round(st.median(r["torque_nm"] for r in rows if r["age_group"] == g), 3) for g in sorted(set(r["age_group"] for r in rows))})
for lim in (1.0, 1.1, 1.37, 1.8, 2.0):
    # share of participants whose best dominant-hand attempt on a model is below the limit, worst model
    print(f"  limit {lim}: share of people whose BEST attempt ever < limit = {sum(pmax[p] < lim for p in P)/len(P):.1%}")
