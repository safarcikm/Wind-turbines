"""Doc 43: interactive 3D viewer page for the NW12 wooden blade (out/NW12-viewer.html, three.js r128 from cdnjs).
Run after model12.py:  python3 viewer12.py"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
mesh = json.loads((OUT / "mesh12.json").read_text())
info = json.loads((OUT / "parts12.json").read_text())
LABEL = dict(W1_upper_half=("W1", "Upper half-blank", "Douglas fir lamellae, suction side"),
             W2_lower_half=("W2", "Lower half-blank", "Douglas fir lamellae, pressure side"),
             C1_carbon_upper=("C1", "Carbon strip, upper", "Pultruded, 0.25 c, up to 7.5 mm"),
             C2_carbon_lower=("C2", "Carbon strip, lower", "Pultruded, 0.25 c, up to 7.5 mm"),
             S1_studs=("S1", "Root studs", "22 × M20, 400 mm glued in, PCD 360"),
             B1_root_bulkhead=("B1", "Root bulkhead", "GRP 12 mm, cable gland"),
             L1_tip_receptor=("L1", "Tip receptor", "Stainless block + discs, r 5.75 m"),
             L2_down_conductor=("L2", "Down conductor", "50 mm² Cu to the root"),
             P1_balance_cartridge=("P1", "Balance cartridge", "Lead shot, 0.70 R, sealed hatch"),
             E1_LEP=("E1", "Leading-edge protection", "PU, outer 50 %, 0.8 mm"))
parts = []
for k, m in mesh.items():
    code, name, note = LABEL[k]
    parts.append(dict(key=k, code=code, name=name, note=note, mass=info[k]["mass_kg"], color=m["color"], v=m["v"], i=m["i"]))
tpl = (HERE / "viewer12_template.html").read_text()
html = tpl.replace("/*__PARTS__*/[]", json.dumps(parts, separators=(",", ":")))
(OUT / "NW12-viewer.html").write_text(html)
print("written", len(html) / 1e6, "MB")
