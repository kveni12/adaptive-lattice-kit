"""Lotion cam ring, step 3: let each lobe set cover only caps it can serve.

Both earlier searches (cam_bo_lotion.py, cam_llm_lotion.py) split the 11 caps into up to 3 lobe sets by two diameter
cuts, so every cap belongs to some set. But C04 and C05 (pump-locks, 9 mm usable height) need ~15 mm of lobe with
lotion at any geometry, so they can never be served; they only make the set they sit in span more radii, which costs
lobes (more swing, more overlap). Here a set is any contiguous run of caps (in radius order) and caps outside every
set are simply not fitted by the ring.

Method (hybrid of the two searches): the GP from cam_bo_lotion trained on ALL lotion FEA so far (BO + LLM runs + the
dry runs) screens every set structure x pivot circle; alpha, band and web are fixed where both searches put them
(7.125 deg, 8 mm, 6 mm). The top candidates by conservative GP score (mean - 1 sigma) go to FEA, scored the same way.

    PY=../../../../fenicsx-sim/env/bin/python
    $PY cam_lotion_sets.py screen          # GP ranking -> cam_lotion_sets_screen.csv
    $PY cam_lotion_sets.py run 3           # FEA the top 3 -> cam_lotion_sets_evals.csv
    $PY cam_lotion_sets.py one 37 "C02,C03|C06|C07,C08,C09,C10,C11"   # FEA one chosen layout
    $PY cam_lotion_sets.py status
"""
import csv
import itertools
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cam_bo_lotion as bl   # noqa: E402
import cam_llm_lotion as ll  # noqa: E402

bl.LEAD_IN = 1.0                                         # the CAD's 1 mm lead-in chamfer carries no load
bl.base.GP_RESTARTS = 8                                  # ~300 points: 60 starts take ~40 min

FIXED = dict(alpha=7.125, t_band=8.0, w_web=6.0)
RO_GRID = np.round(np.arange(28.0, 38.01, 0.25), 2)                  # BO bounds were 25-38
NEVER = {"C04", "C05"}                                   # need ~15 mm, have 9 mm: unservable with lotion
MIN_HOLE_PITCH = 7.5                                     # mm between pivot-hole centres on one plate: M3 nut pocket
                                                          # (6.5 mm across corners) + 1 mm wall
SCREEN = os.path.join(HERE, "cam_lotion_sets_screen.csv")
EVALS = os.path.join(HERE, "cam_lotion_sets_evals.csv")
CAPS = bl.caps()
BYID = {c["id"]: c for c in CAPS}


def groups_str(groups):
    return "|".join(",".join(g) for g in groups)


def parse(s):
    return [g.split(",") for g in s.split("|")]


def install(groups):
    """Point cam_bo_lotion's set logic at an explicit grouping (lists of cap ids)."""
    def sets_of(x):
        out = []
        for g in groups:
            m = sorted((BYID[i] for i in g), key=lambda c: c["R"])
            out.append(((m[0]["R"] - 0.25, m[-1]["R"] + 0.25), m))
        return out
    bl.sets_of = sets_of
    bl._GEO.clear()


def plate_pitch(ro, ns):
    """Smallest centre distance between pivot holes when one plate carries every set's pivot pattern."""
    angs = sorted({round((360.0 * i / n) % 360, 6) for n in set(ns) for i in range(n)})
    gaps = [(angs[(i + 1) % len(angs)] - angs[i]) % 360 or 360 for i in range(len(angs))]
    return 2 * ro * math.sin(math.radians(min(gaps)) / 2)


def best_combo(x, ns_allowed, f):
    """Best score over lobe-count combinations that one plate pair can carry."""
    best = None
    for combo in itertools.product(*ns_allowed):
        if plate_pitch(x["ro"], combo) < MIN_HOLE_PITCH:
            continue
        r = bl.score(x, [[n] for n in combo], f)
        if best is None or r[0] > best[0]:
            best = r
    return best


def structures():
    """Up to 3 disjoint contiguous runs of caps (radius order), none containing C04/C05."""
    ids = [c["id"] for c in CAPS]
    segs = [(i, j) for i in range(len(ids)) for j in range(i, len(ids)) if not NEVER & set(ids[i:j + 1])]
    out = []
    for k in (2, 3):
        for combo in itertools.combinations(segs, k):
            if all(combo[q][1] < combo[q + 1][0] for q in range(k - 1)):
                out.append([ids[i:j + 1] for i, j in combo])
    return out


_GEO_BAND = {}


def band_geometry(ro, band):
    """(lobe counts allowed, swing, envelope) for one set; cached per (ro, band)."""
    key = (ro, band)
    if key not in _GEO_BAND:
        x = dict(FIXED, ro=ro, d1=0, d2=0)
        m = [c for c in CAPS if band[0] < c["R"] < band[1]]
        install([[c["id"] for c in m]])
        g = bl.geometry_check(x)
        _GEO_BAND[key] = (g["ns"][0] if g["ok"] else [], g["swing"][0] if g["swing"] else 999, g["envelope"])
    return _GEO_BAND[key]


def all_rows():
    rows = [r for r in bl.load()] + [r for r in ll.load() if r["source"] == "LLM"]
    if os.path.exists(EVALS):
        rows += load()
    return rows


def cmd_screen():
    import time
    t0 = time.time()
    gp = bl.surrogate(all_rows())
    print(f"GP on {len(gp.y)} points in {time.time() - t0:.0f} s; length scales "
          f"{dict(zip(bl.FEAT, np.round(gp.ls, 2)))}", flush=True)
    out = []
    S = structures()
    print(f"{len(S)} set structures x {len(RO_GRID)} pivot circles", flush=True)
    for ro in RO_GRID:
        ro = float(ro)
        for groups in S:
            bands = [(BYID[g[0]]["R"] - 0.25, BYID[g[-1]]["R"] + 0.25) for g in groups]
            geo = [band_geometry(ro, b) for b in bands]
            if any(not ns for ns, _, _ in geo) or any(sw > bl.MAX_SWING for _, sw, _ in geo) \
                    or max(e for _, _, e in geo) > bl.MAX_ENVELOPE:
                continue
            install(groups)
            x = dict(FIXED, ro=ro, d1=0, d2=0)
            ns = [n for n, _, _ in geo]
            rm, rl = best_combo(x, ns, bl.gp_f(gp, x, 0.0)), best_combo(x, ns, bl.gp_f(gp, x, -1.0))
            if rm is None:
                continue
            (sm, served_m, _), (sl, served_l, ch) = rm, rl
            out.append(dict(ro=ro, groups=groups_str(groups), ns=json.dumps([c["n"] for c in ch]),
                            score_mean=round(sm, 3), served_mean=len(served_m), score_lo=round(sl, 3),
                            served_lo=len(served_l), served=" ".join(served_l),
                            sets=json.dumps([(c["n"], c["h"]) for c in ch])))
    out.sort(key=lambda r: (-r["score_lo"], -r["score_mean"]))
    with open(SCREEN, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(f"{len(out)} feasible; top 15 by score at GP mean - 1 sigma:")
    for r in out[:15]:
        print(f"  ro {r['ro']:5.2f}  {r['groups']:<45} lobes {r['ns']:<10} lo {r['score_lo']:.2f} ({r['served_lo']})"
              f"  mean {r['score_mean']:.2f} ({r['served_mean']})  {r['served']}")


COLS = ["design", "groups"] + bl.KEYS + ["R", "R_lo", "R_hi", "f", "outcome", "ratio", "runtime_s"]


def load():
    rows = list(csv.DictReader(open(EVALS)))
    for r in rows:
        for k in bl.KEYS + ["R", "R_lo", "R_hi"]:
            r[k] = float(r[k])
        r["f"] = float(r["f"]) if r["f"] not in ("", "None") else None
        r["round"], r["source"] = 0, "sets"
    return rows


def pick(n):
    """Top n distinct structures from the screen (best pivot circle for each)."""
    rows, seen, out = list(csv.DictReader(open(SCREEN))), set(), []
    for r in rows:
        if r["groups"] in seen:
            continue
        seen.add(r["groups"])
        out.append((float(r["ro"]), r["groups"]))
        if len(out) == n:
            break
    return out


def cmd_run(n, picks=None):
    old = load() if os.path.exists(EVALS) else []
    start = 1 + max([int(r["design"]) for r in old] or [0])
    jobs = []
    for i, (ro, gs) in enumerate(picks or pick(n)):
        install(parse(gs))
        x = dict(FIXED, ro=ro, d1=0, d2=0)
        jobs += [dict(j, design=start + i, groups=gs) for j in bl.jobs_for(x)]
    print(f"{len(jobs)} FEA runs", flush=True)
    new = bl.run_jobs(jobs)
    with open(EVALS, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS, extrasaction="ignore")
        w.writeheader()
        w.writerows(old + new)
    cmd_status()


def plate_score(rs):
    """FEA score of one evaluated design under the shared-plate rule (rows of one design, sets installed)."""
    x = {k: rs[0][k] for k in bl.KEYS}
    g = bl.geometry_check(x)
    if not g["ok"]:
        return None
    by = {}
    for r in rs:
        by.setdefault((r["R_lo"], r["R_hi"]), []).append((r["R"], r["f"]))
    f = lambda R, b: float(np.interp(R, *zip(*sorted(by[tuple(b)]))))
    return best_combo(x, g["ns"], f), f


def cmd_status():
    by = {}
    for r in load():
        by.setdefault(int(r["design"]), []).append(r)
    for d, rs in sorted(by.items()):
        install(parse(rs[0]["groups"]))
        print(f"design S{d}: ro {rs[0]['ro']:.2f}, sets {rs[0]['groups']}")
        if any(not r["f"] for r in rs):
            print("  FEA failed")
            continue
        (s, served, ch), f = plate_score(rs)
        print(f"  SERVES {len(served)} of 11 (score {s:.2f}), one plate pair: {' '.join(served)}")
        ta = math.tan(math.radians(rs[0]["alpha"]))
        spare = []
        for (band, members), c in zip(bl.sets_of(rs[0]), ch):
            need = {m["id"]: m["T"] * 1000 / (c["n"] * m["R"] * ta) / (f(m["R"], band) / bl.CONTACT_SF) for m in members}
            use = {m["id"]: min(bl.H_STD, m["h"] - 1) - bl.LEAD_IN for m in members}
            spare += [use[i] - c["h"] for i in c["served"]]
            info = ", ".join(f"{i} {need[i]:.2f}/{use[i]:.1f}" for i in need)
            print(f"  {','.join(m['id'] for m in members)}: n {c['n']}, load-bearing h {c['h']:.2f} mm "
                  f"(body {c['h'] + bl.LEAD_IN:.2f}); need / usable mm: {info}")
        print(f"  spare height on the tightest served cap: {min(spare):.2f} mm (lead-in {bl.LEAD_IN} mm counted)")


def cmd_rescore():
    """Earlier BO and LLM designs under the shared-plate rule (their own cut-based sets)."""
    bl.sets_of = ORIG_SETS
    for name, rows in (("BO", bl.load()), ("LLM", ll.load())):
        by = {}
        for r in rows:
            by.setdefault(int(r["design"]), []).append(r)
        res = []
        for d, rs in by.items():
            if any(not r["f"] for r in rs):
                continue
            free = bl.fea_score(rs)
            ps = plate_score(rs)
            n_plate = len(ps[0][1]) if ps and ps[0] else 0
            res.append((n_plate, free["n_served"], d, [c["n"] for c in free["sets"]]))
        res.sort(reverse=True)
        print(name, "best under the plate rule:", res[0][:3], "| best ignoring it:",
              max(res, key=lambda t: t[1])[1:])


ORIG_SETS = bl.sets_of


if __name__ == "__main__":
    {"screen": lambda: cmd_screen(), "run": lambda: cmd_run(int(sys.argv[2])),
     "status": lambda: cmd_status(),
     "one": lambda: cmd_run(1, [(float(sys.argv[2]), sys.argv[3])]), "rescore": lambda: cmd_rescore()}[sys.argv[1]]()
