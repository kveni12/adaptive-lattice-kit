"""More opener types: three new families, each parametrized and swept, next to the ones we already have.

    python3 design_tool/design_families.py sweep                         # -> data/family_sweep.csv, data/family_options.csv
    ../../fenicsx-sim/env/bin/python design_tool/design_families.py cad  # option CAD -> out/families/*.step|stl + renders

Every family is scored the same way as the cam ring and the squeeze opener: the 11 twist caps in
data/containers.csv, design torque tau_d = 1.5 x opening torque, and 22.2 N as the limit on every hand force
(push, press or squeeze). These are closed-form models, not FEA; each one's assumptions are in its docstring.

Where the grip comes from is what separates the families:
  cam ring       self-tightening: the twist itself wedges the cams in (tan alpha <= mu)     opener_designer.py
  strap clamp    self-tightening: the push pulls a strap around the cap (capstan)            cad/strap_clamp.py
  squeeze jaw    the hand squeezes the whole time it turns (MMC opener)                      squeeze_opener.py
  cone (new)     the hand presses down; a shallow cone turns that into a large side force
  toggle (new)   the hand squeezes once; an over-centre toggle locks the clamp shut, then you turn
  rib socket(new) no friction: teeth mesh with the cap's ribs (ribbed caps only, so lotion doesn't matter)
  rubber pad     baseline: a commercial rubber gripper, the hand pinches the whole time
"""
import csv
import itertools
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
OUT = os.path.join(HERE, "out", "families")

LIMIT_N = 22.2
SF_TORQUE = 1.5
SIGMA_ALLOW = 30.0                 # MPa, printed PLA (same as squeeze_opener.py)
E_PLA = 3000.0                     # MPa
# design friction, the same values the cam designer uses for a TPU face (dry 0.5 = low end of the TPU-on-PP range,
# lotion 0.15); PLA on PP from data/friction_literature.csv (typical)
MU = {("tpu", "dry"): 0.50, ("tpu", "lotion"): 0.15, ("pla", "dry"): 0.25, ("pla", "lotion"): 0.15,
      ("rubber", "dry"): 0.80, ("rubber", "lotion"): 0.20}
CONDITIONS = ("dry", "lotion")
MAX_CONE_H = 70.0                  # mm, tallest cone that still fits under a palm (and fits on a 40 mm tall bottle cap region)


def caps():
    rows = list(csv.DictReader(open(os.path.join(ROOT, "data", "containers.csv"))))
    return [dict(id=r["id"], d=float(r["cap_d_mm"]), h=float(r["cap_h_mm"]), surface=r["surface"],
                 tau=float(r["torque_est_nm"])) for r in rows if r["torque_est_nm"]]


def _row(p, c, cond, **kw):
    why = [k for k, v in kw.pop("checks").items() if not v]
    return dict(family=p["family"], design=p["name"], condition=cond, cap=c["id"], d=c["d"],
                surface=c["surface"], served=not why, why=" ".join(why), **kw)


# ---------------------------------------------------------------------------- cone (press and turn)

def cone(c, p, cond):
    """A TPU-lined cone, half-angle beta from the axis, pressed down over the cap and turned by a T-handle.
    The cap's top rim seats where the cone diameter equals the cap's. The user presses and turns at once, so the
    rim slides around the cone, not along it, and friction acts around the cap: the press only has to balance
    the wall's push-back, F = N sin beta, and the grip holds mu N r. So the press needed is
    F = tau_d sin beta / (mu r). (A straight push with no twist must also beat friction going in,
    F = tau_d (sin beta + mu cos beta) / (mu r), which is over 22 N for every cap: reported as straight_press_N.)
    When tan beta < mu the cone wedges on and stays put (the TPU keeps the preload; assumed, not modelled).
    A cone covering d_lo..d_hi is (d_hi - d_lo) / (2 tan beta) tall, so the range can be split over two cones."""
    step = next((s for s in p["steps"] if s[0] - 0.5 <= c["d"] <= s[1] + 0.5), None)
    mu = MU[("tpu", cond)]
    b = math.radians(p["beta"])
    tau_d, r = SF_TORQUE * c["tau"], c["d"] / 2000
    F = tau_d * math.sin(b) / (mu * r)
    N = F / math.sin(b)
    push = tau_d / (p["L"] / 1000)
    return _row(p, c, cond, press_N=round(F, 1),
                straight_press_N=round(tau_d * (math.sin(b) + mu * math.cos(b)) / (mu * r), 1), push_N=round(push, 1), rim_load_N_per_mm=round(N / (math.pi * c["d"]), 2),
                self_holding=math.tan(b) < mu,
                checks={"fits": step is not None, "press": F <= LIMIT_N, "push": push <= LIMIT_N})


def cone_height(p):
    """Height of the tallest cone in the set (each band is its own cone)."""
    return max((hi - lo) / (2 * math.tan(math.radians(p["beta"]))) for lo, hi in p["steps"])


# ---------------------------------------------------------------------------- toggle-lock clamp

def toggle(c, p, cond):
    """Two TPU-lined V-jaws (half-angle theta), one fixed, one driven by an over-centre toggle (as on a
    bench toggle clamp). A thumbwheel sets the jaw opening for each container once. Closing force P on a
    cylinder in two V-jaws gives 4 contact lines of N = P / (2 sin theta) each, so the grip holds 2 mu P r / sin theta
    and the clamp needs P = tau_d sin theta / (2 mu r). The toggle links sit at angle psi from straight at peak
    load, so the knee needs Q = 2 P tan psi; the lever multiplies the hand force by `ratio`. After it snaps over
    centre the clamp holds P with no hand force, and the user only pushes the twist lever.
    Frame check: the C-frame carries P at the throat depth, bending stress 6 P e / (t h^2)."""
    mu = MU[("tpu", cond)]
    th = math.radians(p["theta"])
    tau_d, r = SF_TORQUE * c["tau"], c["d"] / 2000
    P = tau_d * math.sin(th) / (2 * mu * r)
    squeeze = 2 * P * math.tan(math.radians(p["psi"])) / p["ratio"]
    push = tau_d / (p["L"] / 1000)
    e = c["d"] / 2 + 12.0                                                  # throat: cap centre to frame web, mm
    sigma = 6 * P * e / (p["t"] * p["web"] ** 2)
    return _row(p, c, cond, clamp_N=round(P, 1), squeeze_N=round(squeeze, 1), push_N=round(push, 1),
                frame_MPa=round(sigma, 1),
                checks={"squeeze": squeeze <= LIMIT_N, "push": push <= LIMIT_N, "stress": sigma <= SIGMA_ALLOW})


# ---------------------------------------------------------------------------- rib socket

def rib_socket(c, p, cond):
    """A stepped PLA socket with internal teeth that mesh with the cap's axial ribs; one step per ribbed cap
    size. Torque goes through the rib flanks (flank angle beta_f from the radius, 30 deg assumed as in
    lobe_face_study.py), so it needs no grip force. The flanks push the socket outward with a total radial force
    F_r = (tau_d / r) tan(beta_f - atan mu); the wall grows u = sigma_hoop r / E. The teeth ratchet off if u
    reaches half the rib height (0.4 mm ribs assumed: measure them). Smooth caps have nothing to mesh with."""
    if c["surface"] != "ribbed":
        return _row(p, c, cond, push_N=None, hoop_MPa=None, growth_mm=None, checks={"ribbed": False})
    mu = MU[("pla", cond)]
    tau_d, r = SF_TORQUE * c["tau"], c["d"] / 2
    h = min(c["h"], p["h"])
    Fr = (tau_d * 1000 / r) * math.tan(max(math.radians(p["beta_f"]) - math.atan(mu), 0.0))
    sigma = Fr / (2 * math.pi * h * p["t"])                      # hoop stress = p r / t with p = Fr / (2 pi r h)
    u = sigma * r / E_PLA
    push = tau_d / (p["L"] / 1000)
    return _row(p, c, cond, push_N=round(push, 1), hoop_MPa=round(sigma, 2), growth_mm=round(u, 4),
                checks={"push": push <= LIMIT_N, "stress": sigma <= SIGMA_ALLOW, "ratchets": u < p["rib_h"] / 2})


# ---------------------------------------------------------------------------- baseline: rubber pad

def rubber_pad(c, p, cond):
    """Commercial rubber gripper: the hand pinches the cap through the pad on two sides and turns. Grip holds
    mu F d (two contacts at radius r), so the pinch needed is tau_d / (mu d), held the whole turn."""
    mu = MU[("rubber", cond)]
    F = SF_TORQUE * c["tau"] / (mu * c["d"] / 1000)
    return _row(p, c, cond, pinch_N=round(F, 1), checks={"pinch": F <= LIMIT_N})


# ---------------------------------------------------------------------------- the design spaces

def designs():
    out = []
    ALL = (14.5, 35.5)
    steps = {1: [ALL], 2: [(14.5, 24.5), (24.5, 35.5)], 3: [(14.5, 20.5), (20.5, 28.5), (28.5, 35.5)]}
    for beta, (k, st), L in itertools.product((3, 5, 8, 10, 15, 20), steps.items(), (40, 60, 80)):
        out.append(dict(family="cone", fn=cone, name=f"cone_b{beta}_x{k}_L{L}", beta=beta, steps=st, L=L,
                        n_cones=k))
    # psi below ~10 deg is too close to dead centre: P = k delta and delta changes as (1 - cos psi), so the clamp
    # force would hinge on a fraction of a millimetre of jaw setting
    for theta, psi, ratio, L in itertools.product((30, 45, 60), (10, 15, 20), (3, 5), (60, 80)):
        out.append(dict(family="toggle", fn=toggle, name=f"toggle_v{theta}_p{psi}_r{ratio}_L{L}", theta=theta, psi=psi,
                        ratio=ratio, L=L, t=10.0, web=20.0))
    for t, beta_f, L in itertools.product((1.5, 2.5, 4.0), (30, 45), (60, 80)):
        out.append(dict(family="rib_socket", fn=rib_socket, name=f"socket_t{t}_f{beta_f}_L{L}", t=t, beta_f=beta_f,
                        L=L, h=10.0, rib_h=0.4))
    out.append(dict(family="rubber_pad", fn=rubber_pad, name="rubber_pad"))
    return out


def size_mm(p):
    """Rough overall size for ranking options of equal coverage: the smaller to carry, the better."""
    if p["family"] == "cone":
        return 2 * p["L"] + cone_height(p) + 30 * (p["n_cones"] - 1)
    if p["family"] in ("toggle", "rib_socket"):
        return p["L"] + 40.0
    return 0.0


def evaluate(p, cs):
    return [p["fn"](c, p, cond) for cond in CONDITIONS for c in cs]


def summarize(p, rows):
    s = dict(family=p["family"], design=p["name"])
    for cond in CONDITIONS:
        ok = [r for r in rows if r["condition"] == cond and r["served"]]
        s[f"{cond}_served"] = len(ok)
        s[f"{cond}_caps"] = " ".join(r["cap"] for r in ok)
    force_keys = ("press_N", "squeeze_N", "pinch_N", "push_N")
    for cond in CONDITIONS:
        f = [max(r[k] for k in force_keys if r.get(k) is not None) for r in rows if r["condition"] == cond and r["served"]]
        s[f"{cond}_max_hand_force_N"] = max(f) if f else None
    if p["family"] == "cone":
        s["height_mm"] = round(cone_height(p), 1)
        s["fits_hand"] = cone_height(p) <= MAX_CONE_H
    face = {"cone": "tpu", "toggle": "tpu", "rubber_pad": "rubber"}.get(p["family"])
    if face:                                       # friction-driven forces scale as 1 / mu: the mu at which the
        f = [max(r.get(k) or 0 for k in ("press_N", "squeeze_N", "pinch_N"))      # worst cap hits 22.2 N
             for r in rows if r["condition"] == "lotion"]
        s["mu_needed_all_caps"] = round(MU[(face, "lotion")] * max(f) / LIMIT_N, 3)
    s["size_mm"] = round(size_mm(p), 1)
    s["params"] = " ".join(f"{k}={v}" for k, v in p.items() if k not in ("family", "fn", "name", "steps"))
    return s


def pick_options(summ):
    """Per family: best lotion coverage, then best dry; ties go to the smaller tool, then the lower peak force.
    Plus the smallest design that still serves every cap dry, if it is a different one."""
    opts = []
    for fam in dict.fromkeys(s["family"] for s in summ):
        fs = [s for s in summ if s["family"] == fam and s.get("fits_hand", True)]
        key = lambda s: (-s["lotion_served"], -s["dry_served"], s.get("mu_needed_all_caps") or 0, s["size_mm"])
        best = min(fs, key=key)
        opts.append(dict(best, option="best overall"))
        top_dry = max(s["dry_served"] for s in fs)
        small = min((s for s in fs if s["dry_served"] == top_dry),
                    key=lambda s: (s["size_mm"], -s["lotion_served"]))
        if small["design"] != best["design"]:
            opts.append(dict(small, option="smallest at full dry coverage" if small["size_mm"] < best["size_mm"]
                             else "runner-up"))
    return opts


def write(path, rows):
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)


def cmd_sweep():
    cs = caps()
    summ, per_cap = [], []
    for p in designs():
        rows = evaluate(p, cs)
        summ.append(summarize(p, rows))
        per_cap += rows
    opts = pick_options(summ)
    names = {o["design"] for o in opts}
    write(os.path.join(ROOT, "data", "family_sweep.csv"), summ)
    write(os.path.join(ROOT, "data", "family_options.csv"), opts)
    write(os.path.join(ROOT, "data", "family_option_caps.csv"), [r for r in per_cap if r["design"] in names])
    print(f"{len(summ)} designs swept")
    for o in opts:
        print(f"{o['family']:11s} {o['option']:30s} {o['design']:28s} dry {o['dry_served']:2d}/11  "
              f"lotion {o['lotion_served']:2d}/11  peak hand force dry {o['dry_max_hand_force_N']} N")


# ---------------------------------------------------------------------------- CAD for the options

def cad_cone(p, wall=3.0, liner=2.0, top=4.0):
    """One cone per diameter band: PLA shell with a T-handle on top and a TPU liner (separate print).
    Mouth (largest diameter) at z = 0, used facing down onto the cap. The cones are laid out side by side."""
    import cadquery as cq
    tb = math.tan(math.radians(p["beta"]))
    parts, x0 = [], 0.0
    for i, (lo, hi) in enumerate(sorted(p["steps"])):
        Hc = (hi - lo) / (2 * tb)
        Ro = hi / 2 + liner + wall
        lin = (cq.Workplane("XZ").polyline([(hi / 2, 0), (hi / 2 + liner, 0), (lo / 2 + liner, Hc), (lo / 2, Hc)])
               .close().revolve(360, (0, 0, 0), (0, 1, 0)))
        shell = (cq.Workplane("XZ").polyline([(hi / 2 + liner, 0), (Ro, 0), (Ro, Hc + top), (0, Hc + top), (0, Hc),
                                              (lo / 2 + liner, Hc)]).close().revolve(360, (0, 0, 0), (0, 1, 0)))
        bar = (cq.Workplane("XY").workplane(offset=Hc + top).slot2D(2 * p["L"], 22).extrude(10))
        shell = shell.union(bar)
        x0 += 0 if i == 0 else 2 * p["L"] * 0.0 + 70
        parts += [(f"cone{i + 1}_shell", shell.translate((0, x0, 0)), "#E9A23B"),
                  (f"cone{i + 1}_liner", lin.translate((0, x0, 0)), "#8CC7A1")]
    return parts


def _bar(A, B, w, z0, h):
    import cadquery as cq
    ang = math.degrees(math.atan2(B[1] - A[1], B[0] - A[0]))
    return (cq.Workplane("XY").workplane(offset=z0).rect(math.dist(A, B) + w, w).extrude(h).edges("|Z").fillet(w / 2 - 0.01)
            .rotate((0, 0, 0), (0, 0, 1), ang).translate(((A[0] + B[0]) / 2, (A[1] + B[1]) / 2, 0)))


def cad_toggle(p, t=10.0, cap_d=28.0, link_l=30.0, link_t=4.0):
    """Toggle-lock clamp in its use pose around a cap_d cap, clamped (toggle psi past straight).

    The frame is the exact outline checked in toggle_fea.py (fixed V-jaw with apex relief, C-back, rail with
    gussets, ground post, twist lever), extruded t. The rest is built to fit it:
      moving jaw  the same V (apex relief included) on a sliding block whose top tab runs under the rail
      pads        2 mm TPU strips on all four flanks (separate prints, glued)
      spindle     M6 threaded rod from the moving jaw to the link block; the thumbwheel on it sets the jaw
                  opening for each container (about 40 mm of travel covers 15-35 mm caps)
      links       two links from the link block to the ground pin, knee psi below the axis, with the closing
                  lever on the knee (lever arm = ratio x link length)
    Pins are 4 mm steel (drawn as cylinders)."""
    import cadquery as cq
    import toggle_fea as tf
    th = math.radians(p["theta"])
    ps = math.radians(p["psi"])
    R = cap_d / 2 + tf.PAD
    xc = R / math.sin(th)
    frame = cq.Workplane("XY").add(cq.Solid.extrudeLinear(tf.frame_face(th), cq.Vector(0, 0, t)))

    # moving jaw: mirror of the fixed V about the cap centre, apex at 2 xc
    ax = 2 * xc
    k = (tf.JAW_W / 2) / math.tan(th)
    back = ax + 10.0
    mj = (cq.Workplane("XY").polyline([(ax, 0), (ax - k, tf.JAW_W / 2), (back, tf.JAW_W / 2), (back, -tf.JAW_W / 2),
                                       (ax - k, -tf.JAW_W / 2)]).close().extrude(t))
    mj = mj.union(cq.Workplane("XY").center(ax - 4, (tf.JAW_W / 2 + tf.RAIL[0]) / 2 - 0.25)
                  .rect(12, tf.RAIL[0] - tf.JAW_W / 2 - 0.5).extrude(t))                  # guide tab under the rail
    mj = mj.edges("|Z").fillet(1.0)
    mj = mj.cut(cq.Workplane("XY").center(ax, 0).circle(tf.APEX_RELIEF).extrude(t))
    mj = mj.cut(cq.Workplane("YZ").workplane(offset=back - 12).center(0, t / 2).circle(2.5).extrude(12))  # M6 tap drill

    # TPU pads on the four flanks (flank at angle theta from the clamp axis, 2 mm thick toward the cap)
    pads = None
    for apex, sx in ((0.0, 1), (ax, -1)):
        for sy in (1, -1):
            d0 = tf.APEX_RELIEF + 1.0
            d1 = (tf.JAW_W / 2) / math.sin(th) - 1.0
            u = (sx * math.cos(th), sy * math.sin(th))                  # along the flank, away from the apex
            A = (apex + u[0] * d0, u[1] * d0)
            n = (-u[1], u[0])                                           # flank normal, turned toward the cap
            if n[0] * (xc - A[0]) + n[1] * (0 - A[1]) < 0:
                n = (u[1], -u[0])
            B = (apex + u[0] * d1, u[1] * d1)
            pts = [A, B, (B[0] + n[0] * tf.PAD, B[1] + n[1] * tf.PAD), (A[0] + n[0] * tf.PAD, A[1] + n[1] * tf.PAD)]
            pad = cq.Workplane("XY").polyline(pts).close().extrude(t)
            pads = pad if pads is None else pads.union(pad)

    # toggle: ground pin in the post, knee psi below the axis, link block on the spindle
    gx, gy, pr = tf.PIN
    knee = (gx - link_l * math.cos(ps), gy - link_l * math.sin(ps))
    lb = (gx - 2 * link_l * math.cos(ps), gy)
    links = _bar((gx, gy), knee, 8, t, link_t).union(_bar(knee, lb, 8, t + link_t, link_t))
    handle = _bar(knee, (knee[0] + 0.35 * p["ratio"] * link_l, knee[1] - p["ratio"] * link_l), 12, t + 2 * link_t, 5)
    block = cq.Workplane("XY").center(lb[0], lb[1]).rect(12, 14).extrude(t).edges("|Z").fillet(2)
    block = block.cut(cq.Workplane("XY").center(*lb).circle(pr).extrude(t))
    spindle = cq.Workplane("YZ").workplane(offset=back - 12).center(0, t / 2).circle(3).extrude(lb[0] - 6 - back + 12)
    wx = (back + lb[0] - 6) / 2
    wheel = cq.Workplane("YZ").workplane(offset=wx - 3).center(0, t / 2).polygon(24, 26).extrude(6)
    wheel = wheel.edges("|X").fillet(0.6)
    pins = None
    for x, y in ((gx, gy), knee, lb):
        c = cq.Workplane("XY").workplane(offset=-2).center(x, y).circle(pr).extrude(t + 3 * link_t + 4)
        pins = c if pins is None else pins.union(c)
    cap = cq.Workplane("XY").workplane(offset=-6).center(xc, 0).circle(cap_d / 2).extrude(t + 12)
    return [("frame", frame, "#E9A23B"), ("moving jaw", mj, "#F2C27B"), ("pads", pads, "#8CC7A1"),
            ("link block", block, "#F2C27B"), ("links", links.union(handle), "#2F6FA8"),
            ("thumbwheel", wheel, "#2F6FA8"), ("spindle", spindle, "#6B7280"), ("pins", pins, "#6B7280"),
            ("cap", cap, "#D3D6DB")]


def cad_socket(p, ribbed=(35.0, 28.0, 22.0, 15.0), n_teeth_per_mm=1 / 1.2):
    """Stepped rib socket: one toothed step per ribbed cap size (largest at the mouth), with a lever arm."""
    import cadquery as cq
    z, body = 0.0, None
    outer = ribbed[0] / 2 + p["t"] + 1.0
    for d in ribbed:
        h = p["h"]
        step = cq.Workplane("XY").workplane(offset=z).circle(outer).circle(d / 2 + 0.2).extrude(h)
        n = int(math.pi * d * n_teeth_per_mm)
        tooth = (cq.Workplane("XY").workplane(offset=z)
                 .polyline([(d / 2 + 0.25, -0.5), (d / 2 - 0.35, 0), (d / 2 + 0.25, 0.5)]).close().extrude(h))
        for k in range(n):
            step = step.union(tooth.rotate((0, 0, 0), (0, 0, 1), 360 * k / n))
        body = step if body is None else body.union(step)
        z += h
    body = body.union(cq.Workplane("XY").workplane(offset=z).circle(outer).extrude(3))
    arm = (cq.Workplane("XY").workplane(offset=z - 8).center(p["L"] / 2, 0).rect(p["L"], 16).extrude(11)
           .edges("|Z").fillet(6))
    body = body.union(arm.cut(cq.Workplane("XY").circle(ribbed[-1] / 2 + 0.2).extrude(z + 5)))
    return [("socket", body, "#E9A23B")]


CAD = {"cone": cad_cone, "toggle": cad_toggle, "rib_socket": cad_socket}


def cmd_cad():
    import cadquery as cq
    sys.path.insert(0, os.path.join(ROOT, "cad"))
    import slide_renders as sr
    os.makedirs(OUT, exist_ok=True)
    byname = {p["name"]: p for p in designs()}
    opts = list(csv.DictReader(open(os.path.join(ROOT, "data", "family_options.csv"))))
    done = set()
    for o in opts:
        if o["family"] not in CAD or o["family"] in done:
            continue
        done.add(o["family"])                                        # one CAD model per family: its best option
        p = byname[o["design"]]
        parts = CAD[p["family"]](p)
        for nm, w, _ in parts:
            if nm in ("cap", "pins", "spindle"):
                continue
            f = os.path.join(OUT, f"{p['name']}_{nm.replace(' ', '_')}")
            cq.exporters.export(w, f + ".step")
            cq.exporters.export(w, f + ".stl")
        view = {"cone": dict(elev=-30, half_mm=110), "rib_socket": dict(elev=-40, half_mm=70),
                "toggle": dict(elev=40, half_mm=150)}[p["family"]]          # cone and socket seen from below
        info = sr.render([(w, col) for _, w, col in parts], f"family_{p['family']}", **view)
        print(p["name"], info)


if __name__ == "__main__":
    {"sweep": cmd_sweep, "cad": cmd_cad}[sys.argv[1]]()
