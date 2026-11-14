"""Doc 43 drawings: planform/side view (D01), sections with lamellae (D02), cutting table (NW12-stations.csv).
Run: python3 drawings12.py   (needs no CAD build; uses the same section functions as model12.py)"""
from __future__ import annotations
import csv, math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
import model12 as M

OUT = M.OUT
LAM = 25.0          # lamella thickness, mm
WOOD, WOOD2, CF, STEEL, CAV = "#d8b27c", "#c79d63", "#222222", "#9aa0a6", "#ffffff"


def outer(r):
    (xu, yu), (xl, yl) = M.surf(M.chord(r), M.tc(r), M.XS)
    return (xu, yu), (xl, yl)


def section(ax, r, title):
    (xu, yu), (xl, yl) = outer(r)
    (iu, ju), (il, jl) = M.cavity_inner(r) if r < M.R_CAV_END else ((None, None), (None, None))
    ax.add_patch(Polygon(np.c_[np.r_[xu, xu[-1]], np.r_[yu, 0.5 * (yu[-1] + yl[-1])]], fc=WOOD, ec="k", lw=0.8))
    ax.add_patch(Polygon(np.c_[np.r_[xl, xl[-1]], np.r_[yl, 0.5 * (yu[-1] + yl[-1])]], fc=WOOD2, ec="k", lw=0.8))
    # lamella glue lines (horizontal in the blank, parallel to the glue line)
    ymax, ymin = yu.max(), yl.min()
    for k in range(1, 40):
        for sgn, (x, y) in ((1, (xu, yu)), (-1, (xl, yl))):
            yy = sgn * k * LAM
            if (sgn > 0 and yy >= ymax) or (sgn < 0 and yy <= ymin):
                continue
            idx = np.where(np.diff(np.sign(y - yy)))[0]
            if len(idx) >= 2:
                xa, xb = x[idx[0]], x[idx[-1]]
                ax.plot([xa, xb], [yy, yy], color="#8a6a3c", lw=0.4)
    if iu is not None:
        ax.add_patch(Polygon(np.c_[np.r_[iu, il[::-1]], np.r_[ju, jl[::-1]]], fc=CAV, ec="k", lw=0.6, zorder=3))
    ax.plot([xu[0], xu[-1]], [0, 0.5 * (yu[-1] + yl[-1])], "k--", lw=0.6)
    t_cf = M.at("t_carbon_mm", r) if 1140 <= r <= 4700 else 0
    c, t = M.chord(r), M.tc(r)
    if t_cf > 0:
        xs = np.linspace(0.175, 0.425, 21)
        (a, b), (cc, d) = M.surf(c, t, xs)
        ax.fill_between(a, b - t_cf, b, color=CF, zorder=4); ax.fill_between(cc, d, d + t_cf, color=CF, zorder=4)
    if r <= 700:
        for k in range(M.N_STUD):
            an = 2 * math.pi * (k + 0.5) / M.N_STUD
            ax.add_patch(plt.Circle((M.PCD / 2 * math.cos(an), M.PCD / 2 * math.sin(an)), M.D_HOLE / 2, fc=STEEL, ec="k", lw=0.5))
        ax.add_patch(plt.Circle((0, 0), M.PCD / 2, fill=False, ls="--", lw=0.5))
    ax.plot([0], [0], "r+", ms=10)
    ax.set_aspect("equal"); ax.axis("off")
    th = M.twist(r)
    sub = f"chord {c:.0f}, t/c {t:.2f}, max thk {c * t if t < 1 else c:.0f}, twist {th:.1f}°"
    if r > 1006 and r < M.R_CAV_END:
        sub += f", wall {M.at('t_wall_mm', r):.1f}"
    if t_cf:
        sub += f", carbon {t_cf:.1f}"
    ax.set_title(f"{title}  r = {r:.0f} mm\n{sub}", fontsize=8)


def d02():
    rows = [(600, "A-A root face"), (1140, "B-B max chord"), (2200, "C-C"), (3700, "D-D"), (5200, "E-E"), (5800, "F-F solid tip")]
    fig, axs = plt.subplots(3, 2, figsize=(11.7, 12))
    for ax, (r, t) in zip(axs.flat, rows):
        section(ax, r, t)
    fig.suptitle("NW12 Ø12 m wooden blade, sections (mm, seen from the root, LE left, suction side up, pitch axis +)\n"
                 "Douglas fir lamellae 25 mm (brown lines), upper/lower half-blank, glue line dashed, cavity white,\n"
                 "pultruded carbon black, 22 x M20 studs grey. Glass sheath 1.1 mm and PU topcoat not shown.", fontsize=9)
    fig.tight_layout(); fig.savefig(OUT / "D02-sections.png", dpi=130)


def d01():
    r = np.linspace(600, 6000, 200)
    c = np.array([M.chord(x) for x in r]); t = np.array([M.tc(x) for x in r])
    fig, ax = plt.subplots(3, 1, figsize=(14, 8.5), gridspec_kw=dict(height_ratios=[2.2, 1.3, 1]))
    xle = -np.array([0.30 * cc if tt <= 0.3 else (0.30 + 0.20 * (tt - 0.3) / 0.7) * cc for cc, tt in zip(c, t)])
    xte = xle + c
    a = ax[0]
    a.fill_between(r, xle, xte, color=WOOD, ec="k", lw=0.8)
    rc = (r >= 1140) & (r <= 4700)
    a.fill_between(r[rc], -0.125 * c[rc], 0.125 * c[rc], color=CF, alpha=0.55, label="carbon strip 0.25 c (both faces)")
    a.axhline(0, color="r", lw=0.6, ls="-.", label="pitch axis")
    a.axvspan(600, 1005, color="#8a6a3c", alpha=0.25, label="root block, 90 mm wall")
    rl = r >= 3000
    a.fill_between(r[rl], xle[rl], xle[rl] + 0.08 * c[rl], color="#e0502f", alpha=0.8, label="PU LEP 8 % c, outer 50 %")
    a.axvline(M.R_CAV_END, color="k", lw=0.5, ls=":"); a.text(M.R_CAV_END - 20, 330, "cavity end,\nsolid tip", ha="right", fontsize=7)
    a.plot([4200], [0], "o", ms=9, mfc="none", mec="b"); a.text(4200, 40, "balance hatch Ø60\n(pressure side), 0.70 R", fontsize=7, color="b")
    a.plot([5750], [0], "s", ms=7, mfc="silver", mec="k"); a.text(5750, 60, "tip receptor", fontsize=7)
    a.plot([5500], [0.45 * M.chord(5500)], "v", color="b"); a.text(5420, 230, "drain Ø6", fontsize=7, color="b", ha="right")
    for x in (600, 1140, 2200, 3700, 5200, 5800):
        a.axvline(x, color="grey", lw=0.4); a.text(x + 15, 520, {600: "A", 1140: "B", 2200: "C", 3700: "D", 5200: "E", 5800: "F"}[x], fontsize=8)
    a.set_ylabel("chordwise [mm]\n(LE up)"); a.invert_yaxis(); a.legend(fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=5); a.set_aspect("equal")
    a.set_title("NW12-000 Ø12 m wooden blade, planform (flattened, twist removed). Root face r = 600, tip r = 6000, length 5400 mm")
    b = ax[1]
    thk = np.where(t < 1, c * t, c)
    b.fill_between(r, -thk / 2, thk / 2, color=WOOD2, ec="k", lw=0.8)
    b.set_ylabel("max thickness [mm]"); b.set_aspect("equal")
    b.set_title("Thickness view (symmetric for clarity): Ø414 root, 0.37 t/c at max chord, 0.18 at the tip", fontsize=9)
    d = ax[2]
    d.plot(r, [M.twist(x) for x in r], "k", label="twist [°]")
    rr = np.array(M.SR); d.step(rr, M.ST["t_carbon_mm"], "C1", where="mid", label="carbon per face [mm]")
    d.plot(rr, np.where(rr <= 1006, 90, M.ST["t_wall_mm"]) / 10, "C0", label="wood wall / 10 [mm]")
    d.legend(fontsize=7, ncol=3); d.grid(alpha=0.3); d.set_xlabel("radius r [mm]")
    for a_ in ax:
        a_.set_xlim(500, 6100)
    fig.tight_layout(); fig.savefig(OUT / "D01-planform.png", dpi=130)


def table():
    with open(OUT / "NW12-stations.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["r_mm", "chord_mm", "t_over_c", "max_thickness_mm", "twist_deg", "LE_from_pitch_axis_mm", "wall_mm", "carbon_per_face_mm",
                    "carbon_width_mm", "cavity_chord_mm"])
        for r in sorted(set(M.RS + [800, 1000, 2000, 2500, 3000, 3500, 4000, 4500, 5000])):
            c, t = M.chord(r), M.tc(r)
            xr = 0.30 * c if t <= 0.3 else (0.30 + 0.20 * (t - 0.3) / 0.7) * c
            wall = 90.0 if r <= 1006 else (M.at("t_wall_mm", r) if r < M.R_CAV_END else None)
            tcf = M.at("t_carbon_mm", r) if 1140 <= r <= 4700 else 0.0
            cav = (M.D_ROOT - 180 if r <= 1006 else M.cavity_params(r)[0] if r < M.R_CAV_END else 0)
            w.writerow([r, round(c, 1), round(t, 3), round(c * t if t < 1 else c, 1), round(M.twist(r), 2), round(-xr, 1),
                        wall if wall is None else round(wall, 1), round(tcf, 1), round(0.25 * c, 1) if tcf else 0, round(cav, 1)])


if __name__ == "__main__":
    d01(); d02(); table()
