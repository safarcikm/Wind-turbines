"""Doc 42 figure: blade mass and mass ratio against rotor diameter (results/timber_size.json -> results/W01-size.png)."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
d = json.loads((HERE / "results" / "timber_size.json").read_text())["results"]
D = [float(k) for k in d]
lines = [("carbon", "Carbon-cap mould blade (doc 35 type)", "k", "-"),
         ("hybrid", "Carved Douglas fir + carbon strips", "C1", "-"),
         ("carved_xthick", "Carved Douglas fir, all wood, thick airfoils", "C2", "-"),
         ("shell_xthick", "Veneer shell in a mould, thick airfoils", "C0", "--")]
fig, ax = plt.subplots(1, 2, figsize=(12, 4.6))
for k, lab, c, ls in lines:
    m = [d[str(x)][k]["mass_kg"] for x in D]
    r = [d[str(x)][k]["mass_vs_carbon"] for x in D]
    ax[0].plot(D, m, color=c, ls=ls, marker="o", label=lab)
    if k != "carbon":
        ax[1].plot(D, r, color=c, ls=ls, marker="o", label=lab)
for a in ax:
    a.axvspan(3.5, 12.5, color="C2", alpha=0.07)
    a.axvline(8.0, color="grey", lw=0.8); a.axvline(16.0, color="r", lw=0.8)
    a.set_xlabel("Rotor diameter [m]"); a.grid(alpha=0.3)
ax[0].text(8.1, 400, "M8 Ø8.0", fontsize=8, color="grey")
ax[0].text(15.9, 400, "IEC 61400-2 limit\n(200 m²)", fontsize=8, color="r", ha="right")
ax[0].text(4.0, 400, "in-house carved\nrealistic", fontsize=8, color="C2")
ax[0].set_ylabel("Mass per blade [kg]"); ax[0].legend(fontsize=8, loc="center left")
ax[1].axhline(1.0, color="k", lw=0.8)
ax[1].set_ylabel("Mass / carbon-cap blade of the same size"); ax[1].legend(fontsize=8)
fig.suptitle("Wooden blades scaled from M8 (same tip speed 55 m/s, loads scaled by similarity, all at strength use 1.0)")
fig.tight_layout(); fig.savefig(HERE / "results" / "W01-size.png", dpi=120)
