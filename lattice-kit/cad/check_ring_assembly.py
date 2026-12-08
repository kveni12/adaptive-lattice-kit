"""3D interference check of a built cam ring, on the exported STEP files (what gets printed).

For every lobe set of an opener_designer design.json, the set's lobes are posed on their pivots touching a cap
at each end of the set's band and at every served cap, as in cam_ring.assembly(). The check measures, solid
against solid:
  - lobe vs lobe (neighbours): overlap volume and minimum gap;
  - lobe vs top part (plate, spacer posts, lever rib) and vs bottom plate: overlap volume;
  - lobe vs what hangs in the lobe layer (posts, lever rib): minimum radial gap;
  - lobe vs cap cylinder: overlap volume (should be ~0: the pose is the touching pose).

    PY=../../fenicsx-sim/env/bin/python
    $PY cad/check_ring_assembly.py design_tool/out/search_lotion_h16

Writes <dir>/assembly_check.json and prints one line per set and cap.
"""
import json
import math
import os
import sys

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "design_tool"))
import cam_ring as cr  # noqa: E402
import opener_designer as od  # noqa: E402

OVERLAP_TOL = 0.05     # mm^3: below this an intersection is meshing noise, not interference
MIN_GAP = 0.5          # mm: lobe-lobe and lobe-post gap we require in the printed parts


def load(path):
    return cq.importers.importStep(path).val()


def vol_overlap(a, b):
    """Intersection volume; the boolean only runs when the solids touch (BRep distance 0), which keeps the
    check to seconds per pose instead of minutes."""
    if a.distance(b) > 1e-6:
        return 0.0
    try:
        return a.intersect(b).Volume()
    except Exception:            # OCC returns an empty compound for disjoint solids on some builds
        return 0.0


def near(part, solid, pad=1.0):
    """The part cut to the solid's bounding box (+pad): booleans against the whole plate cost minutes."""
    bb = solid.BoundingBox()
    box = cq.Solid.makeBox(bb.xlen + 2 * pad, bb.ylen + 2 * pad, bb.zlen + 2 * pad,
                           cq.Vector(bb.xmin - pad, bb.ymin - pad, bb.zmin - pad))
    return part.intersect(box)


REACH = 3.0           # mm: lobe-post gaps are searched only this far; json reports REACH for "at least REACH"


def gap_to(solid, part, reach=REACH):
    """Minimum distance from solid to part, looked for within `reach` mm; reports `reach` if nothing is closer."""
    local = near(part, solid, reach)
    return min(solid.distance(local), reach) if local.Volume() > 1e-9 else reach


def check(outdir):
    d = json.load(open(os.path.join(outdir, "design.json")))
    od.set_ro(d.get("ro_mm", od.RO_DEFAULT))
    clr = cr.CamRingParams().clr
    gap = d["plate_gap_lobe_h"] + 2 * clr
    top = load(os.path.join(outdir, "top.step")).rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 180)   # back to use frame
    bottom = load(os.path.join(outdir, "bottom.step"))
    # what hangs inside the lobe layer: the top part cut to the gap (posts, lever rib), plates excluded
    layer = cq.Solid.makeBox(300, 300, gap - 0.2, cq.Vector(-150, -150, -gap + 0.1))
    hanging = top.intersect(layer)
    slab = cq.Solid.makeBox(300, 300, gap + 2, cq.Vector(-150, -150, -gap - 1))   # the plates' faces at the lobes
    top, bottom = top.intersect(slab), bottom.intersect(slab)
    caps = {c["id"]: c["cap_d_mm"] for c in od.default_profile(d["condition"])["containers"]}
    rows = []
    for s in d["lobe_sets"]:
        ps = cr.CamRingParams(n_lobes=s["n_lobes"], alpha_deg=s["alpha_deg"], cap_min=s["band_mm"][0],
                              cap_max=s["band_mm"][1], lobe_h=d["plate_gap_lobe_h"], body_h=s["lobe_h"])
        L = cr.lobe_geom(ps)
        lobe = load(os.path.join(outdir, f"lobe_{s['set']}.step"))
        sizes = sorted({s["band_mm"][0], s["band_mm"][1], *(caps[c] for c in s["served"])})
        for cap_d in sizes:
            posed = []
            for phi in cr.pivots(ps):
                pose = L.pose(cap_d / 2, phi)
                posed.append(lobe.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), math.degrees(pose["beta"]))
                             .translate(cq.Vector(float(pose["P"][0]), float(pose["P"][1]), -gap + clr)))
            cap = cq.Solid.makeCylinder(cap_d / 2, gap + 20, cq.Vector(0, 0, -gap - 10))
            n = len(posed)
            ll_gap = min(posed[i].distance(posed[(i + 1) % n]) for i in range(n))
            ll_ov = max(vol_overlap(posed[i], posed[(i + 1) % n]) for i in range(n))
            post_gap = min(gap_to(p, hanging) for p in posed)
            plate_ov = max(max(vol_overlap(p, near(top, p)), vol_overlap(p, near(bottom, p))) for p in posed)
            cap_ov = vol_overlap(posed[0], cap)          # every lobe of a set takes the same pose on the cap
            ok = ll_ov < OVERLAP_TOL and plate_ov < OVERLAP_TOL and ll_gap >= MIN_GAP and post_gap >= MIN_GAP
            r = dict(set=s["set"], n_lobes=n, cap_d=cap_d, lobe_lobe_gap=round(ll_gap, 2),
                     lobe_lobe_overlap_mm3=round(ll_ov, 3), lobe_post_gap=round(post_gap, 2),
                     lobe_plate_overlap_mm3=round(plate_ov, 3), lobe_cap_overlap_mm3=round(cap_ov, 3), ok=ok)
            rows.append(r)
            print(f"  set {s['set']} ({n} lobes) cap {cap_d:5.1f} mm: lobe-lobe gap {ll_gap:5.2f} mm, "
                  f"lobe-post/rib gap {('>=' if post_gap >= REACH else '  ') + format(post_gap, '.2f')} mm, overlaps lobe-lobe {ll_ov:.3f} / plates {plate_ov:.3f} / "
                  f"cap {cap_ov:.3f} mm3  {'OK' if ok else 'FAIL'}", flush=True)
    out = dict(design=os.path.relpath(outdir, HERE), min_gap_required_mm=MIN_GAP, rows=rows,
               all_ok=all(r["ok"] for r in rows))
    json.dump(out, open(os.path.join(outdir, "assembly_check.json"), "w"), indent=1)
    print(f"{sum(r['ok'] for r in rows)}/{len(rows)} poses OK -> {os.path.join(outdir, 'assembly_check.json')}")
    return out


if __name__ == "__main__":
    for path in sys.argv[1:]:
        print(path)
        check(os.path.abspath(path))
