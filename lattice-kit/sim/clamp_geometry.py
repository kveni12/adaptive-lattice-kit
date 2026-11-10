"""Jaw and strap path shared by the CAD and the sizing scripts.

Plain Python 3. No CadQuery. Defaults match cad/strap_clamp.ClampParams.
cad/strap_clamp.plan() and sim/clamp_calcs.wrap() both call this, so a jaw
change cannot leave a second wrap table behind.
"""
import math

REF_CAP_D = 20.0
CAP_MIN, CAP_MAX = 15.0, 35.0
LINER_WALL = 3.0
BETA_DEG = 55.0
FLANK_LEN = 18.0
STRAP_T = 2.5
STRAP_W = 15.0
HANDLE_T = 21.0
HEAD_BACK = 3.0
BAR = 5.0
BEAM_W = 16.0
PEG_S = 5.0
PEG_W = 2.2
HOLE_PITCH = 4.0
L_HANDLE = 70.0
CHECK_CAPS = [15, 18, 20, 22, 24, 28, 30, 32, 35]


def _a(p, name, default):
    return default if p is None else getattr(p, name, default)


def tangent_angle(P, c, rho, which):
    """Angle (about c) of the tangent from external point P. which=+1 CCW, -1 CW."""
    dx, dy = P[0] - c[0], P[1] - c[1]
    d = math.hypot(dx, dy)
    if d <= rho:
        return math.atan2(dy, dx), 0.0
    return math.atan2(dy, dx) + which * math.acos(rho / d), math.sqrt(d * d - rho * rho)


def jaw_frame(p=None):
    """Layout scalars for a ClampParams-like object. Missing fields use the CAD defaults."""
    liner = _a(p, "liner_wall", LINER_WALL)
    st = _a(p, "strap_t", STRAP_T)
    beta = _a(p, "beta_deg", BETA_DEG)
    flank = _a(p, "flank_len", FLANK_LEN)
    ref = _a(p, "ref_cap_d", REF_CAP_D)
    handle_t = _a(p, "handle_t", HANDLE_T)
    strap_w = _a(p, "strap_w", STRAP_W)
    head_back = _a(p, "head_back", HEAD_BACK)
    bar = _a(p, "bar", BAR)
    beam_w = _a(p, "beam_w", BEAM_W)
    peg_s = _a(p, "peg_s", PEG_S)
    hole_pitch = _a(p, "hole_pitch", HOLE_PITCH)

    b = math.radians(beta)
    r_eff = lambda d, liner=liner, st=st: d / 2 + liner + st / 2
    x_apex = r_eff(ref) / math.sin(b)
    x_tip = x_apex - flank * math.cos(b)
    y_tip = flank * math.sin(b)
    zs0 = (handle_t - strap_w) / 2
    y_slot = -st / 2
    x_bar = x_apex + 4.0
    y_top = y_tip + head_back
    x_head_end = x_bar + bar + 3.0
    x_beam = x_head_end + 5.0
    J0 = (x_tip, -y_tip)
    F1 = (x_beam, -beam_w / 2)
    face_len = math.dist(J0, F1)
    face_dir = ((F1[0] - J0[0]) / face_len, (F1[1] - J0[1]) / face_len)
    pegs_s = [peg_s, peg_s + 2 * hole_pitch]
    tunnel_x = x_beam + 3.0
    return dict(
        b=b, st=st, liner=liner, r_eff=r_eff, x_apex=x_apex, x_tip=x_tip, y_tip=y_tip,
        zs0=zs0, y_slot=y_slot, x_bar=x_bar, y_top=y_top, x_head_end=x_head_end,
        x_beam=x_beam, face_J=J0, face_dir=face_dir, face_len=face_len,
        pegs_s=pegs_s, tunnel_x=tunnel_x,
    )


def cap_path(cap_d, p=None, geo=None):
    """Strap length (mm), wrap (deg), take-up rates (mm/rad) about +Y and -Y, and the contacts.

    rates[0] is the +Y pivot. A positive rate means that pivot tightens the strap.
    """
    geo = geo or jaw_frame(p)
    b, st, liner = geo["b"], geo["st"], geo["liner"]
    r_eff, x_apex, x_tip, y_tip, x_bar = geo["r_eff"], geo["x_apex"], geo["x_tip"], geo["y_tip"], geo["x_bar"]
    R = cap_d / 2 + liner
    c = (x_apex - r_eff(cap_d) / math.sin(b), 0.0)
    rho = R + st / 2
    A = (x_apex, 0.0)
    J = (x_tip, -y_tip - st / 2)
    phA, lA = tangent_angle(A, c, rho, +1)
    phB, lB = tangent_angle(J, c, rho, -1)
    wrap = (phB - phA) % (2 * math.pi)
    seg = [x_bar - x_apex, lA, rho * wrap, lB, geo["pegs_s"][0]]
    uA = (math.sin(phA), -math.cos(phA))
    uJ = (-math.sin(phB), math.cos(phB))
    rates = []
    contacts = []
    for sgn in (+1, -1):
        dc = r_eff(cap_d) / math.tan(b)
        P = (x_apex - dc * math.cos(b), sgn * dc * math.sin(b))
        contacts.append(P)
        vel = lambda Q, P=P: (-(Q[1] - P[1]), Q[0] - P[0])
        rates.append(sum(u[0] * v[0] + u[1] * v[1] for u, v in ((uA, vel(A)), (uJ, vel(J)))))
    return sum(seg), math.degrees(wrap), rates, c, contacts[0], contacts[1]


def separates(pivot, other, centre):
    """True if a counter-clockwise turn about `pivot` moves `other` off the cap."""
    rx, ry = other[0] - pivot[0], other[1] - pivot[1]
    vx, vy = -ry, rx
    nx, ny = other[0] - centre[0], other[1] - centre[1]
    return vx * nx + vy * ny > 0
