"""Log-spiral cam lobe geometry for cam_fea.py (plain numpy, no FEniCS).

Body frame of one lobe: pivot at the origin, polar angle theta (CCW). The working edge is the log spiral
    r(theta) = r0 * exp(-k theta),  k = tan(alpha),
so the radius grows clockwise. Its outward normal is the radius direction rotated +alpha, so at a contact
with a convex cap the line pivot -> contact makes the angle alpha with the cap radial, for any cap size.
With this hand the lobe drives the cap counter-clockwise (top view), the opening sense of a right-hand
thread, and a counter-clockwise lobe rotation about its pin brings a larger radius into the contact
(it cams in).

Lobe body: the spiral, two straight flanks tangent to a hub circle round the pin, rounded spiral-end
corners, a pin hole, and two lightening windows that leave a band of T_BAND behind the spiral, webs of
W_WEB along both flanks and one radial spoke W_WEB wide at mid-span. All window corners are rounded.
"""
import math

import numpy as np

RO = 32.0          # pivot circle radius, mm
R_PIN = 1.5        # pin hole radius (3 mm pin)
R_HUB = 5.0        # hub radius the flanks are tangent to
T_BAND = 6.0       # material behind the spiral (normal thickness), mm
W_WEB = 4.0        # flank webs and middle spoke width, mm
RHO_IN = 7.0       # windows start at this radius from the pivot (hub wall 5.5 mm)
MARGIN_DEG = 10.0  # spiral extends this far past the contact angles of the smallest / largest cap
FILLET = 1.5       # corner rounding: trim length along each side, mm (fillet radius ~1.5-2 mm)


def D_contact(R, alpha, ro=RO):
    """Pivot-to-contact distance; angle OCP = 180 - alpha."""
    return -R * math.cos(alpha) + math.sqrt(ro * ro - (R * math.sin(alpha)) ** 2)


def _arclen(p):
    return np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]


def _resample(p, ds):
    s = _arclen(p)
    n = max(2, int(math.ceil(s[-1] / ds)) + 1)
    si = np.linspace(0, s[-1], n)
    return np.c_[np.interp(si, s, p[:, 0]), np.interp(si, s, p[:, 1])]


def _trim(p, d, end):
    """Cut arc length d off the start (end=0) or end (end=1) of polyline p."""
    if end == 1:
        return _trim(p[::-1], d, 0)[::-1]
    s = _arclen(p)
    i = np.searchsorted(s, d)
    f = (d - s[i - 1]) / (s[i] - s[i - 1])
    q = p[i - 1] + f * (p[i] - p[i - 1])
    return np.vstack([q, p[i:]])


def round_loop(pieces, d=FILLET, min_turn_deg=12.0):
    """Closed loop of polylines (piece i ends where piece i+1 starts). At every junction where the
    tangent turns by more than min_turn_deg, trim d off both sides and insert a quadratic Bezier
    (control point = the sharp corner). Returns a list of ('curve'|'bezier', points)."""
    pcs = [np.asarray(p, float) for p in pieces]
    n = len(pcs)
    corner = []
    for i in range(n):
        a, b = pcs[i], pcs[(i + 1) % n]
        ta = a[-1] - a[-2]; tb = b[1] - b[0]
        c = np.dot(ta, tb) / np.linalg.norm(ta) / np.linalg.norm(tb)
        corner.append(math.degrees(math.acos(np.clip(c, -1, 1))) > min_turn_deg)
    trimmed = []
    for i in range(n):
        p = pcs[i]
        dd = min(d, 0.3 * _arclen(p)[-1])
        if corner[i - 1]:
            p = _trim(p, dd, 0)
        if corner[i]:
            p = _trim(p, dd, 1)
        trimmed.append(p)
    out = []
    for i in range(n):
        out.append(("curve", trimmed[i]))
        if corner[i]:
            out.append(("bezier", np.array([trimmed[i][-1], pcs[i][-1], trimmed[(i + 1) % n][0]])))
    return out


def bezier_pts(c, n=12):
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 2 * c[0] + 2 * t * (1 - t) * c[1] + t ** 2 * c[2]


def loop_points(loop):
    """Dense closed polygon of a rounded loop (for plotting and checks)."""
    pts = []
    for kind, p in loop:
        pts.append(bezier_pts(p) if kind == "bezier" else p)
    return np.vstack(pts)


class Lobe:
    """One cam lobe designed for caps of radius R_lo..R_hi at camming angle alpha (radians)."""

    def __init__(self, alpha, R_lo=7.5, R_hi=17.5, ro=RO):
        self.alpha, self.k, self.ro = alpha, math.tan(alpha), ro
        self.R_lo, self.R_hi = R_lo, R_hi
        self.r0 = D_contact(R_lo, alpha, ro)                 # r(0): contact on the smallest cap
        self.theta_span = math.log(self.r0 / D_contact(R_hi, alpha, ro)) / self.k
        m = math.radians(MARGIN_DEG)
        self.ta, self.tb = -m, self.theta_span + m
        self._build()

    def r(self, th):
        return self.r0 * np.exp(-self.k * np.asarray(th))

    def S(self, th):
        th = np.asarray(th)
        return np.c_[self.r(th) * np.cos(th), self.r(th) * np.sin(th)]

    def theta_c(self, D):
        return math.log(self.r0 / D) / self.k

    def _build(self):
        k, ta, tb = self.k, self.ta, self.tb
        th = np.linspace(ta, tb, 400)
        spiral = self.S(th)
        Ea, Eb = spiral[0], spiral[-1]
        tTb = tb + math.acos(R_HUB / np.linalg.norm(Eb))
        tTa = ta - math.acos(R_HUB / np.linalg.norm(Ea))
        self.tTa, self.tTb = tTa, tTb
        Tb = R_HUB * np.array([math.cos(tTb), math.sin(tTb)])
        Ta = R_HUB * np.array([math.cos(tTa), math.sin(tTa)])
        hub = R_HUB * np.c_[np.cos(np.linspace(tTb, tTa + 2 * math.pi, 120)),
                            np.sin(np.linspace(tTb, tTa + 2 * math.pi, 120))]
        line_b = _resample(np.array([Eb, Tb]), 0.25)
        line_a = _resample(np.array([Ta, Ea]), 0.25)
        self.outline = round_loop([spiral, line_b, hub, line_a])
        self.spiral_th = (ta, tb)

        # windows
        dflank = R_HUB - W_WEB
        ts = 0.5 * (ta + tb)
        lo_a = lambda rho: tTa + math.acos(dflank / rho)
        hi_b = lambda rho: tTb - math.acos(dflank / rho)
        hi_s = lambda rho: ts - math.asin(0.5 * W_WEB / rho)
        lo_s = lambda rho: ts + math.asin(0.5 * W_WEB / rho)
        rho_out = lambda t: float(self.r(t)) - T_BAND / math.cos(self.alpha)
        self.windows = []
        for lo, hi in [(lo_a, hi_s), (lo_s, hi_b)]:
            w = self._window(lo, hi, rho_out)
            if w is not None:
                self.windows.append(w)

    def _window(self, lo, hi, rho_out):
        def meet(side):
            f = lambda rho: rho - rho_out(side(rho))
            a, b = RHO_IN, float(self.r0) * 1.2
            if f(a) > 0:
                return None
            for _ in range(80):
                c = 0.5 * (a + b)
                a, b = (c, b) if f(c) < 0 else (a, c)
            return 0.5 * (a + b)
        r_lo, r_hi = meet(lo), meet(hi)
        if r_lo is None or r_hi is None or hi(RHO_IN) - lo(RHO_IN) < 0.2:
            return None
        if min(r_lo, r_hi) - RHO_IN < 3 * FILLET:
            return None
        pol = lambda rho, t: np.c_[rho * np.cos(t), rho * np.sin(t)]
        t_in = np.linspace(lo(RHO_IN), hi(RHO_IN), 40)
        inner = pol(np.full_like(t_in, RHO_IN), t_in)
        rr = np.linspace(RHO_IN, r_hi, 40)
        right = pol(rr, np.array([hi(q) for q in rr]))
        t_out = np.linspace(hi(r_hi), lo(r_lo), 80)
        outer = pol(np.array([rho_out(t) for t in t_out]), t_out)
        rr = np.linspace(r_lo, RHO_IN, 40)
        left = pol(rr, np.array([lo(q) for q in rr]))
        return round_loop([inner, right, outer, left])

    # ---- placement on a cap ----
    def pose(self, R, phi_P):
        """Pivot P at polar angle phi_P on the pivot circle; returns dict with the world pose that puts
        the spiral just touching a cap of radius R."""
        a, D = self.alpha, D_contact(R, self.alpha, self.ro)
        P = self.ro * np.array([math.cos(phi_P), math.sin(phi_P)])
        delta = math.atan2(R * math.sin(a), D + R * math.cos(a))
        gamma = phi_P + math.pi - delta
        C = P + D * np.array([math.cos(gamma), math.sin(gamma)])
        thc = self.theta_c(D)
        beta = gamma - thc
        return dict(P=P, C=C, D=D, beta=beta, gamma=gamma, theta_c=thc, phi_P=phi_P)

    def to_world(self, pts, pose):
        c, s = math.cos(pose["beta"]), math.sin(pose["beta"])
        return pts @ np.array([[c, s], [-s, c]]) + pose["P"]

    def world_loops(self, pose):
        """Outline and windows as rounded loops in world coordinates."""
        tw = lambda loop: [(kind, self.to_world(p, pose)) for kind, p in loop]
        return tw(self.outline), [tw(w) for w in self.windows]


def check_pose(lobe, R, n=3, phi0=math.pi / 2):
    """Geometry checks for a ring of n lobes on a cap of radius R."""
    from matplotlib.path import Path
    poses = [lobe.pose(R, phi0 + 2 * math.pi * i / n) for i in range(n)]
    polys = [loop_points(lobe.world_loops(p)[0]) for p in poses]
    pz = poses[0]
    C = pz["C"]
    # contact angle check: angle between C->P and C->O should be 180 - alpha
    v1, v2 = pz["P"] - C, -C
    ang = math.degrees(math.acos(np.dot(v1, v2) / np.linalg.norm(v1) / np.linalg.norm(v2)))
    poly = polys[0]
    dense = _resample(np.vstack([poly, poly[:1]]), 0.05)
    rad = np.hypot(dense[:, 0], dense[:, 1]) - R
    far = np.hypot(*(dense - C).T) > 1.0
    # lobe-lobe overlap: any vertex of lobe 1 inside lobe 0 (and gap between them)
    p0 = Path(polys[0]); p1 = Path(polys[1])
    overlap = bool(p0.contains_points(polys[1]).any() or p1.contains_points(polys[0]).any())
    gap = float(np.min(np.hypot(*(polys[0][:, None, :] - polys[1][None, :, :]).transpose(2, 0, 1))))
    return dict(R=R, D=pz["D"], theta_c_deg=math.degrees(pz["theta_c"]), angle_OCP_deg=ang,
                min_gap_to_cap_away_from_contact=float(rad[far].min()), min_gap_near=float(rad.min()),
                lobes_overlap=overlap, lobe_lobe_gap=gap,
                max_radius=float(np.hypot(poly[:, 0], poly[:, 1]).max()))
