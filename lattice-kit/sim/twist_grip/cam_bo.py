"""Bayesian optimization of the cam geometry over a GP surrogate of the contact FEA.

    ../../../fenicsx-sim/env/bin/python cam_bo.py run        # ~1 h on 12 cores; resumes from cam_bo_evals.csv
    ../../../fenicsx-sim/env/bin/python cam_bo.py report     # tables + ../../figures/cam_bo.png

Why a search. The designer (design_tool/opener_designer.py) sizes the ring with closed-form rules: tan alpha =
mu / 1.2, then the lobe height from a contact limit f_y(alpha, R) calibrated by FEA at two angles. That limit
knows the angle and the cap radius, but nothing else about the lobe: the pivot circle, the band of material
behind the spiral and the web width are fixed constants in cam_geom.py. They set how the contact load spreads
and how the lobe bends, so they move the force the lobe can carry before PLA yields. A search over them, with
the FEA in the loop, can find a lobe that needs less height (a thinner, lighter ring that also fits shorter
caps) than the rules give.

Design parameters x (continuous; bounds in BOUNDS):
  alpha    log-spiral camming angle, deg       12 - 22.62   (upper end = lock with margin: tan alpha <= 0.5 / 1.2)
  ro       pivot circle radius, mm             27 - 38      (sets ring size; 32 in the current design)
  t_band   PLA band behind the spiral, mm      4 - 9        (6)
  w_web    flank web / spoke width, mm         3 - 6        (4)
  n        lobe count, 3 / 4 / 5               chosen inside the objective (cheap)
The band is fixed to one ring for all 11 caps (14.5 - 35.5 mm), dry design friction mu 0.5, as the current design.

Objective (minimize): lobe height the ring needs, h_req(x) = max over the 11 caps of N(cap) / f(x, R_cap),
  N = 1.5 tau_open / (n R tan alpha)  per-lobe normal force at the design torque, and
  f(x, R) = per-lobe normal force at first PLA yield (40 MPa) per mm of lobe height, from the contact FEA
            (cam_fea.run_case; plane stress, so f scales exactly with height), divided by 1.1 for the contact
            penalty sensitivity as in opener_designer.contact_limit.
Constraints (cheap, checked before any FEA): lobe swing <= 130 deg across the band; the lobe builds (windows
fit); n lobes don't overlap and keep > 1 mm apart on every cap; lobe envelope radius <= 48 mm (ring OD about 100 mm).
Lock is guaranteed by alpha's upper bound (the FEA confirmed the rule to the boundary).

Surrogate: a Gaussian process on log f over (alpha, ro, t_band, w_web, R) with an ARD squared-exponential
kernel; hyperparameters by maximizing the marginal likelihood (random restarts + coordinate search, numpy only).
Each FEA design point gives three samples (caps of 15, 25, 35 mm), run in parallel.
Acquisition: lower confidence bound on h_req (f taken at mean + 2 sigma in log space), minimized over 3000
feasible random candidates; a batch of Q designs per round, spread apart by a distance penalty.
Start: the current design (the sizing-rule baseline) + N_INIT Latin-hypercube designs, then ROUNDS rounds.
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
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
EVALS = os.path.join(HERE, "cam_bo_evals.csv")
PY = sys.executable

BOUNDS = dict(alpha=(12.0, 22.62), ro=(27.0, 38.0), t_band=(4.0, 9.0), w_web=(3.0, 6.0))
KEYS = list(BOUNDS)
BASELINE = dict(alpha=22.62, ro=32.0, t_band=6.0, w_web=4.0)
BAND = (14.5 / 2, 35.5 / 2)
FEA_R = (7.5, 12.5, 17.5)
MU = 0.5
CONTACT_SF = 1.1
MAX_SWING = 130.0
MAX_ENVELOPE = 48.0               # mm, lobe envelope radius (ring OD ~100 mm); the current ring reaches 43
N_INIT, ROUNDS, Q = 8, 6, 4
SEED = 1


# ---------------------------------------------------------------------------- geometry (cheap)

def set_geometry(x):
    """cam_geom reads T_BAND / W_WEB as module globals; RO is a default argument, so patch the defaults too."""
    import cam_geom as cg
    cg.T_BAND, cg.W_WEB, cg.RO = x["t_band"], x["w_web"], x["ro"]
    cg.D_contact.__defaults__ = (x["ro"],)
    cg.Lobe.__init__.__defaults__ = (7.5, 17.5, x["ro"])
    return cg


def geometry_check(x):
    """Feasible lobe counts and the reasons a design is out; no FEA."""
    cg = set_geometry(x)
    a = math.radians(x["alpha"])
    try:
        L = cg.Lobe(a, *BAND)
    except Exception as e:                       # windows don't fit, etc.
        return dict(ok=False, why=f"lobe does not build: {e}", ns=[])
    swing = math.degrees(math.log(cg.D_contact(BAND[0], a) / cg.D_contact(BAND[1], a)) / math.tan(a))
    if swing > MAX_SWING:
        return dict(ok=False, why=f"swing {swing:.0f} deg", ns=[], swing=swing)
    ns, env = [], 0.0
    for n in (3, 4, 5):
        g = [cg.check_pose(L, R, n=n) for R in np.linspace(*BAND, 7)]
        env = max(env, max(q["max_radius"] for q in g))
        if all(not q["lobes_overlap"] and q["lobe_lobe_gap"] > 1.0 for q in g):
            ns.append(n)
    if env > MAX_ENVELOPE:
        return dict(ok=False, why=f"envelope {env:.1f} mm", ns=[], swing=swing)
    if not ns:
        return dict(ok=False, why="lobes overlap for n = 3-5", ns=[], swing=swing)
    return dict(ok=True, why="", ns=ns, swing=swing, envelope=env)


# ---------------------------------------------------------------------------- FEA (one subprocess per case)

def fea_worker(xjson, R):
    x = json.loads(xjson)
    set_geometry(x)
    import cam_fea as cf
    cf.W = 8.0                                   # current lobe height; f is reported per mm (plane stress)
    r = cf.run_case(x["alpha"], MU, float(R), label="bo", lobe_range=BAND, verbose=False)
    T = r["torque_at_first_yield_Nm"]
    f = None if not T else T * 1000 / (cf.N_LOBES * float(R) * math.tan(math.radians(x["alpha"]))) / cf.W
    print("RESULT " + json.dumps(dict(R=float(R), f=f, outcome=r["outcome"], ratio=r["final_ratio"],
                                      runtime_s=r["runtime_s"])), flush=True)


def run_fea_batch(xs, workers=12):
    """All (design, R) cases of a batch, `workers` single-threaded processes at a time."""
    jobs = [(i, R) for i in range(len(xs)) for R in FEA_R]
    env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    running, out = [], []
    while jobs or running:
        while jobs and len(running) < workers:
            i, R = jobs.pop(0)
            p = subprocess.Popen([PY, os.path.abspath(__file__), "worker", json.dumps(xs[i]), str(R)], cwd=HERE,
                                 stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, env=env)
            running.append((i, R, p))
        time.sleep(2)
        for item in [r for r in running if r[2].poll() is not None]:
            i, R, p = item
            running.remove(item)
            line = [l for l in p.stdout.read().splitlines() if l.startswith("RESULT ")]
            res = json.loads(line[-1][7:]) if line else dict(R=R, f=None, outcome="failed", ratio=None, runtime_s=None)
            out.append(dict(xs[i], **res))
    return out


# ---------------------------------------------------------------------------- objective

def caps():
    rows = list(csv.DictReader(open(os.path.join(ROOT, "data", "containers.csv"))))
    return [dict(id=r["id"], R=float(r["cap_d_mm"]) / 2, h=float(r["cap_h_mm"]), T=1.5 * float(r["torque_est_nm"]))
            for r in rows if r["torque_est_nm"]]


def h_req(x, n, f_of_R):
    ta = math.tan(math.radians(x["alpha"]))
    return max(c["T"] * 1000 / (n * c["R"] * ta) / (f_of_R(c["R"]) / CONTACT_SF) for c in caps())


def best_n(x, ns, f_of_R):
    return min((h_req(x, n, f_of_R), n) for n in ns)


# ---------------------------------------------------------------------------- GP (numpy only)

def _norm(X):
    lo = np.array([BOUNDS[k][0] for k in KEYS] + [BAND[0]])
    hi = np.array([BOUNDS[k][1] for k in KEYS] + [BAND[1]])
    return (X - lo) / (hi - lo)


GP_RESTARTS = 60   # random starts of the hyperparameter search


class GP:
    def __init__(self, X, y):
        self.X, self.mu_y, self.sd_y = _norm(np.asarray(X)), float(np.mean(y)), float(np.std(y) or 1.0)
        self.y = (np.asarray(y) - self.mu_y) / self.sd_y
        self.fit()

    def _k(self, A, B, ls, sf):
        d = (A[:, None, :] - B[None, :, :]) / ls
        return sf ** 2 * np.exp(-0.5 * (d ** 2).sum(-1))

    def _nll(self, th):
        ls, sf, sn = np.exp(th[:-2]), np.exp(th[-2]), np.exp(th[-1])
        K = self._k(self.X, self.X, ls, sf) + (sn ** 2 + 1e-8) * np.eye(len(self.X))
        try:
            Lc = np.linalg.cholesky(K)
        except np.linalg.LinAlgError:
            return 1e9
        a = np.linalg.solve(Lc.T, np.linalg.solve(Lc, self.y))
        return 0.5 * self.y @ a + np.log(np.diag(Lc)).sum()

    def fit(self):
        rng = np.random.default_rng(0)
        d = self.X.shape[1]
        best = None
        for _ in range(GP_RESTARTS):
            th = np.concatenate([rng.uniform(np.log(0.1), np.log(3.0), d), [0.0], [rng.uniform(np.log(1e-3), np.log(0.3))]])
            v = self._nll(th)
            step = 0.5
            while step > 0.02:                     # coordinate search
                moved = False
                for j in range(len(th)):
                    for s in (step, -step):
                        t2 = th.copy()
                        t2[j] += s
                        v2 = self._nll(t2)
                        if v2 < v:
                            th, v, moved = t2, v2, True
                if not moved:
                    step /= 2
            if best is None or v < best[0]:
                best = (v, th)
        th = best[1]
        self.ls, self.sf, self.sn = np.exp(th[:-2]), np.exp(th[-2]), np.exp(th[-1])
        K = self._k(self.X, self.X, self.ls, self.sf) + (self.sn ** 2 + 1e-8) * np.eye(len(self.X))
        self.Lc = np.linalg.cholesky(K)
        self.alpha_ = np.linalg.solve(self.Lc.T, np.linalg.solve(self.Lc, self.y))

    def predict(self, X):
        Xs = _norm(np.atleast_2d(X))
        Ks = self._k(Xs, self.X, self.ls, self.sf)
        m = Ks @ self.alpha_
        v = np.linalg.solve(self.Lc, Ks.T)
        var = np.maximum(self.sf ** 2 - (v ** 2).sum(0), 1e-12)
        return m * self.sd_y + self.mu_y, np.sqrt(var) * self.sd_y

    def loo_rmse(self):
        """Leave-one-out error of log f (closed form)."""
        K = self._k(self.X, self.X, self.ls, self.sf) + (self.sn ** 2 + 1e-8) * np.eye(len(self.X))
        Ki = np.linalg.inv(K)
        r = (Ki @ self.y) / np.diag(Ki)
        return float(np.sqrt(np.mean(r ** 2)) * self.sd_y)


# ---------------------------------------------------------------------------- loop

def load():
    if not os.path.exists(EVALS):
        return []
    rows = list(csv.DictReader(open(EVALS)))
    for r in rows:
        for k in KEYS + ["R"]:
            r[k] = float(r[k])
        r["f"] = float(r["f"]) if r["f"] not in ("", "None") else None
    return rows


def save(rows):
    keys = ["round", "design", "source"] + KEYS + ["R", "f", "outcome", "ratio", "runtime_s"]
    with open(EVALS, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def lhs(n, rng):
    u = (rng.permuted(np.tile(np.arange(n), (len(KEYS), 1)), axis=1).T + rng.uniform(size=(n, len(KEYS)))) / n
    return [{k: BOUNDS[k][0] + u[i, j] * (BOUNDS[k][1] - BOUNDS[k][0]) for j, k in enumerate(KEYS)} for i in range(n)]


def feasible_sample(n, rng, tries=40):
    out = []
    while len(out) < n:
        for x in lhs(tries, rng):
            if geometry_check(x)["ok"]:
                out.append(x)
                if len(out) == n:
                    break
    return out


def surrogate(rows):
    ok = [r for r in rows if r["f"]]
    X = np.array([[r[k] for k in KEYS] + [r["R"]] for r in ok])
    return GP(X, np.log([r["f"] for r in ok]))


def f_fn(gp, x, z=0.0):
    def f(R):
        m, s = gp.predict(np.array([[x[k] for k in KEYS] + [R]]))
        return float(np.exp(m[0] + z * s[0]))
    return f


def propose(rows, q, rng):
    gp = surrogate(rows)
    cands, scores = [], []
    for x in lhs(3000, rng):
        g = geometry_check(x)
        if not g["ok"]:
            continue
        Rs = np.array(sorted({c["R"] for c in caps()}))
        X = np.array([[x[k] for k in KEYS] + [R] for R in Rs])
        m, s = gp.predict(X)
        fl = dict(zip(Rs, np.exp(m + 2.0 * s)))     # optimistic f -> lower confidence bound on h
        h, n = best_n(x, g["ns"], lambda R: fl[R])
        cands.append(x)
        scores.append(h)
        if len(cands) >= 600:
            break
    scores = np.array(scores)
    chosen = []
    U = _norm(np.array([[x[k] for k in KEYS] + [BAND[0]] for x in cands]))[:, :len(KEYS)]
    pen = np.zeros(len(cands))
    for _ in range(q):
        i = int(np.argmin(scores + pen))
        chosen.append(cands[i])
        d = np.linalg.norm(U - U[i], axis=1)
        pen += 3.0 * np.exp(-(d / 0.15) ** 2) * (scores.std() + 1e-9)
    return chosen, gp


def evaluate_designs(rows, xs, rnd, source):
    start = 1 + max([int(r["design"]) for r in rows] or [0])
    t0 = time.time()
    res = run_fea_batch(xs)
    for r in res:
        i = next(j for j, x in enumerate(xs) if all(abs(x[k] - r[k]) < 1e-12 for k in KEYS))
        r.update(round=rnd, design=start + i, source=source)
    rows += res
    save(rows)
    print(f"round {rnd}: {len(xs)} designs, {len(res)} FEA cases, {time.time() - t0:.0f} s", flush=True)


def designs_from(rows):
    by = {}
    for r in rows:
        by.setdefault(int(r["design"]), []).append(r)
    return by


def score_design(rs):
    """FEA-only h_req for a fully evaluated design (f at the 3 FEA radii, interpolated in R)."""
    if any(not r["f"] for r in rs) or len(rs) < 3:
        return None
    x = {k: rs[0][k] for k in KEYS}
    g = geometry_check(x)
    pts = sorted((r["R"], r["f"]) for r in rs)
    f = lambda R: float(np.interp(R, [p[0] for p in pts], [p[1] for p in pts]))
    h, n = best_n(x, g["ns"], f)
    return dict(x, h_req=h, n=n, design=int(rs[0]["design"]), source=rs[0]["source"], round=int(rs[0]["round"]))


def cmd_run():
    rng = np.random.default_rng(SEED)
    rows = load()
    if not rows:
        evaluate_designs(rows, [dict(BASELINE)], 0, "baseline (sizing rules)")
        evaluate_designs(rows, feasible_sample(N_INIT, rng), 0, "Latin hypercube")
    done = max(int(r["round"]) for r in rows)
    for rnd in range(done + 1, ROUNDS + 1):
        xs, gp = propose(rows, Q, rng)
        print(f"  GP LOO rmse on log f: {gp.loo_rmse():.3f}; length scales {np.round(gp.ls, 2)}", flush=True)
        evaluate_designs(rows, xs, rnd, "BO")
        best = min((s for s in (score_design(v) for v in designs_from(rows).values()) if s), key=lambda s: s["h_req"])
        print(f"  best so far: design {best['design']} h_req {best['h_req']:.2f} mm, n {best['n']}, "
              + ", ".join(f"{k} {best[k]:.2f}" for k in KEYS), flush=True)


def cmd_report():
    rows = load()
    sc = [s for s in (score_design(v) for v in designs_from(rows).values()) if s]
    sc.sort(key=lambda s: s["design"])
    out = os.path.join(HERE, "cam_bo_designs.csv")
    with open(out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["design", "round", "source"] + KEYS + ["n", "h_req"])
        w.writeheader()
        for s in sc:
            w.writerow({k: (round(v, 3) if isinstance(v, float) else v) for k, v in s.items()})
    gp = surrogate(rows)
    base = next(s for s in sc if s["source"].startswith("baseline"))
    best = min(sc, key=lambda s: s["h_req"])
    caps_ = caps()
    fits = lambda h: [c["id"] for c in caps_ if h <= c["h"] - 1.0]
    summ = dict(n_designs=len(sc), n_fea_cases=len(rows), gp_loo_rmse_log_f=gp.loo_rmse(),
                gp_length_scales=dict(zip(KEYS + ["R"], gp.ls.tolist())),
                baseline=dict(base, caps_fit=fits(base["h_req"])), best=dict(best, caps_fit=fits(best["h_req"])))
    json.dump(summ, open(os.path.join(HERE, "cam_bo_summary.json"), "w"), indent=1, default=float)
    print(json.dumps(summ, indent=1, default=float))
    plot(sc, base, best)


def plot(sc, base, best):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(1, 2, figsize=(13, 4.6), dpi=150)
    ax = axs[0]
    hs = [s["h_req"] for s in sc]
    run_best = np.minimum.accumulate(hs)
    col = {"baseline (sizing rules)": "#6b7280", "Latin hypercube": "#2a78d6", "BO": "#eb6834"}
    for s in sc:
        ax.scatter(s["design"], s["h_req"], s=36, color=col[s["source"]], zorder=3,
                   label=s["source"] if s["source"] not in ax.get_legend_handles_labels()[1] else None)
    ax.step([s["design"] for s in sc], run_best, where="post", color="#1f2937", lw=1.5, label="best so far")
    ax.set_xlabel("FEA-evaluated design (3 contact FEA runs each)", color="#6b7280")
    ax.set_ylabel("Lobe height needed for all 11 caps (mm)", color="#6b7280")
    ax.legend(frameon=False, fontsize=9)
    ax.grid(color="#e5e7eb", lw=0.8)
    ax.set_axisbelow(True)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax = axs[1]
    labels = ["lobe angle alpha (deg)", "pivot circle ro (mm)", "band t (mm)", "web w (mm)"]
    y = np.arange(len(KEYS))
    for j, k in enumerate(KEYS):
        lo, hi = BOUNDS[k]
        ax.plot([0, 1], [j, j], color="#e5e7eb", lw=6, solid_capstyle="round")
        ax.scatter((base[k] - lo) / (hi - lo), j, s=70, color="#6b7280", zorder=3, label="sizing rules" if j == 0 else None)
        ax.scatter((best[k] - lo) / (hi - lo), j, s=70, color="#eb6834", zorder=4, label="BO best" if j == 0 else None)
        ax.text(-0.04, j, f"{lo:g}", ha="right", va="center", fontsize=8, color="#6b7280")
        ax.text(1.04, j, f"{hi:g}", ha="left", va="center", fontsize=8, color="#6b7280")
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=10)
    ax.set_xticks([])
    ax.set_xlim(-0.15, 1.15)
    ax.invert_yaxis()
    for sp in ("top", "right", "bottom", "left"):
        ax.spines[sp].set_visible(False)
    ax.set_title(f"h needed: {base['h_req']:.1f} mm (rules, n {base['n']}) -> {best['h_req']:.1f} mm (BO, n {best['n']})",
                 fontsize=11, loc="left")
    ax.text(1.04, KEYS.index("t_band") + 0.32, "no effect on h (GP length scale > 1e5)", ha="right", va="center",
            fontsize=8, color="#6b7280")
    ax.legend(frameon=False, fontsize=9, loc="upper center", bbox_to_anchor=(0.5, -0.02), ncol=2)
    fig.tight_layout()
    path = os.path.join(ROOT, "figures", "cam_bo.png")
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    print(path)


if __name__ == "__main__":
    if sys.argv[1] == "worker":
        fea_worker(sys.argv[2], sys.argv[3])
    else:
        {"run": cmd_run, "report": cmd_report}[sys.argv[1]]()
