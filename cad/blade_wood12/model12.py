"""Doc 43: detailed 3D model of the Ø12 m carved Douglas fir + carbon strip blade (doc 42 hybrid build).

Run:  python3 model12.py        (~2-4 min; writes out/*.step, out/*.stl, out/mesh12.json, out/parts12.json)

Input: analysis/timber_size/results/blade12_hybrid.json (geom12.py): chord, t/c, twist, wall, carbon per station.

Frame (blade local): Z = span, root face at Z = 600 mm (hub radius), tip at Z = 6000 mm.
X = chordwise, pitch axis at X = 0 (30 % chord on the aerofoil, root circle centred on it), leading edge towards -X.
Y = thickness, suction side +Y (upwind). Twist is applied about Z. All dimensions in mm.

Parts
  W1 upper half-blank   carved glued Douglas fir lamellae (suction side), hollowed
  W2 lower half-blank   same, pressure side; the two halves meet on the chord line (glue line G1)
  C1/C2 carbon strips   pultruded carbon, 0.25 c wide on the spar zone, one per face, in routed pockets
  S1 studs              22 x M20 8.8 (stainless A4-80 alternative) glued-in, 400 mm embedded, PCD 360
  B1 root bulkhead      GRP plate closing the root bore, cable gland
  L1 tip receptor       stainless block + 2 receptor discs at r = 5.75 m;  L2 down conductor 50 mm2 Cu to the root
  P1 balance chamber    lead shot cartridge at 0.70 R behind a sealed hatch on the pressure side
  E1 LEP                PU leading-edge protection shell on the outer 50 % (0.8 mm, both sides to 8 % chord)
The 2 x 300 g/m2 glass sheath (1.1 mm) and the topcoat are the outer skin of W1/W2 (not modelled as a solid).
"""
from __future__ import annotations
import json, math
from pathlib import Path
import numpy as np
import cadquery as cq

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"; OUT.mkdir(exist_ok=True)
G = json.loads((HERE.parents[1] / "analysis" / "timber_size" / "results" / "blade12_hybrid.json").read_text())
ST = {k: np.array(v, dtype=float) for k, v in G["stations"].items()}
R_ROOT, R_TIP = 600.0, 6000.0
SR = ST["r"] * 1000
N = 61                       # points per surface (upper / lower)
CAMBER = 0.03                # NACA 4-digit style camber of the outboard aerofoils (DU/NACA 63-4xx class)
TE_T = 3.0                   # blunt trailing edge thickness [mm]
D_ROOT = 414.0               # root cylinder Ø (doc 42 scaled M8 root)
PCD, N_STUD, D_STUD, D_HOLE, L_EMB, L_OUT = 360.0, 22, 20.0, 24.0, 400.0, 70.0
R_CAV_END = 5550.0           # cavity stops; solid tip zone carries the receptor block
B_CF = 0.25                  # strip width / chord, centred on the pitch axis (0.175-0.425 c)


def at(key, r):
    return float(np.interp(r, SR, ST[key]))


def chord(r):
    return D_ROOT if r <= R_ROOT + 1 else at("chord", r) * 1000


def twist(r):
    return at("twist_deg", r)


def tc(r):
    return 1.0 if r <= R_ROOT + 1 else at("t_over_c", r)


def surf(c, t, xs):
    """Upper and lower surface (x from LE = 0 .. c, y) at chordwise stations xs (0..1), aerofoil blended to a circle."""
    tt = min(t, 0.30)
    yt = 5 * tt * (0.2969 * np.sqrt(xs) - 0.1260 * xs - 0.3516 * xs ** 2 + 0.2843 * xs ** 3 - 0.1015 * xs ** 4) * c
    yt = np.maximum(yt, TE_T / 2 * xs ** 8)
    p = 0.4
    cam = CAMBER * (1 - np.clip((t - 0.25) / 0.20, 0, 1))
    yc = np.where(xs < p, cam / p ** 2 * (2 * p * xs - xs ** 2), cam / (1 - p) ** 2 * ((1 - 2 * p) + 2 * p * xs - xs ** 2)) * c
    xu, yu, xl, yl = xs * c, yc + yt, xs * c, yc - yt
    x_ref = 0.30 * c
    if t > 0.30:
        w = (t - 0.30) / 0.70
        ang = math.pi * (1 - xs)                     # LE (xs=0) -> angle pi, TE -> 0
        xcir, ycir = 0.5 * c * np.cos(ang) + 0.5 * c, 0.5 * c * np.sin(ang)
        xu, yu = (1 - w) * xu + w * xcir, (1 - w) * yu + w * ycir
        xl, yl = (1 - w) * xl + w * xcir, (1 - w) * yl - w * ycir
        x_ref = (0.30 + 0.20 * w) * c
    gap = yu[-1] - yl[-1]
    if xs[-1] > 0.999 and gap < TE_T:                # keep a 3 mm blunt TE everywhere (also on the root circle)
        d = (TE_T - gap) / 2
        yu = yu + d * xs ** 30; yl = yl - d * xs ** 30
    return (xu - x_ref, yu), (xl - x_ref, yl)


XS = 0.5 * (1 - np.cos(np.linspace(0, math.pi, N)))


def to3d(x, y, r, th):
    a = math.radians(th)
    # leading edge towards -X; rotate about Z by the twist (nose up into the wind = towards +Y)
    X = x * math.cos(a) - y * math.sin(a)
    Y = x * math.sin(a) + y * math.cos(a)
    return [cq.Vector(float(px), float(py), r) for px, py in zip(X, Y)]


def half_wire(r, which):
    """Half-blank section: aerofoil surface + the glue line (straight chord line from the LE to the middle of the
    blunt TE) + the TE half-face. Upper: LE -> TEu -> TEmid -> LE; lower: TEl -> LE -> TEmid -> TEl."""
    c, t = chord(r), tc(r)
    (xu, yu), (xl, yl) = surf(c, t, XS)
    te = to3d(np.array([xu[-1]]), np.array([0.5 * (yu[-1] + yl[-1])]), r, twist(r))[0]
    if which == "U":
        pts = to3d(xu, yu, r, twist(r))
    else:
        pts = to3d(xl[::-1], yl[::-1], r, twist(r))
    if which == "U":
        E = [cq.Edge.makeSpline(pts), cq.Edge.makeLine(pts[-1], te), cq.Edge.makeLine(te, pts[0])]
    else:
        E = [cq.Edge.makeSpline(pts), cq.Edge.makeLine(pts[-1], te), cq.Edge.makeLine(te, pts[0])]
    return cq.Wire.assembleEdges(E)


def full_wire(r, c=None, t=None, shift=0.0, inflate=0.0):
    c = chord(r) if c is None else c
    t = tc(r) if t is None else t
    (xu, yu), (xl, yl) = surf(c, t, XS)
    x = np.r_[xu[::-1], xl[1:]] + shift
    y = np.r_[yu[::-1], yl[1:]]
    if inflate:
        cx, cy = x.mean(), y.mean()
        x, y = x, y
    pts = to3d(x, y, r, twist(r))
    return cq.Wire.assembleEdges([cq.Edge.makeSpline(pts + [pts[0]])])


def cavity_inner(r):
    """Inner outline (x, y arrays, upper and lower, LE..TE) of the hollow at radius r, in the blade frame (before twist)."""
    c, t = chord(r), tc(r)
    if r < 1006:                                     # root bore Ø234 (90 mm root block wall) on the pitch axis
        ci, tci = D_ROOT - 180.0, 1.0
        (a, b), (cc, d) = surf(ci, tci, XS)
        return (a, b), (cc, d)
    ci, tci, sh = cavity_params(r)
    if r >= R_CAV_END:
        ci, tci, sh = ci * 0.25, tci, sh + 0.30 * ci   # closed end: cavity shrinks to a small pocket
    x_ref_o = 0.30 * c if t <= 0.30 else (0.30 + 0.20 * (t - 0.30) / 0.70) * c
    x_ref_i = 0.30 * ci if tci <= 0.30 else (0.30 + 0.20 * (tci - 0.30) / 0.70) * ci
    (a, b), (cc, d) = surf(ci, tci, XS)
    s_ = sh - x_ref_o + x_ref_i
    return (a + s_, b), (cc + s_, d)


def half_wire_hollow(r, which):
    """Hollow half-blank section, one closed wire: outer surface, TE half-face, glue line to the cavity, cavity surface,
    glue line back to the LE. Same 6-edge structure at every station, so the loft needs no boolean."""
    c, t = chord(r), tc(r)
    (xu, yu), (xl, yl) = surf(c, t, XS)
    (iu, ju), (il, jl) = cavity_inner(r)
    th = twist(r)
    ym_o = 0.5 * (yu[-1] + yl[-1]); ym_i = 0.5 * (ju[-1] + jl[-1])
    if which == "U":
        out = to3d(xu, yu, r, th); inn = to3d(iu[::-1], ju[::-1], r, th)
    else:
        out = to3d(xl, yl, r, th); inn = to3d(il[::-1], jl[::-1], r, th)
    te_o = to3d(np.array([xu[-1]]), np.array([ym_o]), r, th)[0]
    te_i = to3d(np.array([iu[-1]]), np.array([ym_i]), r, th)[0]
    E = [cq.Edge.makeSpline(out), cq.Edge.makeLine(out[-1], te_o), cq.Edge.makeLine(te_o, te_i),
         cq.Edge.makeLine(te_i, inn[0]), cq.Edge.makeSpline(inn), cq.Edge.makeLine(inn[-1], out[0])]
    return cq.Wire.assembleEdges(E)


# CAD stations: dense at the root transition
RS = sorted(set([600, 640, 700, 760, 820, 880, 940, 1005, 1070, 1140] + list(range(1300, 5501, 200)) + [4700, 5550, 5700, 5850, 6000]))
# Ruled loft between closely spaced stations: a smooth (approximating) loft through unevenly spaced sections
# oscillates spanwise by up to +-40 mm between the outboard stations, so every loft in this model is ruled.


def loft(wires, ruled=True):
    s = cq.Solid.makeLoft(wires, True)
    if s.Volume() < 0:                               # clockwise section loops give an inside-out solid
        s = cq.Shape.cast(s.wrapped.Reversed())
    return s


def cavity_params(r):
    """Inner cavity of the carved section (timber6.carved_section): chord c - k t_w, thickness - 2 t_w, LE shifted."""
    c, t = chord(r), tc(r)
    tw = at("t_wall_mm", r) if r > R_ROOT + 1 else 90.0
    if t >= 0.9:
        return None
    ci = c - 3.0 * tw
    tci = (c * t - 2 * tw) / ci
    return ci, min(tci, 1.0), 1.2 * tw


def build():
    parts = {}
    RH = [r for r in RS if r <= R_CAV_END]
    RT = [r for r in RS if r >= R_CAV_END]
    upper = loft([half_wire_hollow(r, "U") for r in RH]).fuse(loft([half_wire(r, "U") for r in RT])).clean()
    lower = loft([half_wire_hollow(r, "L") for r in RH]).fuse(loft([half_wire(r, "L") for r in RT])).clean()
    # root bore (root block wall 90 mm) from the root face to r = 1005, then the hollowed cavity to R_CAV_END
    bore_d = D_ROOT - 2 * 90.0
    bore = cq.Solid.makeCylinder(bore_d / 2, 1005 - R_ROOT - 40, cq.Vector(0, 0, R_ROOT + 25))
    # cavity: lofted inner outline from r = 1140 (first full aerofoil station) to R_CAV_END, joined to the bore by a cone
    cav_r = [1140, 1300, 1500, 1800, 2200, 2700, 3200, 3700, 4200, 4700, 5200, R_CAV_END]
    cw = []
    for r in cav_r:
        c, t = chord(r), tc(r)
        ci, tci, sh = cavity_params(r)
        # inner outline in the aerofoil's LE frame: shift so that its LE sits sh behind the outer LE
        x_ref_outer = 0.30 * c if t <= 0.30 else (0.30 + 0.20 * (t - 0.30) / 0.70) * c
        x_ref_inner = 0.30 * ci if tci <= 0.30 else (0.30 + 0.20 * (tci - 0.30) / 0.70) * ci
        cw.append(full_wire(r, ci, tci, shift=sh - x_ref_outer + x_ref_inner))
    cavity = loft(cw)
    # transition from the bore end (r = 965) to the first cavity section (r = 1140)
    bore_end = cq.Wire.makeCircle(bore_d / 2 * 0.7, cq.Vector(0, 0, 990), cq.Vector(0, 0, 1))
    trans = cq.Solid.makeLoft([bore_end, cw[0]], True)
    void = bore.fuse(trans).fuse(cavity)
    # carbon strips: band of the outer surface 0.175..0.425 c, thickness t_cf inward, r = 1140..4700.
    # Lofted over ALL outer-loft stations (same spanwise interpolation as the halves), then boxed to the strip zone.
    # The strip's outer face is the exact section surface at every station (< 1 mm from the blade loft between
    # stations; taken up by the fairing under the sheath). The pocket tool reaches 3 mm proud of the surface so
    # the pocket cut has no coincident faces.
    box = cq.Solid.makeBox(4000, 4000, 4700 - 1140, cq.Vector(-2000, -2000, 1140))
    strips, pockets = {}, {}
    for which, sgn in (("U", 1), ("L", -1)):
        ws, wt = [], []
        for r in RS:
            c, t = chord(r), tc(r)
            tcf = max(at("t_carbon_mm", r), 0.6) if 1140 <= r <= 4700 else 0.6
            xs = np.linspace(0.175, 0.425, 21)
            (xu, yu), (xl, yl) = surf(c, t, xs)
            x, y = (xu, yu) if which == "U" else (xl, yl)
            dx, dy = np.gradient(x), np.gradient(y)
            nrm = np.hypot(dx, dy)
            xi, yi = x + sgn * (dy / nrm) * tcf, y - sgn * np.abs(dx / nrm) * tcf     # inward offset
            for lst, yo in ((ws, y), (wt, y + sgn * 3.0)):
                pts = to3d(np.r_[x, xi[::-1]], np.r_[yo, yi[::-1]], r, twist(r))
                lst.append(cq.Wire.makePolygon(pts + [pts[0]]))
        strips[which] = loft(ws).intersect(box)
        pockets[which] = loft(wt).intersect(box)
    # studs and holes
    studs, holes = [], []
    for k in range(N_STUD):
        a = 2 * math.pi * (k + 0.5) / N_STUD
        x, y = PCD / 2 * math.cos(a), PCD / 2 * math.sin(a)
        holes.append(cq.Solid.makeCylinder(D_HOLE / 2, L_EMB + 5, cq.Vector(x, y, R_ROOT - 1)))
        studs.append(cq.Solid.makeCylinder(D_STUD / 2, L_EMB + L_OUT, cq.Vector(x, y, R_ROOT - L_OUT)))
    hole_all = holes[0]
    for h in holes[1:]:
        hole_all = hole_all.fuse(h)
    stud_all = cq.Compound.makeCompound(studs)
    # tip receptor block and discs, drain, balance hatch
    r_rec = 5750.0
    c_rec, t_rec = chord(r_rec), tc(r_rec)
    rec_block = cq.Solid.makeBox(60, t_rec * c_rec * 0.7, 60, cq.Vector(-30, -t_rec * c_rec * 0.35, r_rec - 30))
    discs = [cq.Solid.makeCylinder(15, t_rec * c_rec, cq.Vector(0, -t_rec * c_rec / 2, r_rec), cq.Vector(0, 1, 0))]
    # rotate receptor parts with the local twist
    rec = rec_block.fuse(discs[0]).rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), twist(r_rec))
    # down conductor: polyline along the cavity on the pitch axis side, Ø12 cable
    cond_pts = [(0, 0, r_rec - 30), (0, 0, 990), (0, 0, R_ROOT + 25)]
    cond = cq.Solid.makeCylinder(6, r_rec - 30 - (R_ROOT + 25), cq.Vector(0, 0, R_ROOT + 25))
    # root bulkhead (GRP 12 mm) at r = 625 inside the bore, with Ø30 gland hole
    bulk = cq.Solid.makeCylinder(bore_d / 2, 12, cq.Vector(0, 0, R_ROOT + 13)).cut(cq.Solid.makeCylinder(15, 12, cq.Vector(0, 0, R_ROOT + 13)))
    # balance chamber at 0.70 R: Ø60 hatch through the pressure side, lead-shot cartridge Ø50 x 60 sitting on the cavity floor
    r_bal = 4200.0
    c_b, t_b = chord(r_bal), tc(r_bal)
    hatch = cq.Solid.makeCylinder(30, t_b * c_b, cq.Vector(0, -t_b * c_b, r_bal), cq.Vector(0, 1, 0)).rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), twist(r_bal))
    cart = cq.Solid.makeCylinder(25, 60, cq.Vector(0, 0, r_bal - 30)).rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), twist(r_bal))
    # drain hole Ø6 through the pressure side near the trailing edge at r = 5500
    r_dr = 5500.0
    c_d = chord(r_dr)
    drain = cq.Solid.makeCylinder(3, 60, cq.Vector(0.45 * c_d, -40, r_dr), cq.Vector(0, 1, 0)).rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), twist(r_dr))
    # LEP: thin band over the leading 8 % of chord, outer 50 % of span, 0.8 mm outward
    lep_r = [3000, 3500, 4000, 4500, 5000, 5500, 5800, 6000]
    lw = []
    for r in lep_r:
        c, t = chord(r), tc(r)
        xs = 0.5 * (1 - np.cos(np.linspace(0, math.acos(1 - 2 * 0.08), 15)))
        (xu, yu), (xl, yl) = surf(c, t, xs)
        x = np.r_[xu[::-1], xl[1:]]; y = np.r_[yu[::-1], yl[1:]]
        dx, dy = np.gradient(x), np.gradient(y); nn = np.hypot(dx, dy)
        xo, yo = x + dy / nn * 0.8, y - dx / nn * 0.8           # outward (counter-clockwise loop U->LE->L)
        xx = np.r_[x, xo[::-1]]; yy = np.r_[y, yo[::-1]]
        pts = to3d(xx, yy, r, twist(r))
        lw.append(cq.Wire.makePolygon(pts + [pts[0]]))
    lep = loft(lw, ruled=False)

    W1 = upper.cut(pockets["U"]).cut(hole_all).cut(rec).cut(hatch).cut(drain)
    W2 = lower.cut(pockets["L"]).cut(hole_all).cut(rec).cut(hatch).cut(drain)
    parts = dict(W1_upper_half=W1, W2_lower_half=W2, C1_carbon_upper=strips["U"], C2_carbon_lower=strips["L"],
                 S1_studs=stud_all, B1_root_bulkhead=bulk, L1_tip_receptor=rec, L2_down_conductor=cond.cut(rec),
                 P1_balance_cartridge=cart, E1_LEP=lep)
    return parts


DENS = dict(W1_upper_half=600e-9 * 1.03, W2_lower_half=600e-9 * 1.03, C1_carbon_upper=1580e-9 * 1.1, C2_carbon_lower=1580e-9 * 1.1,
            S1_studs=7850e-9, B1_root_bulkhead=1900e-9, L1_tip_receptor=7900e-9, L2_down_conductor=8900e-9 * 0.45,
            P1_balance_cartridge=6000e-9, E1_LEP=1150e-9)


def main():
    parts = build()
    info = {}
    asm = cq.Assembly(name="NW12-000_wood_blade")
    colors = dict(W1_upper_half=(0.80, 0.62, 0.40), W2_lower_half=(0.74, 0.56, 0.36), C1_carbon_upper=(0.1, 0.1, 0.1),
                  C2_carbon_lower=(0.1, 0.1, 0.1), S1_studs=(0.7, 0.7, 0.72), B1_root_bulkhead=(0.3, 0.5, 0.3),
                  L1_tip_receptor=(0.85, 0.85, 0.9), L2_down_conductor=(0.85, 0.45, 0.2), P1_balance_cartridge=(0.4, 0.4, 0.45),
                  E1_LEP=(0.9, 0.3, 0.2))
    mesh = {}
    for name, s in parts.items():
        vol = s.Volume()
        info[name] = dict(volume_dm3=round(vol / 1e6, 3), mass_kg=round(vol * DENS[name], 2), valid=bool(s.isValid()))
        cq.exporters.export(cq.Workplane().add(s), str(OUT / f"NW12_{name}.step"))
        cq.exporters.export(cq.Workplane().add(s), str(OUT / f"NW12_{name}.stl"), tolerance=0.6, angularTolerance=0.15)
        asm.add(s, name=name, color=cq.Color(*colors[name]))
        vs, tris = s.tessellate(1.0, 0.25)
        mesh[name] = dict(color=colors[name], v=[round(c, 1) for p in vs for c in (p.x, p.y, p.z)], i=[k for t in tris for k in t])
        print(name, info[name], flush=True)
    up = loft([half_wire(r, "U") for r in RS]); lo = loft([half_wire(r, "L") for r in RS])

    def inside(a, b):
        try:
            return round(a.intersect(b, tol=0.01).Volume() / 1e6, 3)
        except Exception:
            return None
    info["_check"] = dict(outer_upper_dm3=round(up.Volume() / 1e6, 2), outer_lower_dm3=round(lo.Volume() / 1e6, 2),
                          strip_U_inside_dm3=inside(parts["C1_carbon_upper"], up), strip_L_inside_dm3=inside(parts["C2_carbon_lower"], lo),
                          halves_overlap_dm3=inside(up, lo),
                          outer_area_m2=round((sum(f.Area() for f in up.Faces()) + sum(f.Area() for f in lo.Faces())) / 1e6, 2))
    asm.save(str(OUT / "NW12-000_wood_blade_assembly.step"))
    tot = sum(v["mass_kg"] for k, v in info.items() if not k.startswith("_"))
    info["_total_modelled_kg"] = round(tot, 1)
    info["_sheath_topcoat_kg_est"] = None
    (OUT / "parts12.json").write_text(json.dumps(info, indent=1))
    (OUT / "mesh12.json").write_text(json.dumps(mesh))
    print("total", tot)


if __name__ == "__main__":
    main()
