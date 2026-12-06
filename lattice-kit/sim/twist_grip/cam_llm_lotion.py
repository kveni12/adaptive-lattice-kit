"""LLM propose-and-critique loop for the lotion cam ring, scored by the same contact FEA as cam_bo_lotion.py.

The second method the course feedback suggested. Same design parameters, bounds, constraints and objective as
cam_bo_lotion.py (caps served with lotion, PLA lobes, mu 0.15), and the same FEA cases per design, so the two
searches can be compared design for design. The difference is who proposes:
  cam_bo_lotion.py  a Gaussian-process surrogate + upper confidence bound
  this file         an LLM (Claude, run interactively in the coding session: no API key on this machine).
                    Each round it reads `status`, writes a critique of the last designs and a batch of new ones
                    with a reason for each into a JSON file, and `evaluate` runs the FEA.
The LLM may use `check` (geometry + a hand-rule estimate of caps served, no FEA) before proposing, much as BO uses
its surrogate. It does not see the BO results. Every proposal, reason and critique is kept in
cam_llm_lotion_log.md, so the run can be audited.

    PY=../../../../fenicsx-sim/env/bin/python
    $PY cam_llm_lotion.py status                     # what the LLM reads each round
    $PY cam_llm_lotion.py check '{"alpha":7.1,...}'  # cheap check of one idea
    $PY cam_llm_lotion.py evaluate round1.json       # {"round":1,"critique":"...","designs":[{"x":{...},"why":"..."}]}
"""
import csv
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cam_bo_lotion as bl  # noqa: E402

EVALS = os.path.join(HERE, "cam_llm_lotion_evals.csv")
LOG = os.path.join(HERE, "cam_llm_lotion_log.md")
COLS = bl.COLS + ["why"]


def load():
    if not os.path.exists(EVALS):                    # start from the same baseline FEA as the BO run
        rows = [r for r in bl.load() if r["source"].startswith("baseline")]
        for r in rows:
            r["why"] = "sizing-rule design (opener_designer.py, lotion)"
        save(rows)
    rows = list(csv.DictReader(open(EVALS)))
    for r in rows:
        for k in bl.KEYS + ["R", "R_lo", "R_hi"]:
            r[k] = float(r[k])
        r["f"] = float(r["f"]) if r["f"] not in ("", "None") else None
    return rows


def save(rows):
    with open(EVALS, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def describe(x, ns, f):
    """Per-set breakdown: lobe count, height, served caps, and need / limit for the caps left out."""
    import math
    ta = math.tan(math.radians(x["alpha"]))
    s, served, choice = bl.score(x, ns, f)
    lines = []
    for (band, members), c in zip(bl.sets_of(x), choice):
        miss = []
        for m in members:
            if m["id"] in c["served"]:
                continue
            need = m["T"] * 1000 / (c["n"] * m["R"] * ta) / (f(m["R"], band) / bl.CONTACT_SF)
            miss.append(f"{m['id']} needs {need:.1f} mm, limit {min(bl.H_STD, m['h'] - 1):.0f}")
        lines.append(f"  set caps {2 * band[0] + 0.5:.0f}-{2 * band[1] - 0.5:.0f} mm: n {c['n']} (allowed {ns[len(lines)]}), "
                     f"h {c['h']:.1f} mm, serves {' '.join(c['served']) or '-'}" + (f"; out: {', '.join(miss)}" if miss else ""))
    return s, served, lines


def cmd_status():
    rows = load()
    by = {}
    for r in rows:
        by.setdefault(int(r["design"]), []).append(r)
    for d, rs in sorted(by.items()):
        x = {k: rs[0][k] for k in bl.KEYS}
        g = bl.geometry_check(x)
        print(f"design {d} (round {rs[0]['round']}, {rs[0]['source']}): " + ", ".join(f"{k} {x[k]:.2f}" for k in bl.KEYS))
        print(f"  why: {rs[0].get('why', '')}")
        print("  FEA f (N/mm at first yield): " + ", ".join(f"R {r['R']:.2f} in set {r['R_lo']:.2f}-{r['R_hi']:.2f}: "
                                                         f"{r['f']:.2f}" if r["f"] else f"R {r['R']}: failed" for r in rs))
        sc = bl.fea_score(rs)
        if sc:
            by_set = {}
            for r in rs:
                by_set.setdefault((r["R_lo"], r["R_hi"]), []).append((r["R"], r["f"]))
            f = lambda R, b: float(np.interp(R, *zip(*sorted(by_set[tuple(b)]))))
            s, served, lines = describe(x, g["ns"], f)
            print(f"  SERVES {len(served)} of 11 (score {s:.2f}); swing {[round(v) for v in g['swing']]} deg, "
                  f"envelope {g['envelope']:.1f} mm")
            print("\n".join(lines))


def rule_f(x):
    sys.path.insert(0, os.path.join(bl.ROOT, "design_tool"))
    import opener_designer as od
    fy = od.contact_limit(x["alpha"])
    return lambda R, b: fy(R) * bl.CONTACT_SF


def cmd_check(xjson):
    x = json.loads(xjson)
    g = bl.geometry_check(x)
    print(f"geometry: {'ok' if g['ok'] else 'OUT: ' + g['why']}; sets {[ (round(2*b[0]+.5), round(2*b[1]-.5)) for b, _ in bl.sets_of(x)]}, "
          f"lobe counts allowed {g['ns']}, swing {[round(v) for v in g['swing']]}, envelope {g.get('envelope', 0):.1f} mm")
    if g["ok"]:
        s, served, lines = describe(x, g["ns"], rule_f(x))
        print(f"hand-rule estimate (FEA-calibrated at ro 32, so ro/web effects are NOT in it): serves {len(served)}")
        print("\n".join(lines))


def cmd_evaluate(path):
    prop = json.load(open(path))
    rows = load()
    rnd = int(prop["round"])
    start = 1 + max(int(r["design"]) for r in rows)
    jobs, kept = [], []
    for i, d in enumerate(prop["designs"]):
        x = {k: float(d["x"][k]) for k in bl.KEYS}
        for k, (lo, hi) in bl.BOUNDS.items():
            if not lo - 1e-9 <= x[k] <= hi + 1e-9:
                raise SystemExit(f"design {i}: {k} {x[k]} outside {lo}-{hi}")
        g = bl.geometry_check(x)
        if not g["ok"]:
            raise SystemExit(f"design {i} is infeasible: {g['why']}")
        kept.append((start + len(kept), x, d["why"]))
        jobs += [dict(j, design=kept[-1][0], round=rnd, source="LLM", why=d["why"]) for j in bl.jobs_for(x)]
    t0 = time.time()
    rows += bl.run_jobs(jobs)
    save(rows)
    with open(LOG, "a") as fh:
        if os.path.getsize(LOG) == 0 if os.path.exists(LOG) else True:
            fh.write("# LLM propose-and-critique log (lotion cam ring)\n\n")
        fh.write(f"## Round {rnd}\n\n**Critique of what came before.** {prop['critique']}\n\n")
        for d, x, why in kept:
            fh.write(f"- **Design {d}**: " + ", ".join(f"{k} {x[k]:g}" for k in bl.KEYS) + f". *Why:* {why}\n")
        fh.write(f"\n({len(jobs)} FEA runs, {time.time() - t0:.0f} s)\n\n")
    print(f"round {rnd}: {len(kept)} designs, {len(jobs)} FEA runs, {time.time() - t0:.0f} s")
    cmd_status()


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "status":
        cmd_status()
    elif cmd == "check":
        cmd_check(sys.argv[2])
    elif cmd == "evaluate":
        cmd_evaluate(sys.argv[2])
