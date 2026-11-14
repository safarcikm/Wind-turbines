"""Doc 43: station table of the Ø12 m carved Douglas fir + carbon strip blade (hybrid build of doc 42),
for the 3D model (cad/blade_wood12). Writes results/blade12_hybrid.json (~1 min)."""
import json
import numpy as np
import timber_size as TS

o = TS.run_build(12.0, "hybrid", TS.TC_STD, keep=True)
bl = TS.BLD.BL
st = o["stations"]
r = np.array(st["r"])
st["twist_deg"] = np.interp(r, bl.r, bl.twist + bl.twist_tip_offset).round(2).tolist()
o["stations"] = st
o["r_hub_m"], o["R_m"] = TS.BLD.R_HUB, TS.BLD.R
(TS.OUT / "blade12_hybrid.json").write_text(json.dumps(o, indent=1, default=float))
print({k: v for k, v in o.items() if k != "stations"})
for i in range(0, len(r), 4):
    print(r[i], st["chord"][i], st["t_over_c"][i], st["t_wall_mm"][i], st["t_carbon_mm"][i], st["twist_deg"][i], st["mass_per_m"][i])
