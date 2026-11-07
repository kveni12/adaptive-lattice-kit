"""Step 5: describe and export the designed rest shape (run with /usr/bin/python3).

    /usr/bin/python3 rest_shape.py     -> rest_shape.json, ../../cad/out/liner_anm.stl

The ANM rest shape X sits in the frame fixed by the 3-2-1 pins. For printing and for describing it
we first remove the rigid motion that best maps X onto the target (Kabsch fit over all nodes), so
what remains is shape only. Reports:
  - inverted / squashed tets, a self-approach proxy (surface points that came within 0.3 mm in the rest
    shape but were > 1.2 mm apart on the target)
  - strut width in the rest shape: t_rest = t / |G^-T n| per tet (G = d X / d x, n = in-surface normal of
    the strut's side faces on the target), junction tets excluded
  - bore: best-fit circle (centre, radius), radial deviation vs angle and height, Fourier harmonics
  - wall thickness vs angle (outer minus bore radius about the bore centre), and the tangential
    pre-twist of the outer surface relative to the bore
"""
import json, math, os, struct
import numpy as np
from scipy.spatial import cKDTree
from common import HERE, KIT, load_mesh, capstan

M = load_mesh()
R0 = np.load(os.path.join(HERE, "anm_result.npz"))
x = M["x"]; X = R0["X"].reshape(-1, 3); tets = R0["tets"]; tri, tag = M["tri"], M["tag"]
Rin, Rout, H = float(M["R_in"]), float(M["R_out"]), float(M["H"])
c = capstan(Rin)


def kabsch(P, Q):
    """Rigid (Rm, t) minimising |Rm P + t - Q|."""
    pc, qc = P.mean(0), Q.mean(0)
    U, S, Vt = np.linalg.svd((P - pc).T @ (Q - qc))
    D = np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))])
    Rm = Vt.T @ D @ U.T
    return Rm, qc - Rm @ pc


Rm, t = kabsch(X, x)
Xa = X @ Rm.T + t                                    # rest shape, rigidly aligned to the target
rot_deg = math.degrees(math.acos(np.clip((np.trace(Rm) - 1) / 2, -1, 1)))
d_al = np.linalg.norm(Xa - x, axis=1)
print(f"rigid part removed: rotation {rot_deg:.3f} deg, translation {np.round(t, 4)} mm; "
      f"shape change max {d_al.max():.3f} mm, RMS {np.sqrt((d_al**2).mean()):.3f} mm")

# --- tets
D = lambda P: np.stack([P[tets[:, j]] - P[tets[:, 0]] for j in (1, 2, 3)], axis=-1)
Ds, Dm = D(x), D(Xa)
Jr = np.linalg.det(Dm) / np.linalg.det(Ds)            # rest volume / target volume
G = Dm @ np.linalg.inv(Ds)                            # d X / d x per tet
# --- strut width
cen = x[tets].mean(1)
th = np.arctan2(cen[:, 1], cen[:, 0]); r = np.hypot(cen[:, 0], cen[:, 1]); z = cen[:, 2]
nth = int(M["n_theta"]); hz = H / 2
u = np.mod(th, 2 * np.pi) / (2 * np.pi / nth); v = z / hz
dA = np.abs(u - v - np.round(u - v)); dB = np.abs(u + v - np.round(u + v))
w_r = 2 * np.pi * r / nth
# distance to the strut centreline in mm (approx), and to the nearest junction
sA = dA * w_r * hz / np.hypot(w_r, hz); sB = dB * w_r * hz / np.hypot(w_r, hz)
fam = np.where(sA < sB, 0, 1)
uj = np.round(2 * u) / 2; vj = np.round(2 * v) / 2
junc_ok = np.mod(uj + vj, 1.0) < 1e-9                 # junctions: (int,int) or (half,half)
dj = np.hypot((u - uj) * w_r, (v - vj) * hz)
interior = (np.minimum(sA, sB) < 0.4) & ~((dj < 1.6) & junc_ok)
et = np.stack([-np.sin(th), np.cos(th), 0 * th], -1); ez = np.array([0, 0, 1.0])
sgn = np.where(fam == 0, 1.0, -1.0)
nvec = (-hz * et + (sgn * w_r)[:, None] * ez) / np.hypot(w_r, hz)[:, None]   # perpendicular to the strut axis
GiT = np.linalg.inv(np.swapaxes(G, -1, -2))
t_strut = float(M["t_strut"])
t_rest = t_strut / np.linalg.norm(np.einsum("tij,tj->ti", GiT, nvec), axis=1)
tw = t_rest[interior]
print(f"strut width in the rest shape ({interior.sum()} strut-interior tets): min {tw.min():.3f} mm, "
      f"1st pct {np.percentile(tw, 1):.3f}, median {np.median(tw):.3f}, max {tw.max():.3f} (target {t_strut})")

# --- self-approach proxy on the surface
surf = np.unique(tri)
tree = cKDTree(Xa[surf])
pairs = np.array(sorted(tree.query_pairs(0.3)))
if len(pairs):
    dt = np.linalg.norm(x[surf[pairs[:, 0]]] - x[surf[pairs[:, 1]]], axis=1)
    n_close = int(np.sum(dt > 1.2))
else:
    n_close = 0
tree0 = cKDTree(x[surf]); pairs0 = tree0.query_pairs(0.3)
print(f"self-approach proxy: {n_close} surface node pairs closer than 0.3 mm in the rest shape that were "
      f"> 1.2 mm apart on the target; inverted tets {int(np.sum(Jr <= 0))}; volume ratio min {Jr.min():.3f} max {Jr.max():.3f}")

# --- bore / outer profiles
bore = np.unique(tri[tag == 1]); outer = np.unique(tri[tag == 2])
B = Xa[bore]
# algebraic circle fit in xy
Am = np.c_[2 * B[:, 0], 2 * B[:, 1], np.ones(len(B))]
sol = np.linalg.lstsq(Am, (B[:, :2] ** 2).sum(1), rcond=None)[0]
cx, cy = sol[0], sol[1]; rfit = math.sqrt(sol[2] + cx ** 2 + cy ** 2)
th_b = np.arctan2(x[bore, 1], x[bore, 0])            # material angle on the target
rb = np.hypot(B[:, 0] - cx, B[:, 1] - cy)
ro_ = np.hypot(Xa[outer, 0] - cx, Xa[outer, 1] - cy); th_o = np.arctan2(x[outer, 1], x[outer, 0])
nbin = 36
def binned(thv, val, zz=None, zsel=None):
    b = (np.mod(thv, 2 * np.pi) / (2 * np.pi) * nbin).astype(int)
    out = np.full(nbin, np.nan)
    for k in range(nbin):
        s = b == k
        if zsel is not None: s &= zsel
        if s.any(): out[k] = val[s].mean()
    return out
centres = (np.arange(nbin) + 0.5) * 360 / nbin
rb_bin = binned(th_b, rb); ro_bin = binned(th_o, ro_)
zb = x[bore, 2]
rb_low = binned(th_b, rb, zsel=zb < H / 3); rb_high = binned(th_b, rb, zsel=zb > 2 * H / 3)
rb_mid = binned(th_b, rb, zsel=(zb >= H / 3) & (zb <= 2 * H / 3))
wall = ro_bin - rb_bin
# tangential pre-twist of the outer surface relative to the bore (angle change, deg)
ang = lambda P: np.arctan2(P[:, 1] - cy, P[:, 0] - cx)
dth_b = np.degrees(np.angle(np.exp(1j * (ang(B) - th_b))))
dth_o = np.degrees(np.angle(np.exp(1j * (ang(Xa[outer]) - th_o))))
twist = binned(th_o, dth_o) - binned(th_b, dth_b)
# Fourier of the bore radius (binned on 72 bins)
nb2 = 72; bb = (np.mod(th_b, 2 * np.pi) / (2 * np.pi) * nb2).astype(int)
rr = np.array([rb[bb == k].mean() for k in range(nb2)]); tt = (np.arange(nb2) + 0.5) * 2 * np.pi / nb2
harm = {n: float(2 * np.abs(np.mean((rr - rr.mean()) * np.exp(-1j * n * tt)))) for n in range(1, 7)}
dev = rb - Rin
print(f"bore best-fit circle: centre ({cx:+.3f}, {cy:+.3f}) mm, radius {rfit:.3f} mm (target {Rin}); "
      f"radial deviation from {Rin}: {dev.min():+.3f} .. {dev.max():+.3f} mm; out-of-round (max-min of binned r) "
      f"{np.nanmax(rb_bin) - np.nanmin(rb_bin):.3f} mm; harmonics {', '.join(f'{k}:{v:.3f}' for k, v in harm.items())}")
print(f"wall thickness vs angle: {np.nanmin(wall):.3f} .. {np.nanmax(wall):.3f} mm (target {Rout - Rin}); "
      f"outer-vs-bore pre-twist {np.nanmin(twist):+.2f} .. {np.nanmax(twist):+.2f} deg")
for k in range(0, nbin, 3):
    print(f"  theta {centres[k]:5.0f}: bore r {rb_bin[k]:.3f} (low {rb_low[k]:.3f} mid {rb_mid[k]:.3f} high {rb_high[k]:.3f})  "
          f"outer r {ro_bin[k]:.3f}  wall {wall[k]:.3f}  twist {twist[k]:+.2f} deg")
height_rest = Xa[:, 2].max() - Xa[:, 2].min()

# --- STL of the rest surface (aligned frame), binary
def write_stl(path, P, F):
    n = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
    n /= np.linalg.norm(n, axis=1)[:, None] + 1e-30
    with open(path, "wb") as fh:
        fh.write(b"liner_anm: ANM rest shape of the rhombic liner (mm)".ljust(80, b" "))
        fh.write(struct.pack("<I", len(F)))
        data = np.zeros(len(F), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
        data["n"] = n; data["v"] = P[F]
        fh.write(data.tobytes())
stl = os.path.join(KIT, "cad", "out", "liner_anm.stl")
write_stl(stl, Xa, tri)
print("wrote", stl, f"({len(tri)} triangles)")
np.savez(os.path.join(HERE, "rest_shape.npz"), Xa=Xa, centres=centres, rb_bin=rb_bin, ro_bin=ro_bin, wall=wall,
         twist=twist, rb_low=rb_low, rb_high=rb_high, rb_mid=rb_mid, bore_fit=np.array([cx, cy, rfit]))
json.dump(dict(rigid_rotation_deg=rot_deg, rigid_translation_mm=t.tolist(),
               shape_change_max_mm=float(d_al.max()), shape_change_rms_mm=float(np.sqrt((d_al ** 2).mean())),
               inverted_tets=int(np.sum(Jr <= 0)), volume_ratio_min=float(Jr.min()), volume_ratio_max=float(Jr.max()),
               self_approach_pairs=n_close,
               strut_width_rest_min_mm=float(tw.min()), strut_width_rest_p1_mm=float(np.percentile(tw, 1)),
               strut_width_rest_median_mm=float(np.median(tw)), strut_width_rest_max_mm=float(tw.max()),
               bore_fit_centre_mm=[float(cx), float(cy)], bore_fit_radius_mm=rfit,
               bore_dev_min_mm=float(dev.min()), bore_dev_max_mm=float(dev.max()),
               bore_out_of_round_binned_mm=float(np.nanmax(rb_bin) - np.nanmin(rb_bin)), bore_harmonics_mm=harm,
               wall_min_mm=float(np.nanmin(wall)), wall_max_mm=float(np.nanmax(wall)),
               twist_min_deg=float(np.nanmin(twist)), twist_max_deg=float(np.nanmax(twist)),
               height_rest_mm=float(height_rest),
               profile=dict(theta_deg=centres.tolist(), bore_r=rb_bin.tolist(), bore_r_low=rb_low.tolist(),
                            bore_r_mid=rb_mid.tolist(), bore_r_high=rb_high.tolist(), outer_r=ro_bin.tolist(),
                            wall=wall.tolist(), twist_deg=twist.tolist()),
               stl=os.path.relpath(stl, KIT)),
          open(os.path.join(HERE, "rest_shape.json"), "w"), indent=1)
