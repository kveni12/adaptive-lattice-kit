"""STEP/STL for one FEA-checked lotion ring from cam_lotion_sets.py (one plate pair, a lobe file per set).

Uses the designer's CAD path (design_tool/opener_designer.py build_cad + place_posts) with the searched geometry:
pivot circle ro, band 8 mm, web 6 mm, alpha 7.125 deg, the set layout and the lobe counts the FEA scored.
Each set's lobe body sits mid-window: between (load-bearing height needed + the 1 mm lead-in) and the shortest
usable height of the caps it serves (cap height - 1 mm, and at most HMAX), so it has spare both ways.

    PY=../../../../fenicsx-sim/env/bin/python
    $PY cam_lotion_cad.py S6 16     # design S6, lobes up to 16 mm -> design_tool/out/lotion_S6/
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cam_bo_lotion as bl     # noqa: E402
import cam_lotion_sets as ls   # noqa: E402

ROOT = bl.ROOT
sys.path.insert(0, os.path.join(ROOT, "design_tool"))
import opener_designer as od   # noqa: E402

PUSH_LIMIT = 22.2              # N, palm push (Arthritis Foundation guide), as in the designer


def plot_top(d):
    """Top view per lobe set: plate, every pivot hole, posts, lobes on the smallest and largest cap they serve."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    cg = od.cg
    caps = {c["id"]: c for c in ls.CAPS}
    holes = od.hole_angles(d["lobe_counts"])
    fig, axs = plt.subplots(1, len(d["lobe_sets"]), figsize=(5 * len(d["lobe_sets"]), 5.6))
    for ax, s, col in zip(np.atleast_1d(axs), d["lobe_sets"], ["#2a6fdb", "#e8622c", "#2f9e57"]):
        ax.add_patch(plt.Circle((0, 0), d["posts"]["plate_r"], fill=False, color="0.3", lw=1))
        for h in holes:
            ax.add_patch(plt.Circle((cg.RO * math.cos(h), cg.RO * math.sin(h)), 1.6, color="0.2"))
        k = d["posts"]["n_posts"]
        for i in range(k):
            a = math.radians(90 + d["posts"]["post_ang"]) + 2 * math.pi * i / k
            ax.add_patch(plt.Circle((d["posts"]["post_r"] * math.cos(a), d["posts"]["post_r"] * math.sin(a)), 4,
                                    color="0.6"))
        L = cg.Lobe(math.radians(s["alpha_deg"]), R_lo=s["band_mm"][0] / 2, R_hi=s["band_mm"][1] / 2)
        out = cg.loop_points(L.outline)
        piv = [math.pi / 2 + 2 * math.pi * i / s["n_lobes"] for i in range(s["n_lobes"])]
        Rs = [caps[i]["R"] for i in s["members"]]
        for R, sty in ((min(Rs), "-"), (max(Rs), "--")):
            ax.add_patch(plt.Circle((0, 0), R, color="0.88", zorder=0))
            for ph in piv:
                w = L.to_world(out, L.pose(R, ph))
                ax.plot(*np.vstack([w, w[:1]]).T, color=col, ls=sty, lw=1.2)
        gap = min(cg.check_pose(L, R, n=s["n_lobes"])["lobe_lobe_gap"] for R in np.linspace(min(Rs), max(Rs), 5))
        ax.set_title(f"set {s['set']}: {', '.join(s['members'])}\n{s['n_lobes']} lobes, body {s['lobe_h']} mm, "
                     f"min lobe gap {gap:.1f} mm", fontsize=10)
        ax.set_aspect("equal")
        ax.set_xlim(-55, 55)
        ax.set_ylim(-55, 55)
        ax.axis("off")
    fig.text(0.5, 0.015, f"pivot circle {d['ro_mm']} mm; one plate pair with {len(holes)} pivot holes "
             f"(min pitch {d['hole_pitch_mm']} mm) and {d['posts']['n_posts']} posts at r {d['posts']['post_r']} mm; "
             "lobes on the smallest (solid) and largest (dashed) cap of each set", ha="center", fontsize=10)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    path = os.path.join(ROOT, "figures", f"{d['profile']}_top.png")
    fig.savefig(path, dpi=130, bbox_inches="tight", pad_inches=0.15)
    return path


def main(tag, hmax):
    bl.H_STD = hmax
    d_id = int(tag.lstrip("Ss"))
    rs = [r for r in ls.load() if int(r["design"]) == d_id]
    ls.install(ls.parse(rs[0]["groups"]))
    x = {k: rs[0][k] for k in bl.KEYS}
    bl.base.set_geometry(x)                         # cam_geom globals: ro, band, web (shared with od.cg)
    (score, served, choice), _ = ls.plate_score(rs)
    sets = []
    for i, ((band, members), c) in enumerate(zip(bl.sets_of(x), choice)):
        lo = c["h"] + bl.LEAD_IN                                    # c["h"] = largest need among served caps
        hi = min(min(hmax, m["h"] - 1.0) for m in members if m["id"] in c["served"])
        body = math.floor(0.5 * (lo + hi) * 10) / 10
        sets.append(dict(set=chr(65 + i), alpha_deg=x["alpha"], band_mm=[round(2 * band[0], 2), round(2 * band[1], 2)],
                         n_lobes=c["n"], lobe_h=body, window_mm=[round(lo, 2), round(hi, 2)],
                         strength_spare_mm=round(body - lo, 2), fit_spare_mm=round(hi - body, 2),
                         members=[m["id"] for m in members], served=c["served"]))
    ns = [s["n_lobes"] for s in sets]
    posts = None
    for n_posts in (3, 4, 5, 6):
        posts = od.place_posts(sets, n_posts)
        if posts:
            break
    caps = {c["id"]: c for c in ls.CAPS}
    T_max = max(caps[i]["T"] for i in served)          # T is already the 1.5x design torque
    plate_r = posts["plate_r"] if posts else od.PLATE_R
    L = max(plate_r + od.GRIP_CLEAR, math.ceil(T_max * 1000 / PUSH_LIMIT / 5) * 5)
    d = dict(profile=f"lotion_{tag.upper()}", source="sim/twist_grip/cam_lotion_sets.py (FEA-checked)",
             condition="lotion", mu=bl.MU_L, ro_mm=x["ro"], t_band_mm=x["t_band"], w_web_mm=x["w_web"],
             lead_in_mm=bl.LEAD_IN, h_max_mm=hmax, n_lobes=max(ns), lobe_counts=ns, hole_pitch_mm=round(od.hole_pitch(ns, x["ro"]), 1),
             plate_gap_lobe_h=max(s["lobe_h"] for s in sets), lobe_sets=sets, posts=posts, lever_L_mm=L,
             push_N={i: round(caps[i]["T"] * 1000 / L, 1) for i in served}, served=sorted(served),
             not_served=sorted(set(caps) - set(served)))
    out = os.path.join(ROOT, "design_tool", "out", d["profile"])
    os.makedirs(out, exist_ok=True)
    if posts is None:
        d["cad_files"] = "skipped: no spacer-post position clears every lobe set"
    else:
        d["cad_files"] = od.build_cad(d, out)
    d["n_pivot_holes"] = len(od.hole_angles(ns))
    json.dump(d, open(os.path.join(out, "design.json"), "w"), indent=1)
    if posts:
        print("  top view:", plot_top(d))
    print(json.dumps({k: d[k] for k in ("profile", "ro_mm", "lobe_counts", "hole_pitch_mm", "plate_gap_lobe_h",
                                        "lever_L_mm", "served", "posts")}, indent=1))
    for s in sets:
        print(f"  set {s['set']}: {', '.join(s['members'])}: {s['n_lobes']} lobes, body {s['lobe_h']} mm in window "
              f"{s['window_mm']} (spare: strength {s['strength_spare_mm']}, fit {s['fit_spare_mm']} mm), "
              f"serves {' '.join(s['served']) or '-'}")
    print("  push at the palm post (N):", d["push_N"])
    print("  ->", out)


if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 15.0)
