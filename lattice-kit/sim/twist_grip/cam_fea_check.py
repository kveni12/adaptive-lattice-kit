"""Contact FEA check of any opener-designer ring: every served cap of every lobe set, on its own geometry.

Reads a design.json written by design_tool/opener_designer.py (search or rules) and runs cam_fea.run_case for
each served cap with that design's pivot circle (ro_mm), lobe count, band, angle and load-bearing height
(lobe body - lead-in), at the design friction mu, with the cap's own opening torque (cam_fea applies 1.5x).
Pass: lock, and first contact yield above the design torque. Cases run as single-threaded subprocesses.

    PY=../../../../fenicsx-sim/env/bin/python
    $PY cam_fea_check.py ../../design_tool/out/test12_lotion/design.json [workers] [--only C02,C07]

Writes <design dir>/fea_check.json and prints one line per cap.
"""
import json
import math
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))


def worker(case):
    c = json.loads(case)
    import cam_geom as cg
    cg.RO = c["ro"]
    cg.D_contact.__defaults__ = (c["ro"],)
    cg.Lobe.__init__.__defaults__ = (7.5, 17.5, c["ro"])
    import cam_fea as cf
    cf.W = c["W"]
    cf.N_LOBES = c["n"]
    cf.DESIGN = {c["R"]: (c["id"], c["T_open"])}
    r = cf.run_case(c["alpha"], c["mu"], c["R"], label=c["id"], lobe_range=tuple(c["band_R"]), verbose=False)
    keep = ("outcome", "theory", "final_ratio", "torque_at_first_yield_Nm", "design_torque_Nm", "runtime_s")
    print("RESULT " + json.dumps(dict(c, **{k: r.get(k) for k in keep}), default=float), flush=True)


def cases(d):
    out = []
    for s in d["lobe_sets"]:
        for cid in s["served"]:
            pc = s["per_cap"][cid]
            out.append(dict(id=cid, set=s["set"], ro=d.get("ro_mm", 32.0), n=s["n_lobes"], alpha=s["alpha_deg"],
                            mu=d["mu"], band_R=[s["band_mm"][0] / 2, s["band_mm"][1] / 2],
                            W=round(s["lobe_h"] - d.get("lead_in_mm", 0.0), 3), N=pc["N_per_lobe"],
                            h_needed=pc["h_needed"]))
    return out


def main(path, workers=12, only=None):
    d = json.load(open(path))
    prof = {c["id"]: c for c in json.load(open(path)).get("containers", [])}
    sys.path.insert(0, os.path.join(HERE, "..", "..", "design_tool"))
    import opener_designer as od
    p = od.default_profile(d["condition"])
    caps = {c["id"]: c for c in p["containers"]}
    caps.update(prof)
    jobs = []
    for c in cases(d):
        cap = caps[c["id"]]
        c["R"] = cap["cap_d_mm"] / 2
        c["T_open"] = cap.get("torque_Nm") or od.torque_from_csv(cap["cap_d_mm"])
        if not only or c["id"] in only:
            jobs.append(c)
    env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1",
               MKL_NUM_THREADS="1")
    running, res = [], []
    t0 = time.time()
    while jobs or running:
        while jobs and len(running) < workers:
            c = jobs.pop(0)
            running.append((c, subprocess.Popen([sys.executable, os.path.abspath(__file__), "--case", json.dumps(c)],
                                                cwd=HERE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                                text=True, env=env)))
        time.sleep(2)
        for item in [r for r in running if r[1].poll() is not None]:
            running.remove(item)
            c, pr = item
            line = [l for l in pr.stdout.read().splitlines() if l.startswith("RESULT ")]
            r = json.loads(line[-1][7:]) if line else dict(c, outcome="failed", error=pr.stderr.read()[-600:])
            ty, td = r.get("torque_at_first_yield_Nm"), r.get("design_torque_Nm")
            r["yield_over_design"] = round(ty / td, 3) if ty and td else None
            r["pass"] = r.get("outcome") == "lock" and (ty is None or ty >= td)   # None = no yield before slip/end
            res.append(r)
            print(f"  {r['id']} (set {r['set']}, {r['n']} lobes, W {r['W']} mm, ro {r['ro']}): {r.get('outcome')}, "
                  f"first yield {ty} Nm vs design {td} Nm -> x{r['yield_over_design']}  "
                  f"{'PASS' if r['pass'] else 'FAIL'}  [{time.time() - t0:.0f} s]", flush=True)
    out = os.path.join(os.path.dirname(os.path.abspath(path)), "fea_check.json")
    if only and os.path.exists(out):              # re-run of some cases: keep the others from the last run
        res += [r for r in json.load(open(out))["cases"] if r["id"] not in only]
    res.sort(key=lambda r: (r["set"], r["id"]))
    json.dump(dict(design=os.path.relpath(path, HERE), ro_mm=d.get("ro_mm"), cases=res,
                   all_pass=all(r["pass"] for r in res)), open(out, "w"), indent=1)
    print(f"{sum(r['pass'] for r in res)}/{len(res)} pass -> {out}")


if __name__ == "__main__":
    if sys.argv[1] == "--case":
        worker(sys.argv[2])
    else:
        only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
        args = [a for a in sys.argv[1:] if a != "--only" and (only is None or a != ",".join(only))]
        main(args[0], int(args[1]) if len(args) > 1 else 12, only)
