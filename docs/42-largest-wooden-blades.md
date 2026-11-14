# How Big Can Wooden Blades Realistically Be?

Status: **for review** · 2026-11-14 (Martin: "let's find out what would be the realistically biggest wooden blades possible")
Owner: Category 2 (Rotor and blades), Category 9 (Materials), Category 10 (Manufacturing)
Builds on: [33 – Timber blades](33-timber-blades.md), [35 – 12 kW baseline M8](35-12kw-baseline-m8.md), [41 – Foam-core blades](41-foam-core-blades-m8.md)
Analysis: [`analysis/timber_size/timber_size.py`](../analysis/timber_size/timber_size.py) → `results/timber_size.json`; figure [`plot_size.py`](../analysis/timber_size/plot_size.py) → `results/W01-size.png`

## Summary

**Wood has no hard size limit below the sizes we care about. What grows with size is its mass penalty and the moisture risk in thick wood. For a blade carved in-house without a mould, the realistic ceiling is a rotor of about Ø12 m (blades about 5.5 m long). The Ø8.0 m M8 rotor can use wood after all.**

| Size class | Verdict | Evidence |
|---|---|---|
| Up to Ø6 m | Wood is as light as glass or carbon. | Doc 33 (S6); this study: 0.95–1.03 × carbon mass |
| **Ø8 m (M8)** | **Feasible.** Carved Douglas fir + carbon strips: 37.6 kg against 34.1 kg (+10 %). | This study, M8 loads |
| Ø10–12 m | Feasible and proven on the market, but the blade is 1.3–1.5 × the mass of a carbon blade. | EAZ Wind: Ø12 m solid-wood rotors, 400+ turbines sold |
| Ø12–16 m | Structurally fine, but 1.7–1.8 × the mass, thick solid root wood, and in practice a mould and veneer/LVL route. That route loses the main advantage of wood for us. | Ø16 m (200 m²) is also where IEC 61400-2 small-wind certification ends |
| Ø20–40 m | Done before, as moulded veneer/epoxy blades from specialist firms. Not an in-house route. | NASA MOD-0A, Ø38 m (Gougeon, 1980s); Voodin 9.3 m LVL blade (2024) |

- **Why the ceiling is about Ø12 m, not a strength failure.** If a rotor is scaled at constant tip speed, the aerodynamic strains in the blade stay the same at every size. Only gravity grows, in proportion to size. That is why wood-epoxy could be used on Ø38 m rotors in the 1980s. For an in-house carved blade the limits are practical. Above Ø12 m, the blade is more than 1.5 × the mass of carbon. It needs a 90–120 mm solid wood root wall and solid sections where moisture gradients and checking are hard to control. Above about 5.5 m, glued blanks and CNC work become a factory job. At that size a mould-based veneer/LVL shell makes more sense, and that gives up the "no mould" reason for choosing wood.
- **M8 Ø8.0 m: yes, technically.** Doc 33 said "no" for the old 12 kW Ø7.5 m rotor (TSR 6.5, 178 rpm, slender blade: +27 % mass). M8's wider, lower-speed blade suits wood better. The hybrid build is **37.6 kg (+10 %), static moment +14 %, flap 2.5 × 3P, fatigue use 0.68, 2.9 kg carbon, 16 × M16 glued-in studs**. An all-wood version needs thick airfoils (42.7 kg, +25 %) and has an aerodynamic penalty.
- **Recommendation: it still does not beat the foam-core blade.** Doc 41's foam-core blade gives the same "no mould" advantage at 35.1 kg, with no moisture or freeze-thaw risk in the core material. Choose wood for M8 only if there is a reason beyond engineering, such as a "wooden blade" sales story, recyclability, or local craft. In that case, build one hybrid prototype set and put it through the doc 33 test programme.

![W01](../analysis/timber_size/results/W01-size.png)

## 1. Market and historical examples

| Who | Rotor / blade | Construction | Status | What it shows |
|---|---|---|---|---|
| Hugh Piggott designs (open source, worldwide DIY) | Ø2–4 m, 1–2 kW | Solid carved wood, hand tools | Thousands built | Solid timber is routine at this size; most are hand-carved, low quality control |
| **EAZ Wind (Netherlands), EAZ Twelve** | **Ø12 m, 10–15 kW, 15 m tower** | **Solid wood beams glued, then shaped; epoxy coating, glass-fibre leading-edge strip** | **400+ sold (2019), €46k per turbine** | **The closest commercial equivalent to our idea, at 1.5 × M8 diameter** |
| Kongsted Møllen (Denmark, 1978–82) | Ø10.4 m, 22 kW | Laminated pitch pine with 8 mm veneer | Historical | Danish small-wind used laminated wood |
| Gougeon Brothers (USA), 1979–1993 | Blades 3–21 m long | Douglas fir veneer/epoxy (WEST), glued-in steel studs | About 4,300 blades for GE, Westinghouse, Bendix and NASA | Wood-epoxy was a mainstream blade material until glass won on cost |
| NASA/DOE MOD-0A (200 kW) | 2 × 18.3 m blades, Ø38 m | Douglas fir veneer spar, honeycomb-cored plywood afterbody, epoxy-bonded studs | About 8,000 h at 150 kW average | Structure was in excellent condition; the one failure was a **corroded steel stud**, not the wood |
| Voodin Blade Technology (Germany) | 9.3 m prototype blades (installed 2024, Breuna); 60–80 m planned | LVL (Nordic spruce veneer lumber), CNC milled, no mould | Prototype; factory in Spain planned for 2031 | Modern interest is in recyclability; large sizes are not proven yet |

Lessons for us:
1. **Our Ø8 m sits inside proven practice.** EAZ sells a Ø12 m solid-wood rotor in volume. The Netherlands is wet but milder than Iceland, with far fewer freeze-thaw cycles.
2. **Every serious wooden blade is fully encapsulated in epoxy and has a protected leading edge.** That is the doc 33 design already.
3. **The weak points in service were the steel parts and the sealing, not the wood itself** (MOD-0A stud corrosion). Stainless or coated studs and a sealed root end are essential in salty Icelandic air.

## 2. Structural scaling study

### Method

`timber_size.py` reuses the doc 33 timber section models and wood data unchanged (Douglas fir/epoxy, K_MOD 0.80, S-N slope 13). It applies them to the **M8 blade scaled by s = D / 8 m**:

- Same tip speed (55 m/s), so rpm is 131/s; chord, thickness, root and hub radius scale with s.
- **Loads:** final M8 design loads (`blade_m8_8m.json`: SLM H 43.7 kNm, SLM G 15.6 kNm, aeroelastic extreme 15.4 kNm, flap DEL 5.3 kNm). Aerodynamic loads scale with s³. The edgewise fatigue load is split: the aerodynamic part scales with s³, and the gravity part (2 g × static moment) is taken from **each blade's own mass**, iterated. Centrifugal load is from the blade's own mass at overspeed.
- **Reference:** the doc 35 carbon-cap mould blade with the same loads. At Ø8 m it gives 34.07 kg, exactly the doc 35/37 value, which validates the setup.
- **Root joint:** glued-in studs by the doc 33 rule, now M16 to M30.

### Results (Douglas fir; each build sized to strength use 1.00)

| Ø | Blade length | Carbon mould | **Hybrid (wood + carbon strips)** | All wood, thick airfoils | Veneer shell, thick airfoils | Hybrid root joint |
|---|---|---|---|---|---|---|
| 4 m | 1.8 m | 9.5 kg | 9.1 kg (0.95×) | 8.5 kg (0.89×) | 9.9 kg (1.04×) ¹ | 8 × M16 |
| 6 m | 2.7 m | 19.8 kg | 20.1 kg (1.02×) | 20.4 kg (1.03×) | 26.3 kg (1.33×) ¹ | 10 × M16 |
| **8 m (M8)** | **3.6 m** | **34.1 kg** | **37.6 kg (1.10×)** | **42.7 kg (1.25×)** | 55.2 kg (1.62×) ¹ | **16 × M16, 288 mm** |
| 10 m | 4.6 m | 52.6 kg | 69.7 kg (1.33×) | 78.8 kg (1.50×) | 109 kg (2.07×) ¹ | 22 × M16 |
| 12 m | 5.4 m | 76.4 kg | 117 kg (1.53×) | 132 kg (1.72×) | 181 kg (2.37×) ¹ | 22 × M20, 400 mm |
| 14 m | 6.4 m | 106 kg | 182 kg (1.72×) | 205 kg (1.93×) | 288 kg (2.72×) ¹ | 20 × M24, 480 mm |
| 16 m | 7.2 m | 149 kg | 269 kg (1.80×) | 301 kg (2.01×) | 431 kg (2.88×) ¹ | 18 × M30, 600 mm |

¹ The veneer shell reaches strength use 1.05–1.16 at the thickness cap, so it is not quite sized. On the M8 outline (normal airfoils) it fails badly (1.82). The plain carved build on the normal outline fails at 1.57 at every size, as in doc 33.

What the numbers say:

- **Strength does not set the size limit.** Parked-storm flap compression (SLM H) governs every wood build at every size. Under similarity its strain does not change with size, so a build that works at Ø8 m works at Ø16 m. **Fatigue use stays at 0.65–0.74** for the carved builds up to Ø16 m, and gravity only starts to matter for the veneer shell at Ø14–16 m (0.94–1.00).
- **Stiffness and tip deflection are never a problem.** Wood blades are thick, so tip deflection is 0.05–0.10 m against 0.9–1.9 m of tower clearance, and flap frequency stays at 2.5 × 3P or more.
- **Mass is the real penalty, and it grows with size.** Wood's mass scales with s³. A carbon blade grows more slowly (here about s^2.1), because its thin skins and caps do not have to grow in proportion. The hybrid goes from parity at Ø6 m to +10 % at Ø8 m, +53 % at Ø12 m and +80 % at Ø16 m. The extra mass then loads the hub, pitch system, yaw bearing and brake through gravity, inertia and centrifugal force. Above Ø16 m the carbon reference's 1 mm minimum skins become optimistic, so the ratio there is slightly overstated, but the trend is real.
- **The root joint scales without difficulty.** Glued-in studs go from 16 × M16 at Ø8 m to 18 × M30 with 600 mm embedment at Ø16 m. MOD-0A used the same principle on 18 m blades.

## 3. What actually limits a wooden blade in Iceland

| Limit | How it scales | Where it bites |
|---|---|---|
| **Moisture and freeze-thaw** | Thin, fully saturated veneer laminates stay stable. Thick solid wood, such as a 90–120 mm root wall or solid mid-span zones, holds moisture gradients, checks, and can let water in behind the coating. | Above about Ø12 m with carved solid timber. At any size, the sheath must stay intact (doc 33 §3). |
| **Mass imbalance from moisture** | 1 % moisture difference between blades is about 0.3 kg of wood on the M8 hybrid, roughly 0.4–0.5 kg·m of static moment. This grows with s⁴. | Matched blade sets, a balance pocket and the vibration trip are needed at every size; harder at large size |
| **Mass penalty** | ×1.1 at Ø8 m → ×1.5 at Ø12 m → ×1.8 at Ø16 m (hybrid) | It costs hub, pitch and yaw capacity in the rest of the machine |
| **Lightning** | Strike rate grows with height and rotor size. Wet wood can steam-split. Iceland has low flash density, but winter lightning on the coast. | Every size needs a tip receptor and down-conductor. Above about Ø12 m on taller towers, a full receptor system per IEC 61400-24 |
| **Leading-edge erosion** | Same tip speed at every size in this study (55 m/s); a mild erosion class | PU leading-edge protection over the glass sheath, as for glass blades |
| **Manufacturing in-house** | Blank length = blade length; blank mass grows with s³ (2–3 × the finished wood) | Up to about 5.5 m blades (Ø12 m): 6 m CNC bed, ordinary lumber lengths with 1:12 scarfs, a crane. Above that it becomes a factory job, and a mould/veneer route is better. |
| **Certification** | IEC 61400-2 (SLM loads) covers swept area ≤ 200 m², i.e. Ø16 m | Above Ø16 m the full IEC 61400-1 process applies, which is no longer small-wind |
| **Material supply** | Blade-grade Douglas fir must be imported; Icelandic plantation timber is not blade grade | Same at every size |

## 4. M8 Ø8.0 m in wood

If Martin wants a wooden M8 blade, this is the build:

| | Carbon mould blade (doc 35) | Foam core (doc 41) | **Wood hybrid (this doc)** | All wood, thick airfoils |
|---|---|---|---|---|
| Mass | 34.1 kg | 35.1 kg | **37.6 kg** | 42.7 kg |
| Static moment | 49.4 kg·m | 49.9 kg·m | 56.5 kg·m (+14 %) | 60.7 kg·m (+23 %) |
| Flap, rotating / 3P | 2.87 | 2.48 | 2.52 | 3.28 |
| Tip deflection (clearance 0.93 m) | 0.045 m | 0.064 m | 0.049 m | 0.036 m |
| Fatigue use | 0.13 | 0.23 | 0.68 | 0.65 |
| Carbon | caps | planks | 2.9 kg strips, 5 mm max | none |
| Root | 12 × M16 inserts, PCD 245 | same | **16 × M16 glued-in studs, 288 mm, PCD 240** | same |
| Aerodynamics | as designed | as designed | as designed | Cp −1.5 to −3 % (doc 33 estimate) |
| Mould | yes | no | no | no |
| Moisture / freeze-thaw risk | low | low (closed-cell core) | **medium**: needs intact sheath | medium |

Consequences for the rest of M8 if the hybrid were chosen: the SLM and aeroelastic loads that depend on mass (shutdown edgewise, overspeed centrifugal, gravity fatigue on the hub) rise by roughly the 14 % static moment increase. The pitch cylinder sees more blade inertia, and the hub root flange drilling changes to 16 studs. None of this is a showstopper, but the doc 35/37 load set would have to be rerun with the real blade mass before any release.

## 5. Recommendation

1. **The realistic ceiling for our in-house carved wooden blade is about Ø12 m** (5.4 m blade, about 117 kg as a hybrid). That matches the largest commercial solid-wood small turbine on the market (EAZ Twelve). Bigger is possible, but only as a moulded veneer/LVL blade from a specialist line. That loses the reasons to choose wood, and above Ø16 m the turbine leaves small-wind certification.
2. **M8 Ø8.0 m can be wooden**: carved Douglas fir with carbon strips, 37.6 kg. It is not a better product blade than the doc 41 foam-core blade, which is lighter, carries no moisture risk, and also needs no mould. So the engineering recommendation stays foam core for M8.
3. **When wood makes sense:** if a wooden, recyclable blade is wanted as a sales argument, or as a quick first prototype set made with tools we already have. In that case build one hybrid set, run the doc 33 test programme (coupons at 12/18 % moisture and −30 °C, stud pull-out after cold cycling, full-blade static and fatigue test, two winters on a coastal site), and use stainless or coated studs with a sealed root end.

## 6. Limits of this study

- Geometric similarity from M8 is a simplification. A real Ø12 m turbine would have a different TSR, rpm and load set. The results show the trend and the order of magnitude, not a design.
- Loads are scaled; they were not rerun with the wooden blade masses in the SLM and aeroelastic models.
- The carved and hybrid builds do not check local buckling of the hollowed wood wall. The wall was scaled with size (15 mm × s), which is conservative for mass.
- Wood properties are published wood-epoxy data (doc 33), not tests of our own supply.
- The market facts are from public sources (EAZ, Voodin, NASA reports); EAZ's blade mass and rotor speed are not published.

## Sources

- NASA/OSTI, *Fabrication of low-cost Mod-0A wood-composite wind-turbine blades*: https://www.osti.gov/biblio/6218609 and NTRS 19830010974
- Gougeon Brothers / Epoxyworks, *Decades of Epoxy Technology* (4,300 blades, 10–70 ft, 1979–1993): https://www.epoxyworks.com/decades-of-epoxy-technology/
- EAZ Twelve data: https://en.wind-turbine-models.com/turbines/2044-eaz-wind-eaz-twelve ; Low-tech Magazine / Resilience, *Reinventing the small wind turbine* (2019): https://solar.lowtechmagazine.com/2019/06/small-wooden-wind-turbines.html
- Kongsted Møllen wood blades: https://en.wind-turbine-models.com/turbines/197-kongsted-kongsted-m-llen-wood-blades
- Voodin Blade Technology: https://electrek.co/2024/05/03/german-startup-pioneering-recyclable-wooden-wind-turbine-blades/ ; https://interestingengineering.com/innovation/worlds-first-wooden-blade-factory
