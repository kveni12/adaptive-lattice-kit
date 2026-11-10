"""Analyze the bench tests in ../data/tests/*.csv against the proposal targets -> ../data/test_results.csv.

See ../data/TEST_PROTOCOL.md. Missing sheets are reported as "not tested", never as a pass.
  --init       write empty sheets with the right headers into data/tests/
  --synthetic  write made-up sheets into data/tests_synthetic/ and analyze those (to check the
               script, NOT results)
Plain Python 3. Run: python3 sim/analyze_tests.py [--init | --synthetic]
"""
import csv
import os
import random
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
sys.path.insert(0, HERE)
from clamp_calcs import MU, mu_from_slip, slip_torque  # noqa: E402

L_HANDLE = 0.070      # m, push point from the cap axis
F_PALM, F_PINCH = 22.2, 11.1
SHEETS = {
    "t0_pivot": ["container_id", "cap_d_mm", "contact_face", "strap_tightens", "notes"],
    "t1_torque": ["container_id", "rep", "torque_nm"],
    "t2_force": ["container_id", "condition", "kit", "rep", "force_n", "radius_mm"],
    "t3_slip": ["container_id", "cap_d_mm", "rep", "slack_tension_n", "slip_torque_nm"],
    "t4_cycles": ["cap_d_mm", "cycle", "force_n", "damage"],
    "t5_pump": ["container_id", "mode", "rep", "force_n"],
    "t6_print": ["part", "slicer_time_h", "actual_time_h", "filament_g", "failures"],
}


def read(folder, name):
    path = os.path.join(folder, f"{name}.csv")
    if not os.path.exists(path):
        return []
    with open(path, newline="") as f:
        return [r for r in csv.DictReader(f) if any(v.strip() for v in r.values() if v)]


def write_sheets(folder, rows_by_sheet=None):
    os.makedirs(folder, exist_ok=True)
    for name, cols in SHEETS.items():
        with open(os.path.join(folder, f"{name}.csv"), "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            w.writerows((rows_by_sheet or {}).get(name, []))


def planning_caps():
    """Current planning torques for the four containers the sample sheet covers."""
    path = os.path.join(DATA, "containers.csv")
    by = {}
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            if r["torque_est_nm"]:
                by[r["id"]] = (float(r["cap_d_mm"]), float(r["torque_est_nm"]))
    want = ["C01", "C05", "C09", "C11"]
    missing = [i for i in want if i not in by]
    if missing:
        raise SystemExit(f"containers.csv is missing planning torque for {', '.join(missing)}")
    return {i: by[i] for i in want}


def write_measured_torques(t1_rows):
    """Put the mean of each container's T1 reps into containers.csv torque_open_nm."""
    groups = {}
    for r in t1_rows:
        groups.setdefault(r["container_id"].strip(), []).append(float(r["torque_nm"]))
    if not groups:
        return []
    path = os.path.join(DATA, "containers.csv")
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
        fields = list(rows[0].keys()) if rows else []
    known = {r["id"] for r in rows}
    written = []
    for cid, vals in groups.items():
        if cid not in known:
            print(f"T1 container {cid} is not in containers.csv; left unchanged")
            continue
        mean = statistics.mean(vals)
        for r in rows:
            if r["id"] == cid:
                r["torque_open_nm"] = f"{mean:.3f}"
        written.append((cid, mean, len(vals)))
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    return written


def synthetic():
    rng = random.Random(1)
    caps = planning_caps()
    t2 = []
    for cid, (d, tau) in caps.items():
        for rep in range(1, 4):
            r = d / 2
            t2.append({"container_id": cid, "condition": "dry", "kit": "no", "rep": rep,
                       "force_n": round(tau / (r / 1000) * rng.uniform(0.9, 1.1), 1), "radius_mm": r})
            t2.append({"container_id": cid, "condition": "dry", "kit": "yes", "rep": rep,
                       "force_n": round(tau / L_HANDLE * rng.uniform(1.0, 1.2), 1), "radius_mm": 70})
    return {
        "t0_pivot": [{"container_id": "C03", "cap_d_mm": 20, "contact_face": "+Y", "strap_tightens": "yes", "notes": ""},
                     {"container_id": "C11", "cap_d_mm": 35, "contact_face": "+Y", "strap_tightens": "yes", "notes": ""}],
        "t2_force": t2,
        "t3_slip": [{"container_id": c, "cap_d_mm": d, "rep": k, "slack_tension_n": slack,
                     "slip_torque_nm": round(slip_torque(slack, d, 0.45) * rng.uniform(0.98, 1.02), 3)}
                    for c, d in [("C01", 15), ("C11", 35)] for k, slack in enumerate([2, 5, 10], 1)],
        "t4_cycles": [{"cap_d_mm": 15, "cycle": n, "force_n": round(4.5 * (1 + 0.0003 * n), 2), "damage": "none"}
                      for n in range(0, 201, 25)],
    }


def analyze(folder):
    res = []

    def add(test, target, value, passed, n):
        res.append({"test": test, "target": target, "value": value,
                    "result": "not tested" if passed is None else ("PASS" if passed else "FAIL"), "n": n})

    t0 = read(folder, "t0_pivot")
    ok = [r["contact_face"].strip() == "+Y" and r["strap_tightens"].strip().lower() == "yes" for r in t0]
    add("T0 pivot on +Y jaw, strap tightens", "all caps", f"{sum(ok)}/{len(ok)} caps", all(ok) if ok else None, len(t0))

    t2 = read(folder, "t2_force")
    groups = {}
    for r in t2:
        groups.setdefault((r["container_id"], r["condition"], r["kit"]), []).append(r)
    kit_rows = [(k, v) for k, v in groups.items() if k[2] == "yes"]
    worst = max((statistics.mean(float(x["force_n"]) for x in v) for _, v in kit_rows), default=None)
    add("T2 push with kit (worst container mean)", f"< {F_PALM} N", None if worst is None else f"{worst:.1f} N",
        None if worst is None else worst < F_PALM, len(kit_rows))
    add("T2 push with kit (worst container mean)", f"< {F_PINCH} N (proposal)", None if worst is None else f"{worst:.1f} N",
        None if worst is None else worst < F_PINCH, len(kit_rows))
    reds = []
    for (cid, cond, kit), v in kit_rows:
        bare = groups.get((cid, cond, "no"))
        if bare:
            fb = statistics.mean(float(x["force_n"]) for x in bare)
            fk = statistics.mean(float(x["force_n"]) for x in v)
            reds.append(1 - fk / fb)
    add("T2 force reduction (worst container)", ">= 60 %", None if not reds else f"{100 * min(reds):.0f} %",
        None if not reds else min(reds) >= 0.60, len(reds))

    t3 = read(folder, "t3_slip")
    mus = []
    for r in t3:
        # Thick-liner capstan, the same inversion as clamp_calcs.mu_from_slip:
        # tau = (T1 - T2) * r, T1/T2 = exp(mu * phi * R_cap / r).
        mus.append(mu_from_slip(float(r["cap_d_mm"]), float(r["slack_tension_n"]),
                                float(r["slip_torque_nm"])))
    add("T3 mu_eff, thick-liner capstan, lotion (min)", f">= {MU['wet']} (design lotion value)",
        None if not mus else f"{min(mus):.2f} (mean {statistics.mean(mus):.2f})",
        None if not mus else min(mus) >= MU["wet"], len(t3))

    t4 = read(folder, "t4_cycles")
    if t4:
        by = {}
        for r in t4:
            by.setdefault(r["cap_d_mm"], []).append(r)
        drift = max(abs(float(max(v, key=lambda x: int(x["cycle"]))["force_n"]) /
                        float(min(v, key=lambda x: int(x["cycle"]))["force_n"]) - 1) for v in by.values())
        cycles = min(max(int(x["cycle"]) for x in v) for v in by.values())
        damaged = any(r["damage"].strip().lower() not in ("", "none") for r in t4)
        add("T4 durability", "> 200 cycles, < 10 % drift, no cracks", f"{cycles} cycles, {100 * drift:.1f} % drift",
            cycles >= 200 and drift < 0.10 and not damaged, len(t4))
    else:
        add("T4 durability", "> 200 cycles, < 10 % drift, no cracks", None, None, 0)

    t6 = read(folder, "t6_print")
    tot = sum(float(r["actual_time_h"] or 0) for r in t6) if t6 else None
    add("T6 total print time", "< 3.5 h", None if tot is None else f"{tot:.2f} h",
        None if tot is None else tot < 3.5, len(t6))
    return res


def main():
    if "--init" in sys.argv:
        folder = os.path.join(DATA, "tests")
        if os.path.exists(folder) and os.listdir(folder):
            print(f"{folder} already has sheets; not overwriting")
        else:
            write_sheets(folder)
            print(f"wrote empty sheets to {folder}")
        return
    if "--synthetic" in sys.argv:
        folder = os.path.join(DATA, "tests_synthetic")
        write_sheets(folder, synthetic())
        out = os.path.join(DATA, "tests_synthetic", "test_results_SYNTHETIC.csv")
        print("SYNTHETIC DATA: checks the script only, these are not results\n")
    else:
        folder = os.path.join(DATA, "tests")
        out = os.path.join(DATA, "test_results.csv")
        written = write_measured_torques(read(folder, "t1_torque"))
        for cid, mean, n in written:
            print(f"wrote containers.csv {cid} torque_open_nm = {mean:.3f} N·m from {n} reps")
    res = analyze(folder)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(res[0]))
        w.writeheader()
        w.writerows(res)
    for r in res:
        print(f"{r['result']:10} {r['test']:48} target {r['target']:28} value {r['value']}")
    print(f"\nwrote {out}")


if __name__ == "__main__":
    main()
