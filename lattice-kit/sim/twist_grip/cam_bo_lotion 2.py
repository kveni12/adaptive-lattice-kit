"""Bayesian optimization of the cam ring for LOTION, over a GP surrogate of the contact FEA.

    ../../../../fenicsx-sim/env/bin/python cam_bo_lotion.py run       # ~1-1.5 h on 12 cores; resumes
    ../../../../fenicsx-sim/env/bin/python cam_bo_lotion.py report    # tables + ../../figures/cam_bo_lotion.png

Why. With lotion (PLA lobes on the cap, mu 0.15) the lock rule allows only alpha = 7.1 deg, so each lobe must push
about 3.4x harder on the cap than in the dry design. The designer then splits the caps into two lobe sets (the
lobe can't swing far enough to cover 15-35 mm at that angle) and serves 4 of 11 caps. Looking closer, the
small-cap set can only fit 3 lobes without them overlapping (pivot circle 32 mm), so those caps need about
20 mm of lobe on caps 10-22 mm tall. That is a geometry limit, which a search over the geometry can move:
a smaller pivot circle lets more lobes fit, but makes the lobe swing further, so the caps must be split into
narrower lobe sets (each set is its own layer of lobes on its own pins, as in the designer).

Design parameters x (bounds in BOUNDS):
  alpha    log-spiral camming angle, deg        6.0 - 7.125  (upper end = lock with margin: tan alpha <= 0.15/1.2)
  ro       pivot circle radius, mm              25 - 38      (32 now)
  t_band   PLA band behind the spiral, mm       4 - 8        (6)
  w_web    flank web / spoke width, mm          3 - 6        (4)
  d1, d2   cap diameters where the lobe sets divide, mm      d1 16 - 27, d2 22 - 36
           (now d1 26, d2 36: set A 15-24 mm, set B 28-35 mm; d2 < 35 adds a third set)
  n per set  lobe count of each set, 3-6        chosen inside the objective (cheap)
Each set's lobe is built for its own band (member cap diameters +-0.5 mm), as the designer does.

Objective (maximize): number of the 11 twist caps served with lotion. A cap is served when its set's lobe
  height h_set fits it: N/f(x,R) <= h_set <= min(cap height - 1, 15 mm), with N = 1.5 tau / (n R tan alpha)
  and f the per-mm force at first PLA yield from the contact FEA (/1.1, as in opener_designer). Each set picks
  its n and h_set to serve the most caps. Ties are broken by how close the next unserved cap is (a fraction < 1
  added to the count), so the search has a gradient between whole caps.
Constraints (cheap, before FEA): each set's lobe builds and swings <= 130 deg; its n lobes keep > 1 mm apart on
  every cap of the set; lobe envelope radius <= 50 mm.

Surrogate: GP on log f over (alpha, mu, ro, t_band, w_web, R, set band R_lo, R_hi), the same numpy GP as
cam_bo.py, trained on these lotion runs plus the 99 dry runs from cam_bo.py (mu 0.5, full band).
Acquisition: upper confidence bound on the score (f at mean + 2 sigma), Q designs per round, spread apart.
Each design gets FEA at the smallest and largest cap of each set (up to 4 runs).
"""
import csv
import json
import math
import os
import subprocess
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cam_bo as base  # noqa: E402

ROOT = base.ROOT
EVALS = os.path.join(HERE, "cam_bo_lotion_evals.csv")
PY = sys.executable

MU_L = 0.15
BOUNDS = dict(alpha=(6.0, 7.125), ro=(25.0, 38.0), t_band=(4.0, 8.0), w_web=(3.0, 6.0), d1=(16.0, 27.0), d2=(22.0, 36.0))
KEYS = list(BOUNDS)
BASELINE = dict(alpha=7.125, ro=32.0, t_band=6.0, w_web=4.0, d1=26.0, d2=36.0)
NS = (3, 4, 5, 6)
MAX_SWING, MAX_ENVELOPE, H_STD, CONTACT_SF = 130.0, 50.0, 15.0, 1.1
N_INIT, ROUNDS, Q = 8, 6, 3
SEED = 2

# GP feature space (shared with the dry runs)
FEAT = ["alpha", "mu", "ro", "t_band", "w_web", "R", "R_lo", "R_hi"]
F_LO = np.array([6.0, 0.15, 25.0, 4.0, 3.0, 7.25, 7.25, 7.25])
F_HI = np.array([22.62, 0.5, 38.0, 9.0, 6.0, 17.75, 17.75, 17.75])
base._norm = lambda X: (np.asarray(X) - F_LO) / (F_HI - F_LO)      # cam_bo.GP normalizes through this


def caps():
    return sorted(base.caps(), key=lambda c: c["R"])


def sets_of(x):
    """[(band (R_lo, R_hi), members)] for the 2 or 3 lobe sets (caps <= d1, d1 < caps <= d2, caps > d2)."""
    out = []
    d1, d2 = x["d1"], max(x["d1"], x["d2"])
    ds = [2 * c["R"] for c in caps()]
    for grp in ([c for c, d in zip(caps(), ds) if d <= d1], [c for c, d in zip(caps(), ds) if d1 < d <= d2],
                [c for c, d in zip(caps(), ds) if d > d2]):
        if grp:
            out.append(((grp[0]["R"] - 0.25, grp[-1]["R"] + 0.25), grp))
    return out


_GEO = {}


def geometry_check(x):
    """Per set: feasible lobe counts. ok if every set has at least one."""
    key = tuple(round(x[k], 6) for k in ("alpha", "ro", "t_band", "w_web")) + (tuple(b for b, _ in sets_of(x)),)
    if key in _GEO:
        return _GEO[key]
    cg = base.set_geometry(x)
    a = math.radians(x["alpha"])
    res = dict(ok=True, why="", ns=[], swing=[], envelope=0.0)
    for band, _ in sets_of(x):
        try:
            L = cg.Lobe(a, *band)
        except Exception as e:
            res.update(ok=False, why=f"lobe {band} does not build: {e}")
            break
        sw = math.degrees(math.log(cg.D_contact(band[0], a) / cg.D_contact(band[1], a)) / math.tan(a))
        res["swing"].append(sw)
        if sw > MAX_SWING:
            res.update(ok=False, why=f"swing {sw:.0f} deg")
            break
        Rs = np.linspace(*band, 5) if band[1] > band[0] + 0.6 else [np.mean(band)]
        ns, env = [], 0.0
        for n in NS:
            g = [cg.check_pose(L, R, n=n) for R in Rs]
            env = max(env, max(q["max_radius"] for q in g))
            if all(not q["lobes_overlap"] and q["lobe_lobe_gap"] > 1.0 for q in g):
                ns.append(n)
            else:
                break                                   # more lobes only get closer
        res["envelope"] = max(res["envelope"], env)
        res["ns"].append(ns)
        if not ns:
            res.update(ok=False, why=f"lobes overlap in set {band}")
            break
    if res["ok"] and res["envelope"] > MAX_ENVELOPE:
        res.update(ok=False, why=f"envelope {res['envelope']:.1f} mm")
    _GEO[key] = res
    return res


# ---------------------------------------------------------------------------- objective

LEAD_IN = 0.0   # lobe-edge chamfer that carries no load (mm); 0 in the BO and LLM runs, 1.0 from cam_lotion_sets


def score(x, ns_per_set, f):
    """f(R, band) -> per-mm yield force. Returns (score, served ids, per-set choices)."""
    ta = math.tan(math.radians(x["alpha"]))
    served, choice, ratios = [], [], []
    for (band, members), ns in zip(sets_of(x), ns_per_set):
        best = None
        for n in ns:
            need = {c["id"]: c["T"] * 1000 / (n * c["R"] * ta) / (f(c["R"], band) / CONTACT_SF) for c in members}
            lim = {c["id"]: min(H_STD, c["h"] - 1.0) - LEAD_IN for c in members}
            for h in sorted(need.values()):
                s = [k for k in need if need[k] <= h <= lim[k]]
                cand = (len(s), -h, n, h, s, {k: need[k] / lim[k] for k in need if k not in s})
                if best is None or cand[:2] > best[:2]:
                    best = cand
        served += best[4]
        choice.append(dict(band=band, n=best[2], h=round(best[3], 2), served=best[4]))
        ratios += list(best[5].values())
    nxt = min(ratios) if ratios else None
    bonus = 0.0 if nxt is None else 0.9 * max(0.0, min(1.0, 2.0 - nxt))
    return len(served) + bonus, served, choice


# ---------------------------------------------------------------------------- FEA

def fea_worker(xjson):
    x = json.loads(xjson)
    base.set_geometry(x)
    import cam_fea as cf
    cf.W = 8.0
    r = cf.run_case(x["alpha"], MU_L, x["R"], label="bo_lotion", lobe_range=tuple(x["band"]), verbose=False)
    T = r["torque_at_first_yield_Nm"]
    f = None if not T else T * 1000 / (cf.N_LOBES * x["R"] * math.tan(math.radians(x["alpha"]))) / cf.W
    print("RESULT " + json.dumps(dict(f=f, outcome=r["outcome"], ratio=r["final_ratio"], runtime_s=r["runtime_s"])),
          flush=True)


def jobs_for(x):
    out = []
    for band, members in sets_of(x):
        for R in sorted({members[0]["R"], members[-1]["R"]}):
            out.append(dict(x, R=R, band=list(band), R_lo=band[0], R_hi=band[1]))
    return out


def run_jobs(jobs, workers=12):
    env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    jobs, running, out = list(jobs), [], []
    while jobs or running:
        while jobs and len(running) < workers:
            j = jobs.pop(0)
            p = subprocess.Popen([PY, os.path.abspath(__file__), "worker", json.dumps(j)], cwd=HERE,
                                 stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, env=env)
            running.append((j, p))
        time.sleep(2)
        for item in [r for r in running if r[1].poll() is not None]:
            j, p = item
            running.remove(item)
            line = [l for l in p.stdout.read().splitlines() if l.startswith("RESULT ")]
            res = json.loads(line[-1][7:]) if line else dict(f=None, outcome="failed", ratio=None, runtime_s=None)
            out.append(dict(j, **res))
    return out


# ---------------------------------------------------------------------------- data

COLS = ["round", "design", "source"] + KEYS + ["R", "R_lo", "R_hi", "f", "outcome", "ratio", "runtime_s"]


def load():
    if not os.path.exists(EVALS):
        return []
    rows = list(csv.DictReader(open(EVALS)))
    for r in rows:
        for k in KEYS + ["R", "R_lo", "R_hi"]:
            r[k] = float(r[k])
        r["f"] = float(r["f"]) if r["f"] not in ("", "None") else None
    return rows


def save(rows):
    with open(EVALS, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def dry_rows():
    return [dict(r, mu=0.5, R_lo=7.25, R_hi=17.75) for r in base.load() if r["f"]]


def surrogate(rows):
    pts = [dict(r, mu=MU_L) for r in rows if r["f"]] + dry_rows()
    X = np.array([[p[k] for k in FEAT] for p in pts])
    return base.GP(X, np.log([p["f"] for p in pts]))


def gp_f(gp, x, z):
    cache = {}

    def f(R, band):
        if (R, band) not in cache:
            m, s = gp.predict(np.array([[x["alpha"], MU_L, x["ro"], x["t_band"], x["w_web"], R, band[0], band[1]]]))
            cache[(R, band)] = float(np.exp(m[0] + z * s[0]))
        return cache[(R, band)]
    return f


def lhs(n, rng):
    u = (rng.permuted(np.tile(np.arange(n), (len(KEYS), 1)), axis=1).T + rng.uniform(size=(n, len(KEYS)))) / n
    return [{k: BOUNDS[k][0] + u[i, j] * (BOUNDS[k][1] - BOUNDS[k][0]) for j, k in enumerate(KEYS)} for i in range(n)]


def feasible_sample(n, rng):
    out = []
    while len(out) < n:
        for x in lhs(40, rng):
            if geometry_check(x)["ok"]:
                out.append(x)
                if len(out) == n:
                    break
    return out


def propose(rows, q, rng):
    gp = surrogate(rows)
    cands, scores = [], []
    for x in lhs(2000, rng):
        g = geometry_check(x)
        if not g["ok"]:
            continue
        cands.append(x)
        scores.append(score(x, g["ns"], gp_f(gp, x, 2.0))[0])
        if len(cands) >= 500:
            break
    scores = np.array(scores)
    U = np.array([[(x[k] - BOUNDS[k][0]) / (BOUNDS[k][1] - BOUNDS[k][0]) for k in KEYS] for x in cands])
    pen, chosen = np.zeros(len(cands)), []
    for _ in range(q):
        i = int(np.argmax(scores - pen))
        chosen.append(cands[i])
        d = np.linalg.norm(U - U[i], axis=1)
        pen += 3.0 * np.exp(-(d / 0.15) ** 2) * (scores.std() + 1e-9)
    print(f"  {len(cands)} feasible candidates; best optimistic score {scores.max():.2f}", flush=True)
    return chosen, gp


def evaluate(rows, xs, rnd, source):
    start = 1 + max([int(r["design"]) for r in rows] or [0])
    jobs = []
    for i, x in enumerate(xs):
        jobs += [dict(j, design=start + i, round=rnd, source=source) for j in jobs_for(x)]
    t0 = time.time()
    rows += run_jobs(jobs)
    save(rows)
    print(f"round {rnd}: {len(xs)} designs, {len(jobs)} FEA cases, {time.time() - t0:.0f} s", flush=True)


def fea_score(rs):
    """FEA-only score of an evaluated design (f interpolated linearly in R inside each set)."""
    if any(not r["f"] for r in rs):
        return None
    x = {k: rs[0][k] for k in KEYS}
    g = geometry_check(x)
    by = {}
    for r in rs:
        by.setdefault((r["R_lo"], r["R_hi"]), []).append((r["R"], r["f"]))

    def f(R, band):
        p = sorted(by[tuple(band)])
        return float(np.interp(R, [a for a, _ in p], [b for _, b in p]))
    s, served, choice = score(x, g["ns"], f)
    return dict(x, score=s, served=served, n_served=len(served), sets=choice, design=int(rs[0]["design"]),
                source=rs[0]["source"], round=int(rs[0]["round"]))


def all_scores(rows):
    by = {}
    for r in rows:
        by.setdefault(int(r["design"]), []).append(r)
    return sorted((s for s in (fea_score(v) for v in by.values()) if s), key=lambda s: s["design"])


def cmd_run():
    rng = np.random.default_rng(SEED)
    rows = load()
    srcs = {r["source"] for r in rows}
    if "baseline (sizing rules)" not in srcs:
        evaluate(rows, [dict(BASELINE)], 0, "baseline (sizing rules)")
    if "Latin hypercube" not in srcs:
        evaluate(rows, feasible_sample(N_INIT, rng), 0, "Latin hypercube")
    done = max(int(r["round"]) for r in rows)
    for rnd in range(done + 1, ROUNDS + 1):
        xs, gp = propose(rows, Q, rng)
        print(f"  GP LOO rmse on log f: {gp.loo_rmse():.3f}; length scales {dict(zip(FEAT, np.round(gp.ls, 2)))}",
              flush=True)
        evaluate(rows, xs, rnd, "BO")
        b = max(all_scores(rows), key=lambda s: s["score"])
        print(f"  best so far: design {b['design']} serves {b['n_served']} ({' '.join(b['served'])}), "
              + ", ".join(f"{k} {b[k]:.2f}" for k in KEYS) + f", sets {b['sets']}", flush=True)


def cmd_report():
    rows = load()
    sc = all_scores(rows)
    with open(os.path.join(HERE, "cam_bo_lotion_designs.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["design", "round", "source"] + KEYS + ["n_served", "score", "served", "sets"])
        w.writeheader()
        for s in sc:
            w.writerow({k: (round(v, 3) if isinstance(v, float) else (" ".join(v) if k == "served" else v))
                        for k, v in s.items()})
    gp = surrogate(rows)
    basel = next(s for s in sc if s["source"].startswith("baseline"))
    best = max(sc, key=lambda s: s["score"])
    summ = dict(n_designs=len(sc), n_fea_cases=len(rows), outcomes={o: sum(r["outcome"] == o for r in rows)
                                                                   for o in {r["outcome"] for r in rows}},
                gp_loo_rmse_log_f=gp.loo_rmse(), gp_length_scales=dict(zip(FEAT, gp.ls.tolist())),
                baseline=basel, best=best)
    json.dump(summ, open(os.path.join(HERE, "cam_bo_lotion_summary.json"), "w"), indent=1, default=float)
    print(json.dumps(summ, indent=1, default=float))
    plot(sc, basel, best)


def plot(sc, basel, best):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    col = {"baseline (sizing rules)": "#6b7280", "Latin hypercube": "#2a78d6", "BO": "#eb6834"}
    fig, axs = plt.subplots(1, 2, figsize=(13, 4.6), dpi=150)
    ax = axs[0]
    for s in sc:
        ax.scatter(s["design"], s["n_served"], s=36, color=col[s["source"]], zorder=3,
                   label=s["source"] if s["source"] not in ax.get_legend_handles_labels()[1] else None)
    ax.step([s["design"] for s in sc], np.maximum.accumulate([s["n_served"] for s in sc]), where="post",
            color="#1f2937", lw=1.5, label="best so far")
    ax.set_ylim(-0.3, 11.5)
    ax.set_yticks(range(0, 12))
    ax.set_xlabel("FEA-evaluated design (2-4 contact FEA runs each)", color="#6b7280")
    ax.set_ylabel("Caps served with lotion, of 11", color="#6b7280")
    ax.legend(frameon=False, fontsize=9, loc="upper left")
    ax.grid(color="#e5e7eb", lw=0.8)
    ax.set_axisbelow(True)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax = axs[1]
    labels = ["lobe angle alpha (deg)", "pivot circle ro (mm)", "band t (mm)", "web w (mm)", "split 1 (cap mm)", "split 2 (cap mm)"]
    for j, k in enumerate(KEYS):
        lo, hi = BOUNDS[k]
        ax.plot([0, 1], [j, j], color="#e5e7eb", lw=6, solid_capstyle="round")
        ax.scatter((basel[k] - lo) / (hi - lo), j, s=70, color="#6b7280", zorder=3, label="sizing rules" if j == 0 else None)
        ax.scatter((best[k] - lo) / (hi - lo), j, s=70, color="#eb6834", zorder=4, label="BO best" if j == 0 else None)
        ax.text(-0.04, j, f"{lo:g}", ha="right", va="center", fontsize=8, color="#6b7280")
        ax.text(1.04, j, f"{hi:g}", ha="left", va="center", fontsize=8, color="#6b7280")
    ax.set_yticks(range(len(KEYS)))
    ax.set_yticklabels(labels, fontsize=10)
    ax.set_xticks([])
    ax.set_xlim(-0.15, 1.15)
    ax.invert_yaxis()
    for sp in ("top", "right", "bottom", "left"):
        ax.spines[sp].set_visible(False)
    nb = "/".join(str(s["n"]) for s in basel["sets"])
    nB = "/".join(str(s["n"]) for s in best["sets"])
    ax.set_title(f"With lotion: {basel['n_served']} caps (rules, lobes {nb}) -> {best['n_served']} caps (BO, lobes {nB})",
                 fontsize=11, loc="left")
    ax.legend(frameon=False, fontsize=9, loc="upper center", bbox_to_anchor=(0.5, -0.02), ncol=2)
    fig.tight_layout()
    path = os.path.join(ROOT, "figures", "cam_bo_lotion.png")
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    print(path)


if __name__ == "__main__":
    if sys.argv[1] == "worker":
        fea_worker(sys.argv[2])
    elif sys.argv[1] == "check":                     # geometry + rule-based score of the baseline, no FEA
        g = geometry_check(BASELINE)
        print(g)
        import importlib.util
        sys.path.insert(0, os.path.join(ROOT, "design_tool"))
        import opener_designer as od
        f_y = od.contact_limit(BASELINE["alpha"])
        print(score(BASELINE, g["ns"], lambda R, band: f_y(R) * CONTACT_SF))
    else:
        {"run": cmd_run, "report": cmd_report}[sys.argv[1]]()
