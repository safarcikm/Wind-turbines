"""Doc 42: how large can a wooden blade realistically be? Timber builds of doc 33 on the M8 rotor and on
geometrically similar rotors from Ø4 m to Ø16 m.

Run:  python3 timber_size.py       (~3-5 min; writes results/timber_size.json)

Method
  * Section model, wood data, K_MOD/K_DEL and the three timber builds are taken unchanged from doc 33
    (analysis/turbine_6kw/timber6.py: carved, carved + carbon strips, moulded veneer shell).
  * The blade is the M8 blade (doc 35: TSR 5.5, Ø8.0 m, 131 rpm, root Ø0.28 m) scaled by s = D / 8 m:
    same tip speed (55 m/s), so rpm ~ 1/s; chord, thickness and hub radius ~ s.
  * Loads are the final M8 design loads (variant_m8/results/blade_m8_8m.json) scaled by similarity:
      aerodynamic (SLM H parked, SLM G shutdown via brake torque, aeroelastic extreme, flap DEL)  ~ s^3
      edgewise DEL = aero part ~ s^3  +  gravity part 2 g S_m computed from each blade's own static moment
      centrifugal from the blade's own mass at the scaled overspeed 184/s rpm.
    Under similarity the aerodynamic strains stay the same at every size; only gravity grows (~ s).
  * Reference: the doc 35 carbon-cap mould blade, rerun with the same scaled loads.
  * Root joint: glued-in steel studs (doc 33 rule: 6 MPa bond x K_MOD / 1.5, 8.8 steel), M16-M30.
Limits are the doc 33 limits; IEC 61400-2 (SLM) is only valid up to 200 m2 swept area (Ø16 m).
"""
from __future__ import annotations
import copy, json, math, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = HERE / "results"; OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(ROOT / "variant_m8"))
import common as C                                   # noqa: E402
sys.path.insert(0, str(ROOT / "turbine_6kw"))
_argv = sys.argv; sys.argv = ["timber6.py", "12kw"]  # plain blade.py import, no S6 patch
import timber6 as T                                  # noqa: E402
sys.argv = _argv
import blade as BLD                                  # noqa: E402
from bem import Blade, solve                         # noqa: E402
assert T.BLD is BLD

REF = json.loads((ROOT / "variant_m8" / "results" / "blade_m8_8m.json").read_text())
L8 = REF["loads_used"]
SM8 = REF["carbon"]["static_moment_kgm_about_axis"]
G = 9.81
DEL_EDGE_AERO8 = L8["DEL_edge"] - 2 * G * SM8          # range from gravity = 2 g S_m
STATE0 = dict(MAT=copy.deepcopy(BLD.MAT), E_TRANS=copy.deepcopy(BLD.E_TRANS),
              **{k: getattr(BLD, k) for k in ("G_BIAX", "GAMMA_SHEAR", "T_SKIN", "T_CORE", "RHO_CORE", "T_CORE_WEB", "T_TE")})
DIAMS = [4.0, 6.0, 8.0, 10.0, 12.0, 14.0, 16.0]
TC_STD = [(0.40, 1.00), (0.55, 0.70), (0.775, 0.30), (1.5, 0.25), (2.25, 0.21), (3.2, 0.18)]
TC_XTHICK = [(0.40, 1.00), (0.55, 0.80), (0.775, 0.45), (1.5, 0.38), (2.25, 0.30), (3.2, 0.21)]


def restore():
    BLD.MAT.clear(); BLD.MAT.update(copy.deepcopy(STATE0["MAT"]))
    BLD.E_TRANS.clear(); BLD.E_TRANS.update(copy.deepcopy(STATE0["E_TRANS"]))
    for k, v in STATE0.items():
        if k not in ("MAT", "E_TRANS"):
            setattr(BLD, k, v)


def setup(D, sm_own, tc_pts):
    """Patch blade.py / timber6.py for a rotor of diameter D, scaled from M8."""
    s = D / 8.0
    R, r_hub = D / 2, 0.40 * s
    rpm = C.RPM / s
    k = (R - r_hub) / (3.75 - 0.40)
    pts = [(r_hub + (r - 0.40) * k, tc) for r, tc in tc_pts] + [(R, 0.18)]
    x, y = zip(*pts)
    BLD.t_over_c = lambda r: float(np.interp(r, x, y))
    BLD.R, BLD.R_HUB = R, r_hub
    BLD.BL = Blade(R=R, r_hub=r_hub, tsr_design=C.TSR, cl_design=1.0, n=40)
    BLD.OVERHANG, BLD.D_TOWER_TIP = C.OVERHANG * s, 0.40 * s
    om = rpm * math.pi / 30

    def load_shapes(r, mass_pl):
        c = np.interp(r, BLD.BL.r, BLD.BL.chord)
        dr = np.gradient(r)
        mom = lambda q: np.array([np.sum(q[i:] * (r[i:] - r[i]) * dr[i:]) for i in range(len(r))])
        m_park = mom(c); m_park /= m_park[0]
        bl = Blade(R=R, r_hub=r_hub, tsr_design=C.TSR, cl_design=1.0, n=len(r))
        res = solve(bl, C.V_RATED, om, 0.0)
        qop = np.interp(r, bl.r, res.dT / bl.dr / 3)
        m_op = mom(qop); m_op /= m_op[0]
        m_g = mom(mass_pl); m_g /= m_g[0]
        return m_park, m_op, m_g
    BLD.load_shapes = load_shapes
    s3 = s ** 3
    BLD.LOADS = dict(SLM_H_flap=L8["SLM_H_flap"] * s3, SLM_G_edge=L8["SLM_G_edge"] * s3, SIM_res=L8["SIM_res"] * s3,
                     SIM_op_flap=L8["SIM_op_flap"] * s3, DEL_flap=L8["DEL_flap"] * s3,
                     DEL_edge=DEL_EDGE_AERO8 * s3 + 2 * G * sm_own, rpm_max=C.RPM_MAX / s, gamma_E=3.0)
    T.RPM, T.RPM_MAX = rpm, C.RPM_MAX / s
    T.ROOT_BLOCK = (0.30 * s, 0.060 * s)
    T.T_W_HYB = max(0.015, 0.015 * s)
    T.T_MAX = 0.080 * s
    return s


def root_joint(M, N, D_root):
    Dbc = D_root - 0.04 * D_root / 0.28
    for size, As, d in (("M16", 157e-6, 0.016), ("M20", 245e-6, 0.020), ("M24", 353e-6, 0.024), ("M30", 561e-6, 0.030)):
        Ft = 0.9 * 800e6 * As / 1.25
        for n in range(8, 41, 2):
            F = 4 * M / (n * Dbc) + N / n
            if math.pi * Dbc / n < 2.5 * d:
                break
            for ld in (10, 12, 15, 18, 20):
                l = ld * d
                Fb = 6.0e6 * T.K_MOD / 1.5 * math.pi * (d + 0.002) * l * (1 - 0.0015 * ld)
                if F <= min(Ft, Fb):
                    return dict(studs=n, size=size, embed_mm=round(l * 1000), bolt_circle_m=round(Dbc, 3), F_stud_kN=round(F / 1e3, 1))
    return None


def wood_volume(o):
    st = o.get("stations")
    return None


def run_build(D, kind, tc_pts, sp="DF", keep=False):
    sm = SM8 * (D / 8) ** 4
    for _ in range(3):                     # gravity edge DEL follows the blade's own static moment
        restore()
        s = setup(D, sm, tc_pts)
        if kind == "carbon":
            d = BLD.design("UD_carbon", t_root_wall=0.016 * s)
            o = {k: v for k, v in d.items() if not k.startswith("_") and k not in ("stations", "governing_by_station")}
            o["f_flap_rated_Hz"] = round(float(BLD.beam_modes(d["_r"], d["_EIf"], d["_mu"], rpm=T.RPM)[0]), 2)
            o["static_moment_kgm"] = o["static_moment_kgm_about_axis"]
            o["governing"] = max(o["max_util"], key=o["max_util"].get)
        else:
            o = dict(carved=T.carved, hybrid=T.hybrid, shell=T.shell)[kind](sp)
            if not keep:
                o.pop("stations", None)
        new = o["static_moment_kgm"]
        if abs(new - sm) / sm < 0.03:
            break
        sm = new
    o["f_flap_over_3P"] = round(o["f_flap_rated_Hz"] / (3 * T.RPM / 60), 2)
    o["clearance_m"] = round(BLD.OVERHANG - BLD.D_TOWER_TIP / 2 + BLD.R * math.sin(math.radians(BLD.TILT_DEG)), 3)
    o["max_use"] = round(max(o["max_util"].values()), 2)
    o["loads_kNm"] = {k: round(v / 1e3, 2) for k, v in BLD.LOADS.items() if k not in ("rpm_max", "gamma_E")}
    w = BLD.LOADS["rpm_max"] * math.pi / 30
    if kind != "carbon":
        o["root_joint"] = root_joint(BLD.LOADS["SLM_H_flap"], 3.0 * o["static_moment_kgm"] * w ** 2, 0.28 * D / 8)
    c = BLD.BL.chord
    o["max_chord_m"] = round(float(c.max()), 3)
    o["blade_length_m"] = round(BLD.R - BLD.R_HUB, 2)
    o["rpm"] = round(T.RPM, 1)
    return o


def main():
    builds = [("carbon", "carbon", TC_STD), ("hybrid", "hybrid", TC_STD), ("carved", "carved", TC_STD),
              ("carved_xthick", "carved", TC_XTHICK), ("shell", "shell", TC_STD), ("shell_xthick", "shell", TC_XTHICK)]
    res = dict(method=__doc__.split("Method")[1].strip(), diameters=DIAMS, ref_loads_M8=L8, results={})
    for D in DIAMS:
        row = {}
        for name, kind, tc in builds:
            row[name] = run_build(D, kind, tc)
            o = row[name]
            print(f"D {D:4.1f} {name:14s} {o['mass_kg']:7.1f} kg  Sm {o['static_moment_kgm']:7.1f}  use {o['max_use']:5.2f} {o['governing']:10s}"
                  f" f/3P {o['f_flap_over_3P']:4.2f} tip {o['tip_deflection_m']:.3f}/{o['clearance_m']:.2f}"
                  f" {o.get('carbon_kg', '')} {o.get('root_joint', '')}", flush=True)
        ref = row["carbon"]["mass_kg"]
        for name in row:
            row[name]["mass_vs_carbon"] = round(row[name]["mass_kg"] / ref, 2)
        res["results"][str(D)] = row
    (OUT / "timber_size.json").write_text(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()
