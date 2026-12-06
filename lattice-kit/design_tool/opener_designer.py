"""Opener designer: from one person's containers and hand limits to a camming-ring opener built for them.

    python3 design_tool/opener_designer.py [profile.json] [--cad]

Input profile (JSON; default = the 12 test containers, lotion, 22.2 N palm push):
    {"name": "...", "condition": "dry" | "lotion", "push_limit_N": 22.2, "mu": 0.42 (optional, measured),
     "containers": [{"id": "C01", "cap_d_mm": 15, "cap_h_mm": 18, "torque_Nm": 0.40}, ...]}
    torque_Nm may be omitted: the containers.csv estimate for that diameter is then used.

What it decides, and from what:
  1. Camming angle. The lobe locks if tan(alpha) <= mu (FEA: T/N = tan(alpha) to 0.2 %). The design takes
     tan(alpha) = mu / LOCK_MARGIN for the person's worst condition (dry mu 0.5, lotion mu 0.15).
  2. Lobe sets. One log-spiral lobe covers caps whose contact distances D(R) differ by at most
     exp(MAX_ROT * tan(alpha)). The caps are split greedily into bands, smallest first, so the person gets
     the fewest swappable lobe sets. All sets share one pair of plates (same pivots), so the ring is one
     part plus N lobe trios.
  3. Lobe count and height. Each lobe pushes N = T / (n R tan(alpha)) on the cap. The contact first yields
     at a force per mm of lobe height taken from the contact FEA (sim/twist_grip/cam_fea_results.json,
     cases at alpha 8, 13.75 and 22.62, interpolated in cap radius and angle; force scales with height). The height needed must fit
     on the shortest cap of the band; if it does not, the designer adds lobes (3 -> 4 -> 5) or reports the
     container as not served.
  4. Lever. Palm-post distance L = max design torque / push limit, at least clear of the plate.
  4b. Lobe counts per set. Each set keeps its own lobe count; the plates carry the pivot holes of every set
     (union of the patterns). That works while neighbouring holes stay MIN_HOLE_PITCH apart (M3 nut pocket
     plus a wall); otherwise every set falls back to one common count that all of them can fit.
  5. Spacer posts. Placed at a radius and angle that clear the swept area of every lobe set on every cap.

Design torque = 1.5 x the container's opening torque, as in all the FEA.
Writes design_tool/out/<name>/design.json (+ CAD with --cad: STEP/STL of plates and each lobe set).
"""
import csv
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(ROOT, "sim", "twist_grip"))
import cam_geom as cg  # noqa: E402

MU = {"dry": 0.5, "lotion": 0.15}
LOCK_MARGIN = 1.2           # tan(alpha) = mu / 1.2 (FEA case 4 locked at 94 % of mu, so keep some margin)
MAX_ROT_DEG = 130.0         # largest lobe swing cam_geom builds cleanly (default ring: 121 deg)
SF_TORQUE = 1.5
CAP_TOL = 0.5               # band edges padded by this on the diameter, mm
H_MIN, H_STD = 6.0, 15.0    # lobe height range, mm (FEA used 15)
LEAD_IN = 1.0               # 45 deg chamfer on the lobe's lower (cap-entry) edge, mm. The chamfered strip of the
                            # cam face does not touch the cap, so lobe body = load-bearing height + LEAD_IN
                            # (h_needed below is the load-bearing height from the FEA; lobe_h is the body)
CONTACT_SF = 1.1            # contact-yield torque moves ~7-10 % with the contact penalty (cam FEA checks)
PLATE_R = 41.0
GRIP_CLEAR = 20.0           # palm post at least this far outside the plate


# ---------------------------------------------------------------------------- inputs

def default_profile(condition="lotion"):
    rows = list(csv.DictReader(open(os.path.join(ROOT, "data", "containers.csv"))))
    cs = [dict(id=r["id"], cap_d_mm=float(r["cap_d_mm"]), cap_h_mm=float(r["cap_h_mm"]),
               torque_Nm=float(r["torque_est_nm"])) for r in rows if r["torque_est_nm"]]
    return dict(name=f"test12_{condition}", condition=condition, push_limit_N=22.2, containers=cs)


def torque_from_csv(d):
    rows = [r for r in csv.DictReader(open(os.path.join(ROOT, "data", "containers.csv"))) if r["torque_est_nm"]]
    ds = np.array([float(r["cap_d_mm"]) for r in rows])
    ts = np.array([float(r["torque_est_nm"]) for r in rows])
    o = np.argsort(ds)
    return float(np.interp(d, ds[o], ts[o]))


# ---------------------------------------------------------------------------- FEA-calibrated contact limit

def contact_limit(alpha_deg):
    """Per-lobe normal force at first contact yield per mm of lobe height, f(R), for lobes of angle alpha_deg.

    FEA points (plane stress, so force scales exactly with lobe height): alpha 13.75 on 15/25/35 mm caps
    (cam_fea_results.json, case 1), alpha 22.62 on 15/25/35 mm (cam_fea_design_results.json) and alpha 8 on
    25 mm (case 4). Steeper spirals concentrate the contact more: at 25 mm the limit falls from 13.7 N/mm
    (8 deg) to 11.4 (13.75) to 9.0 (22.62). Between the two full curves interpolate linearly in alpha; below
    13.75 scale the 13.75 curve by the 8 deg / 13.75 deg ratio at 25 mm; above 22.62 extrapolate linearly
    (flagged: no FEA there). Divided by CONTACT_SF for the +-10 % penalty sensitivity."""
    tw = os.path.join(ROOT, "sim", "twist_grip")
    curves, a8 = {}, None
    for fn, pick in (("cam_fea_results.json", lambda c: c["label"].startswith("case1")),
                     ("cam_fea_design_results.json", lambda c: c["label"].startswith("dry_"))):
        res = json.load(open(os.path.join(tw, fn)))
        W = res["params"]["W"] if "params" in res else res["design"]["lobe_h"]
        for c in res["cases"]:
            if not c["torque_at_first_yield_Nm"]:
                continue
            f = c["torque_at_first_yield_Nm"] * 1000 / (c["n_lobes"] * c["R_mm"] * c["tan_alpha"]) / W
            if pick(c):
                curves.setdefault(round(c["alpha_deg"], 2), []).append((c["R_mm"], f))
            elif c["label"] == "case4_25mm":
                a8 = (c["alpha_deg"], f)
    (a1, c1), (a2, c2) = sorted((a, np.array(sorted(v)).T) for a, v in curves.items())
    g1 = lambda r: float(np.interp(r, c1[0], c1[1]))
    g2 = lambda r: float(np.interp(r, c2[0], c2[1]))
    if alpha_deg <= a1:
        k = 1 + (a8[1] / g1(12.5) - 1) * (a1 - alpha_deg) / (a1 - a8[0])
        return lambda r: g1(r) * k / CONTACT_SF
    t = (alpha_deg - a1) / (a2 - a1)
    return lambda r: ((1 - t) * g1(r) + t * g2(r)) / CONTACT_SF


# ---------------------------------------------------------------------------- design steps

def rotation_deg(R_lo, R_hi, tan_a):
    a = math.atan(tan_a)
    return math.degrees(math.log(cg.D_contact(R_lo, a) / cg.D_contact(R_hi, a)) / tan_a)


def make_bands(caps, tan_a):
    """Greedy split of sorted cap diameters into lobe bands with swing <= MAX_ROT_DEG."""
    ds = sorted({c["cap_d_mm"] for c in caps})
    bands, lo = [], None
    for d in ds:
        if lo is None:
            lo, hi = d, d
            continue
        if rotation_deg((lo - CAP_TOL) / 2, (d + CAP_TOL) / 2, tan_a) <= MAX_ROT_DEG:
            hi = d
        else:
            bands.append((lo, hi))
            lo, hi = d, d
    bands.append((lo, hi))
    return [(lo - CAP_TOL, hi + CAP_TOL) for lo, hi in bands]


def lobe_gap_ok(alpha, R_lo, R_hi, n):
    L = cg.Lobe(alpha, R_lo=R_lo, R_hi=R_hi)
    gaps = [cg.check_pose(L, R, n=n) for R in np.linspace(R_lo, R_hi, 9)]
    return all(not g["lobes_overlap"] and g["lobe_lobe_gap"] > 1.0 for g in gaps)


def size_band(band, members, tan_a, f_y):
    """Smallest lobe count n (3..5) whose required height fits every member cap; else serve what fits."""
    alpha = math.atan(tan_a)
    R_lo, R_hi = band[0] / 2, band[1] / 2
    for n in (3, 4, 5):
        if not lobe_gap_ok(alpha, R_lo, R_hi, n):
            continue
        need = {}
        for c in members:
            R = c["cap_d_mm"] / 2
            N = c["T_design"] * 1000 / (n * R * tan_a)
            need[c["id"]] = dict(N_per_lobe=round(N, 1), h_needed=round(N / f_y(R), 2), cap_h=c["cap_h_mm"])
        h = max(H_MIN, max(v["h_needed"] for v in need.values()) + LEAD_IN)
        h = math.ceil(h * 2) / 2
        fit = [k for k, v in need.items() if h <= v["cap_h"] - 1.0]
        if len(fit) == len(members) and h <= H_STD:
            return dict(n_lobes=n, lobe_h=h, served=fit, not_served={}, per_cap=need)
        last = (n, h, need, fit)
    n, h, need, fit = last
    # cannot serve all: keep the caps that fit at a height they all allow
    ok = {k: v for k, v in need.items() if v["h_needed"] + LEAD_IN <= min(H_STD, v["cap_h"] - 1.0)}
    h = max(H_MIN, math.ceil((max([v["h_needed"] for v in ok.values()] or [H_MIN]) + LEAD_IN) * 2) / 2)
    served = [k for k in ok if h <= need[k]["cap_h"] - 1.0]
    bad = {k: ("needs %.1f mm of lobe on a %.0f mm tall cap" % (v["h_needed"], v["cap_h"]))
           for k, v in need.items() if k not in served}
    return dict(n_lobes=n, lobe_h=h, served=served, not_served=bad, per_cap=need)


MIN_HOLE_PITCH = 7.5      # mm between pivot-hole centres: M3 nut pocket 6.5 mm across corners + 1 mm wall
POST_D, PIN_D = 8.0, 3.2


def hole_angles(ns):
    return sorted({round(math.pi / 2 + (2 * math.pi * i / n) % (2 * math.pi), 9) for n in set(ns) for i in range(n)})


def hole_pitch(ns, ro):
    a = hole_angles(ns)
    gaps = [((a[(i + 1) % len(a)] - a[i]) % (2 * math.pi)) or 2 * math.pi for i in range(len(a))]
    return 2 * ro * math.sin(min(gaps) / 2)


def place_posts(sets, n):
    """Post radius and angle offset (from a pivot) clearing every lobe set on every cap in its band, and every
    pivot hole. n = number of posts, evenly spaced; each set is posed on its own pivots."""
    from matplotlib.path import Path
    holes = hole_angles([s["n_lobes"] for s in sets])
    polys = []
    for s in sets:
        L = cg.Lobe(math.radians(s["alpha_deg"]), R_lo=s["band_mm"][0] / 2, R_hi=s["band_mm"][1] / 2)
        out = cg.loop_points(L.outline)
        piv = [math.pi / 2 + 2 * math.pi * i / s["n_lobes"] for i in range(s["n_lobes"])]
        for R in np.linspace(L.R_lo, L.R_hi, 15):
            polys += [L.to_world(out, L.pose(R, phi)) for phi in piv]
    pts = np.vstack(polys)
    best = None
    for radii in (np.arange(28.0, 37.5, 1.0), np.arange(38.0, 45.5, 1.0)):   # standard 41 mm plate first; else
        for rp in radii:                                                     # grow it (2 mm rim round the post)
            for ang in np.arange(5.0, 360.0 / n - 5.0, 1.0):
                cs = [rp * np.array([math.cos(math.radians(90 + ang) + 2 * math.pi * k / n),
                                     math.sin(math.radians(90 + ang) + 2 * math.pi * k / n)]) for k in range(n)]
                if any(Path(q).contains_point(c) for q in polys for c in cs):
                    continue
                if any(math.hypot(c[0] - cg.RO * math.cos(h), c[1] - cg.RO * math.sin(h)) < (POST_D + PIN_D) / 2 + 1.0
                       for c in cs for h in holes):
                    continue
                clear = min(float(np.hypot(*(pts - c).T).min()) for c in cs) - POST_D / 2
                if best is None or clear > best[0]:
                    best = (clear, rp, ang)
        if best is not None and best[0] >= 0.5:
            break
    if best is None or best[0] < 0.5:
        return None
    return dict(post_r=best[1], post_ang=best[2], n_posts=n, plate_r=PLATE_R if best[1] <= 37.0 else best[1] + POST_D / 2 + 2.0,
                clearance_mm=round(best[0], 2),
                lobe_envelope_r=round(float(np.hypot(*pts.T).max()), 1))


def design(profile):
    cond = profile["condition"]
    mu = profile.get("mu") or MU[cond]          # measured value (fit_mu.py) overrides the assumed one
    tan_a = mu / LOCK_MARGIN
    alpha = math.atan(tan_a)
    f_y = contact_limit(math.degrees(alpha))
    caps = []
    for c in profile["containers"]:
        T = c.get("torque_Nm") or torque_from_csv(c["cap_d_mm"])
        caps.append(dict(c, torque_Nm=T, T_design=SF_TORQUE * T))
    bands = make_bands(caps, tan_a)
    sets, served, not_served = [], [], {}
    for i, b in enumerate(bands):
        members = [c for c in caps if b[0] <= c["cap_d_mm"] <= b[1]]
        s = size_band(b, members, tan_a, f_y)
        sets.append(dict(set=chr(65 + i), band_mm=[round(b[0], 1), round(b[1], 1)],
                         alpha_deg=round(math.degrees(alpha), 2),
                         lobe_swing_deg=round(rotation_deg(b[0] / 2, b[1] / 2, tan_a), 1),
                         members=[c["id"] for c in members], **s))
        served += s["served"]
        not_served.update(s["not_served"])
    ns = [s["n_lobes"] for s in sets]
    plate = "per-set lobe counts on one plate pair"
    if len(set(ns)) > 1 and hole_pitch(ns, cg.RO) < MIN_HOLE_PITCH:
        # the hole patterns crowd each other: use one count every set can fit (largest such), re-size, re-serve
        common = [k for k in (5, 4, 3) if all(lobe_gap_ok(alpha, s["band_mm"][0] / 2, s["band_mm"][1] / 2, k)
                                             for s in sets)]
        k = common[0] if common else min(ns)
        plate = f"common {k} lobes (mixed counts {ns} put pivot holes {hole_pitch(ns, cg.RO):.1f} mm apart)"
        served, not_served = [], {}
        for s in sets:
            members = [c for c in caps if c["id"] in s["members"]]
            s.update(size_band_fixed(s["band_mm"], members, tan_a, f_y, k))
            s["served"] = [c["id"] for c in members
                           if s["per_cap"][c["id"]]["h_needed"] + LEAD_IN <= min(H_STD, c["cap_h_mm"] - 1.0)]
            h = max(H_MIN, math.ceil((max([s["per_cap"][i]["h_needed"] for i in s["served"]] or [H_MIN]) + LEAD_IN) * 2) / 2)
            s["lobe_h"] = h
            s["not_served"] = {c["id"]: "needs %.1f mm of lobe on a %.0f mm tall cap" % (s["per_cap"][c["id"]]["h_needed"], c["cap_h_mm"])
                               for c in members if c["id"] not in s["served"]}
            served += s["served"]
            not_served.update(s["not_served"])
        ns = [k] * len(sets)
    n = max(ns)
    posts = None
    for n_posts in dict.fromkeys([n if len(set(ns)) == 1 else 3, 3, 4, 5, 6]):
        posts = place_posts(sets, n_posts)
        if posts:
            break
    srv = [c for c in caps if c["id"] in served]
    T_max = max((c["T_design"] for c in srv), default=0.0)
    plate_r = posts["plate_r"] if posts else PLATE_R
    L = max(plate_r + GRIP_CLEAR, math.ceil(T_max * 1000 / profile["push_limit_N"] / 5) * 5)
    pushes = {c["id"]: round(c["T_design"] * 1000 / L, 1) for c in srv}
    return dict(profile=profile["name"], condition=cond, mu=mu, mu_source="measured" if profile.get("mu") else "assumed", tan_alpha=round(tan_a, 4),
                n_lobes=n, lobe_counts=ns, plate=plate, lead_in_mm=LEAD_IN,
                hole_pitch_mm=round(hole_pitch(ns, cg.RO), 1), plate_gap_lobe_h=max(s["lobe_h"] for s in sets), lobe_sets=sets, posts=posts,
                lever_L_mm=L, push_N=pushes, push_limit_N=profile["push_limit_N"],
                served=sorted(served), not_served=not_served)


def size_band_fixed(band, members, tan_a, f_y, n):
    need = {}
    for c in members:
        R = c["cap_d_mm"] / 2
        N = c["T_design"] * 1000 / (n * R * tan_a)
        need[c["id"]] = dict(N_per_lobe=round(N, 1), h_needed=round(N / f_y(R), 2), cap_h=c["cap_h_mm"])
    h = max(H_MIN, math.ceil((max(v["h_needed"] for v in need.values()) + LEAD_IN) * 2) / 2)
    return dict(n_lobes=n, lobe_h=h, per_cap=need)


# ---------------------------------------------------------------------------- CAD

def build_cad(d, outdir):
    sys.path.insert(0, os.path.join(ROOT, "cad"))
    import cam_ring as cr
    from build_all import check, export
    gap_h = d["plate_gap_lobe_h"]
    base = dict(n_lobes=d["n_lobes"], extra_ns=tuple(sorted(set(d["lobe_counts"]))), n_posts=d["posts"]["n_posts"],
                plate_r=d["posts"]["plate_r"],
                lobe_h=gap_h, lead_in=LEAD_IN, lever_L=d["lever_L_mm"],
                post_r_pos=d["posts"]["post_r"], post_ang=d["posts"]["post_ang"])
    files = {}
    cwd = os.getcwd()
    os.makedirs(outdir, exist_ok=True)
    import build_all
    build_all.OUT = outdir
    p = cr.CamRingParams(**base)
    for name, wp in (("top", cr.build_top(p).rotate((0, 0, 0), (1, 0, 0), 180)), ("bottom", cr.build_bottom(p))):
        check(name, wp)
        files[name] = export(name, wp)
    for s in d["lobe_sets"]:
        ps = cr.CamRingParams(**base, alpha_deg=s["alpha_deg"], cap_min=s["band_mm"][0], cap_max=s["band_mm"][1],
                              body_h=s["lobe_h"])
        wp = cr.build_lobe(ps)
        check(f"lobe_{s['set']}", wp)
        files[f"lobe_{s['set']}"] = export(f"lobe_{s['set']}", wp)
    os.chdir(cwd)
    return {k: [os.path.relpath(f, outdir) for f in v] for k, v in files.items()}


def report(d):
    print(f"\n== {d['profile']}  ({d['condition']}, mu {d['mu']}, tan(alpha) {d['tan_alpha']}, "
          f"alpha {d['lobe_sets'][0]['alpha_deg']} deg) ==")
    print(f"ring: lobes per set {d['lobe_counts']} ({d['plate']}; holes {d['hole_pitch_mm']} mm apart), plate gap for {d['plate_gap_lobe_h']} mm lobes, palm post at "
          f"{d['lever_L_mm']} mm, posts r={d['posts']['post_r'] if d['posts'] else '-'}")
    for s in d["lobe_sets"]:
        print(f"  set {s['set']}: caps {s['band_mm'][0]}-{s['band_mm'][1]} mm, swing {s['lobe_swing_deg']} deg, "
              f"{s['n_lobes']} lobes, lobe body {s['lobe_h']} mm, members {', '.join(s['members'])}")
    print("  push at the post (N):", d["push_N"])
    if d["not_served"]:
        print("  NOT served:", d["not_served"])


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    profiles = [json.load(open(args[0]))] if args else [default_profile("dry"), default_profile("lotion")]
    for prof in profiles:
        d = design(prof)
        outdir = os.path.join(HERE, "out", d["profile"])
        os.makedirs(outdir, exist_ok=True)
        if "--cad" in sys.argv:
            if d["posts"] is None:
                d["cad_files"] = "skipped: no spacer-post position clears every lobe set"
            else:
                d["cad_files"] = build_cad(d, outdir)
        json.dump(d, open(os.path.join(outdir, "design.json"), "w"), indent=1)
        report(d)


if __name__ == "__main__":
    main()
