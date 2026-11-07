"""Step 6: figures (run with /usr/bin/python3 after run_anm.py, verify.py, rest_shape.py).

    ../../figures/anm_liner_result.png       target vs naive-deformed vs designed rest (top view)
    ../../figures/anm_liner_convergence.png  ANM steps / residuals (like the reproduction's fig2)
"""
import json, math, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from common import HERE, KIT, load_mesh, capstan, JAW_CONTACT_DEG

FIG = os.path.join(KIT, "figures")
M = load_mesh(); x = M["x"]; tri, tag = M["tri"], M["tag"]
Rin, Rout = float(M["R_in"]), float(M["R_out"])
c = capstan(Rin)
RA = np.load(os.path.join(HERE, "anm_result.npz")); A = json.load(open(os.path.join(HERE, "anm_result.json")))
V = np.load(os.path.join(HERE, "verify.npz"), allow_pickle=True); VJ = json.load(open(os.path.join(HERE, "verify.json")))
RS = np.load(os.path.join(HERE, "rest_shape.npz")); RSJ = json.load(open(os.path.join(HERE, "rest_shape.json")))
X = RA["X"].reshape(-1, 3); Xa = RS["Xa"]; xn = V["xn"].reshape(-1, 3); xs = V["xs"].reshape(-1, 3)
bore = np.unique(tri[tag == 1]); outer = np.unique(tri[tag == 2])

def best_shift(P):
    """translation (xy) that best centres the bore points P on the cap circle (as bore_metrics)."""
    t = np.zeros(2)
    for _ in range(20):
        Q = P[:, :2] - t; rr = np.hypot(Q[:, 0], Q[:, 1])
        dt = np.linalg.lstsq(-Q / rr[:, None], -(rr - Rin), rcond=None)[0]; t += dt
    return t

def magnified(P, Mag, centre=(0, 0)):
    """top view with the radial AND tangential deviation from the target magnified by Mag."""
    Q = P[:, :2] - np.asarray(centre)
    return x[:, :2] + Mag * (Q - x[:, :2])

tn = best_shift(xn[bore])
dn = np.hypot(*(xn[:, :2] - tn - x[:, :2]).T)
dr = np.hypot(*(Xa[:, :2] - x[:, :2]).T)
dev_max = max(dn[bore].max(), dn[outer].max(), dr.max())
MAG = float(max(1, round(3.0 / dev_max)))       # largest deviation drawn as ~3 mm

fig = plt.figure(figsize=(16, 9.4))
gs = fig.add_gridspec(2, 4, height_ratios=[1.0, 1])
tt = np.linspace(0, 2 * np.pi, 400)
th_n = np.arctan2(x[:, 1], x[:, 0])
wrap = (np.mod(th_n - c["ta"], 2 * np.pi) <= c["phi"])

def frame(ax, title):
    ax.plot(Rin * np.cos(tt), Rin * np.sin(tt), color="#444", lw=1.0, ls="--", zorder=5)
    ax.set_aspect("equal"); ax.set_xlim(-13.5, 13.5); ax.set_ylim(-13.5, 13.5); ax.axis("off")
    ax.set_title(title, fontsize=10.5)

ax = fig.add_subplot(gs[0, 0])
ax.scatter(x[outer, 0], x[outer, 1], s=0.3, c="#9aa", rasterized=True)
ax.scatter(x[bore, 0], x[bore, 1], s=0.3, c="#3c78b4", rasterized=True)
ta, tb = c["ta"], c["tb"]
aa = np.linspace(ta, tb, 200); rs = Rout + 1.25
ax.plot(rs * np.cos(aa), rs * np.sin(aa), color="#d1495b", lw=4, alpha=0.7)
ax.text(-12.9, 0, "strap\nT2 = %.0f N (slack, top)\nT1 = %.0f N (tight, bottom)" % (c["T2"], c["T1"]),
        fontsize=7.5, color="#d1495b", ha="left", va="center")
for s_ in (1, -1):
    a0 = math.radians(s_ * JAW_CONTACT_DEG)
    ax.annotate("", xy=(Rout * math.cos(a0), Rout * math.sin(a0)),
                xytext=((Rout + 2.8) * math.cos(a0), (Rout + 2.8) * math.sin(a0)),
                arrowprops=dict(arrowstyle="-|>", color="#00798c", lw=2))
ax.text(12.2, 0, "V-jaw\nflanks", color="#00798c", fontsize=8, ha="center", va="center")
frame(ax, "(a) Target = CAD liner on the 15 mm cap\n(the shape we want under load; dashed = cap)")

ax = fig.add_subplot(gs[0, 1])
P = magnified(xn, MAG, tn)
ax.scatter(P[outer, 0], P[outer, 1], s=0.3, c="#bbb", rasterized=True)
sc = ax.scatter(P[bore, 0], P[bore, 1], s=0.5, c=(np.hypot(xn[bore, 0] - tn[0], xn[bore, 1] - tn[1]) - Rin),
                cmap="coolwarm", vmin=-0.4, vmax=0.4, rasterized=True)
nb = VJ["naive_bore"]["best_fit"]
frame(ax, f"(b) Naive: print the target, load it\nbore gap max {nb['max_gap_mm']:.2f} mm, RMS {nb['rms_gap_mm']:.2f} mm\n"
          f"(deviation x{MAG:g}, best-centred on the cap)")
cb = plt.colorbar(sc, ax=ax, fraction=0.04, pad=0.0); cb.set_label("bore radial gap (mm, + = lifted off)", fontsize=8)

ax = fig.add_subplot(gs[0, 2])
P = magnified(Xa, MAG)
ax.scatter(P[outer, 0], P[outer, 1], s=0.3, c="#9c9", rasterized=True)
sc = ax.scatter(P[bore, 0], P[bore, 1], s=0.5, c=np.hypot(Xa[bore, 0], Xa[bore, 1]) - Rin, cmap="PuOr_r",
                vmin=-0.8, vmax=0.8, rasterized=True)
frame(ax, f"(c) Designed REST shape (ANM): print this\nbore r {Rin + RSJ['bore_dev_min_mm']:.2f}-"
          f"{Rin + RSJ['bore_dev_max_mm']:.2f} mm, wall {RSJ['wall_min_mm']:.2f}-{RSJ['wall_max_mm']:.2f} mm\n(deviation x{MAG:g})")
cb = plt.colorbar(sc, ax=ax, fraction=0.04, pad=0.0); cb.set_label("rest bore radius - 7.5 mm", fontsize=8)

ax = fig.add_subplot(gs[0, 3])
ax.scatter(xs[outer, 0], xs[outer, 1], s=0.3, c="#9c9", rasterized=True)
ax.scatter(xs[bore, 0], xs[bore, 1], s=0.3, c="#3c78b4", rasterized=True)
frame(ax, f"(d) Designed shape (c) under the same load\n(forward PK1 solve): max miss {VJ['forward_err_max_mm']:.0e} mm\n(no magnification needed)")

# --- bottom row: profiles vs angle
thb = np.degrees(np.mod(V["bore_theta"], 2 * np.pi))
gb = V["gap_naive_fit"]; gd = V["gap_designed"]
nbin = 72; bb = (thb / 360 * nbin).astype(int)
cen = (np.arange(nbin) + 0.5) * 360 / nbin
gmax = np.array([gb[bb == k].max() if np.any(bb == k) else np.nan for k in range(nbin)])
gmin = np.array([gb[bb == k].min() if np.any(bb == k) else np.nan for k in range(nbin)])
gmean = np.array([gb[bb == k].mean() if np.any(bb == k) else np.nan for k in range(nbin)])
ax = fig.add_subplot(gs[1, 0:2])
ax.fill_between(cen, gmin, gmax, color="#d1495b", alpha=0.25, label="naive: min-max over height")
ax.plot(cen, gmean, color="#d1495b", lw=1.8, label="naive: mean over height")
gdm = np.array([np.abs(gd[bb == k]).max() if np.any(bb == k) else np.nan for k in range(nbin)])
ax.plot(cen, gdm, color="#2e7d32", lw=1.8, label=f"designed: max |gap| {np.nanmax(gdm):.0e} mm (mesh-on-CAD-circle tolerance)")
ax.axhline(0.05, color="gray", ls=":", lw=1); ax.axhline(0, color="k", lw=0.6)
ax.text(300, 0.065, "lift-off 0.05 mm", fontsize=7.5, color="gray")
for a_ in (math.degrees(c["ta"]), math.degrees(c["tb"])):
    ax.axvline(a_, color="#d1495b", ls="--", lw=0.8)
ax.axvspan(math.degrees(c["ta"]), math.degrees(c["tb"]), color="#d1495b", alpha=0.05)
for s_ in (JAW_CONTACT_DEG, 360 - JAW_CONTACT_DEG):
    ax.axvline(s_, color="#00798c", ls="--", lw=0.8)
ax.text(math.degrees(c["ta"]) + 2, ax.get_ylim()[1] * 0.9 if ax.get_ylim()[1] > 0 else 0.1, "slack end", fontsize=7.5, color="#d1495b")
ax.text(math.degrees(c["tb"]) - 30, ax.get_ylim()[1] * 0.9 if ax.get_ylim()[1] > 0 else 0.1, "tight end", fontsize=7.5, color="#d1495b")
ax.set_xlim(0, 360); ax.set_xlabel("angle around the cap, deg (jaw at 0, strap wrap shaded)")
ax.set_ylabel("bore radial gap to the 15 mm cap (mm)")
ax.set_title("Bore fit under the design load (C01, 0.40 N*m x SF 1.5, mu 0.5)", fontsize=10.5)
ax.legend(fontsize=8, loc="center left", bbox_to_anchor=(0.0, 0.17)); ax.grid(alpha=0.3)

ax = fig.add_subplot(gs[1, 2:4])
th_p = RS["centres"]
ax.plot(th_p, RS["rb_bin"] - Rin, color="#7b3294", lw=1.8, label="rest bore radius - 7.5 (mean over height)")
ax.plot(th_p, RS["rb_low"] - Rin, color="#7b3294", lw=0.8, ls="--", label="  bottom third / top third")
ax.plot(th_p, RS["rb_high"] - Rin, color="#7b3294", lw=0.8, ls="--")
ax.plot(th_p, RS["wall"] - (Rout - Rin), color="#e66101", lw=1.8, label="rest wall thickness - 3.0")
ax2 = ax.twinx()
ax2.plot(th_p, RS["twist"], color="#5e3c99", lw=1.0, alpha=0.5, ls="-.")
ax.plot([], [], color="#5e3c99", lw=1.0, alpha=0.5, ls="-.", label="outer-vs-bore pre-twist (right axis)")
ax2.set_ylabel("outer-vs-bore pre-twist (deg, dash-dot)", fontsize=8.5)
ax.axhline(0, color="k", lw=0.6)
ax.axvspan(math.degrees(c["ta"]), math.degrees(c["tb"]), color="#d1495b", alpha=0.05)
ax.set_xlim(0, 360); ax.set_xlabel("angle (deg, target material angle)"); ax.set_ylabel("mm")
ax.set_title("Designed rest shape, rigidly aligned to the target: what CAD must change", fontsize=10.5)
ax.legend(fontsize=8, loc="lower left"); ax.grid(alpha=0.3)
fig.suptitle("ANM inverse design of the strap-wrench lattice liner (solid TPU 95A, E 26 MPa, nu 0.45; "
             f"{len(M['tets']):,} linear tets).  Top views: deviations from the target magnified x{MAG:g}",
             fontsize=12)
plt.tight_layout(rect=(0, 0, 1, 0.97))
plt.savefig(os.path.join(FIG, "anm_liner_result.png"), dpi=140); plt.close()

# ---------------- convergence
fig, axs = plt.subplots(1, 3, figsize=(17, 4.9))
ax = axs[0]
st = A["steps"]
for i, s in enumerate(st):
    ax.semilogy([i + 0.85], [s["pred_res"]], "o", color="#edae49", ms=9, label="ANM series end point" if i == 0 else None)
    ax.semilogy([i + 1.0], [s["res"]], "s", color="#00798c", ms=9, label="after Newton correction" if i == 0 else None)
pl = A["polish_log"]
ax.semilogy(np.arange(len(pl)) * 0.3 + len(st) + 0.5, pl, "^-", color="#d1495b", ms=8, label="Newton polish at lambda = 1")
ax.axhline(1e-10, color="gray", ls=":", lw=1)
ax.set_xlabel("ANM step"); ax.set_ylabel("relative residual |f_inv(x,X) + g| / |g|")
ax.set_title(f"Inverse solve: {len(st)} ANM step(s), {A['anm_time_s']:.1f} s; final {A['residual_final']:.0e}", fontsize=10)
ax.set_xlim(0, len(st) + 2); ax.legend(fontsize=8); ax.grid(alpha=0.3, which="both")
ax = axs[1]
p = RA["path"]
ax.plot(p[:, 2], p[:, 1], ".-", color="#00798c", ms=4, label="series branch sampled up to its validity radius a_r")
i1 = np.argmin(np.abs(p[:, 1] - 1.0))
Xn = np.linalg.norm(RA["X"] - RA["x"])
ax.plot([Xn], [1.0], "*", color="#d1495b", ms=16, label=f"lambda = 1 (design load): |X - x| = {Xn:.0f} mm")
ax.set_xlabel(f"|X(a) - x|  (Euclidean norm over all {RA['X'].size:,} dofs, mm)"); ax.set_ylabel("load factor lambda(a)")
ax.set_title("Inverse ANM branch (paper Fig. 3 style): one order-20 series\nreaches lambda = 1 inside its validity range", fontsize=10)
ax.legend(fontsize=8, loc="upper left"); ax.grid(alpha=0.3)
ax = axs[2]
items = [("inverse residual\n|f_inv + g|/|g|", A["residual_final"], "#00798c"),
         ("PK1 residual of X\nat target", VJ["pk1_residual_at_target"], "#00798c"),
         ("forward miss\nfrom X (mm)", VJ["forward_err_max_mm"], "#2e7d32"),
         ("control: wrong X\nmiss (mm)", VJ["control_halfway_miss_max_mm"], "#edae49"),
         ("naive: max bore\ngap (mm)", VJ["naive_bore"]["best_fit"]["max_gap_mm"], "#d1495b")]
CC = os.path.join(HERE, "contact_check.json")
if os.path.exists(CC):
    CJ = json.load(open(CC))
    items += [("contact: designed\nmax gap (mm)", max(CJ["designed"]["bore"]["best_fit"]["max_gap_mm"], 1e-16), "#2e7d32"),
              ("contact: naive\nmax gap (mm)", CJ["naive"]["bore"]["best_fit"]["max_gap_mm"], "#d1495b")]
ax.bar(range(len(items)), [max(v, 1e-16) for _, v, _ in items], color=[c_ for _, _, c_ in items])
for i, (_, v, _) in enumerate(items):
    ax.text(i, max(v, 1e-16) * 1.8, f"{v:.0e}" if v < 1e-3 else f"{v:.2f}", ha="center", fontsize=8)
ax.set_yscale("log"); ax.set_xticks(range(len(items))); ax.set_xticklabels([n for n, _, _ in items], fontsize=7, rotation=0)
ax.set_title(f"Verification (forward: {len(VJ['forward_steps'])} ANM step with stick springs, then\nspring-free Newton)", fontsize=10)
ax.grid(alpha=0.3, axis="y", which="both")
plt.tight_layout(); plt.savefig(os.path.join(FIG, "anm_liner_convergence.png"), dpi=140); plt.close()
print("figures written, magnification", MAG)
