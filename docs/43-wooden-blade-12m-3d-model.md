# Detailed 3D Model of the Ø12 m Wooden Blade (NW12)

Status: **for review** · 2026-11-14 (Martin: "Ok can create a detailed 3d model for the blades for the 12m rotor")
Owner: Category 2 (Rotor and blades), Category 10 (Manufacturing)
Builds on: [42 – Largest wooden blades](42-largest-wooden-blades.md) (Ø12 m hybrid build), [33 – Timber blades](33-timber-blades.md)
CAD: [`cad/blade_wood12/`](../cad/blade_wood12/) — `model12.py` (STEP/STL), `drawings12.py` (D01, D02, station table), `viewer12.py` (3D viewer page). Station input: `analysis/timber_size/geom12.py` → `results/blade12_hybrid.json`.

## Summary

The blade is the doc 42 hybrid sized for a Ø12 m rotor: **carved Douglas fir with pultruded carbon strips**, 5.4 m long, max chord 737 mm, root Ø414 mm with 22 × M20 glued-in studs. The CAD model is split into the parts a workshop would make: two hollowed half-blanks, two carbon strips, the studs, the root bulkhead, the lightning system, the balance chamber and the leading-edge protection. All solids are valid and exported as STEP and STL.

**Mass from the CAD: about 150 kg per blade**, against 116.9 kg in the doc 42 sizing. The difference is almost all **root studs: 25.5 kg of steel**, where doc 42 had allowed 2.5 kg. The wood, carbon and sheath agree with the sizing within a few percent. The studs are the first thing to optimise (§5).

| Part | Code | Volume | Mass |
|---|---|---|---|
| Upper half-blank, carved Douglas fir lamellae, hollowed | W1 | 79.5 dm³ | 49.1 kg |
| Lower half-blank, same | W2 | 67.4 dm³ | 41.7 kg |
| Pultruded carbon strip, suction side | C1 | 2.7 dm³ | 4.6 kg |
| Pultruded carbon strip, pressure side | C2 | 2.6 dm³ | 4.6 kg |
| 22 × M20 glued-in root studs, 400 mm embedded | S1 | 3.2 dm³ | 25.5 kg |
| GRP root bulkhead with cable gland | B1 | 0.5 dm³ | 1.0 kg |
| Lightning tip receptor block and discs | L1 | 0.2 dm³ | 1.4 kg |
| 50 mm² copper down conductor | L2 | 0.6 dm³ | 2.3 kg |
| Balance cartridge (lead shot) at 0.70 R | P1 | 0.1 dm³ | 0.7 kg |
| PU leading-edge protection | E1 | 0.3 dm³ | 0.3 kg |
| Glass sheath 2 × 300 g/m² + PU topcoat (12.7 m², not modelled as a solid) | — | — | 18.3 kg |
| **Total** | | | **150 kg** |

![D01](../cad/blade_wood12/out/D01-planform.png)

## 1. Geometry

- **Rotor** Ø12.0 m, M8 blade scaled by 1.5 (TSR 5.5, tip speed 55 m/s, 87 rpm rated). Root face at r = 600 mm, tip at r = 6,000 mm.
- **Frame** used in every file: Z along the span (root face at Z = 600), X chordwise with the **pitch axis at X = 0** (30 % chord on the aerofoils, the root circle centred on it), leading edge towards −X, Y = thickness with the suction side +Y. Twist is applied about the pitch axis. Units mm.
- **Planform** from the BEM design (chord 414 → 737 → 354 mm), **thickness** from the doc 42 distribution (circle at the root, 37 % at max chord, 18 % at the tip), **twist** 20° inboard to 1.2° at the tip. Aerofoils are cambered NACA-4-digit-class sections (3 % camber outboard, fading to zero on the thick inboard sections), with a 3 mm blunt trailing edge. The production aerofoil family (DU / NACA 63-4xx, doc 03) replaces them when the polars are settled; the structure does not change.
- The full cutting table is in [`NW12-stations.csv`](../cad/blade_wood12/out/NW12-stations.csv): chord, t/c, thickness, twist, leading-edge position, wall, carbon thickness and cavity chord at 30 radii.

## 2. Construction

![D02](../cad/blade_wood12/out/D02-sections.png)

1. **Half-blanks W1/W2.** Each half is glued up from 25 mm Douglas fir lamellae, laid flat (parallel to the chord line), scarf-joined 1:12 along the span. The two halves meet on the chord line (glue line G1). Each half is CNC carved on the outside and hollowed on the inside:
   - **root block** r 600–1,005: 90 mm wall around a Ø234 bore, for the studs;
   - **hollow zone** r 1,005–5,550: 22.5 mm wall (from doc 42), cavity following the aerofoil;
   - **solid tip** r 5,550–6,000: too thin to hollow, and it carries the receptor block.
2. **Carbon strips C1/C2.** Pultruded carbon, 0.25 c wide on the spar zone (0.175–0.425 c, centred on the pitch axis), one per face, r 1,140–4,700. Thickness steps from 5.0 mm to 7.5 mm near the root and tapers to 0.5 mm, in 0.5 mm plies with 1:50 drops. They are bonded into pockets routed into the outer face, flush, under the sheath.
3. **Root studs S1.** 22 × M20 threaded studs, 8.8 or stainless A4-80, glued with thickened epoxy into Ø24 holes 400 mm deep on PCD 360, protruding 70 mm into the hub flange. No stud sits on the glue line (the pattern is offset half a pitch). The edge distance to the outer surface is only 15 mm; this must be confirmed in the root-joint test of doc 33 §5 or the root enlarged.
4. **Root bulkhead B1.** 12 mm GRP plate bonded into the bore at r 613–625. It seals the cavity from the hub and carries the cable gland for the down conductor.
5. **Lightning L1/L2.** Stainless receptor block at r 5,750 in the solid tip, with Ø30 receptor discs flush on both faces. A 50 mm² copper down conductor runs along the pitch axis through the cavity to the root bulkhead and on to the hub earth path.
6. **Balance chamber P1.** At 0.70 R (r 4,200), a lead-shot cartridge sits on the pitch axis inside the cavity, filled through a Ø60 sealed hatch on the pressure side. It is used to match the static moments of the three blades and to rebalance after moisture drift (doc 33 §3).
7. **Drain.** Ø6 hole on the pressure side near the trailing edge at r 5,500, the lowest point of the cavity when the blade points down. It lets condensate out of the cavity.
8. **Leading-edge protection E1.** PU shell, 0.8 mm, over the leading 8 % of chord on the outer 50 % of the span, on top of the sheath.
9. **Sheath and finish.** 2 × 300 g/m² glass/epoxy under vacuum bag over the whole blade, fairing, PU topcoat (doc 33 §4).

## 3. Files

| File | Content |
|---|---|
| `NW12-000_wood_blade_assembly.step` | Full assembly with named, coloured parts (project files only, zipped) |
| `NW12_<part>.step` / `.stl` | Each part on its own |
| `D01-planform.png` | Planform, thickness view, twist / carbon / wall distribution, positions of hatch, drain, receptor and LEP |
| `D02-sections.png` | Sections A–F with lamellae, glue line, cavity, carbon strips and studs |
| `NW12-stations.csv` | Cutting table |
| `NW12-viewer.html` | Interactive 3D viewer (part toggles, section cut, exploded halves) |
| `parts12.json` | Volumes, masses and the model checks |

**Model checks** (`parts12.json`): every solid is valid; the two halves do not overlap; the carbon strips lie completely inside the blade outline (2.65 dm³ of 2.65 dm³ on each face). Every loft is ruled between 36 closely spaced stations (40–200 mm apart). A smooth loft through the same sections oscillated by up to ±40 mm between stations, so it was not used.

## 4. Mass and what it means

| | Doc 42 sizing | CAD (this doc) |
|---|---|---|
| Wood | ≈ 91 kg | 90.8 kg |
| Carbon | 9.4 kg | 9.2 kg |
| Sheath, topcoat, LEP | ≈ 14 kg | 18.6 kg |
| Root studs and fittings | 2.5 kg | 26.5 kg (studs + bulkhead) |
| Lightning, balance | — | 4.5 kg |
| **Blade** | **116.9 kg** | **150 kg** |

The studs sit at r ≈ 0.8 m, so they add little static moment (about +20 kg·m, from 274 to about 295 kg·m), but they add to the rotor mass and to every hub load that depends on it. A Ø12 m machine would be a new, larger turbine, so its hub and loads would be sized around this blade anyway.

## 5. Next steps if this blade goes further

1. **Lighter root.** Waisted studs (shank turned down to the thread core over the bonded length, as Gougeon did) or bonded steel sleeves with an internal M20 thread would save 8–12 kg and improve stud fatigue.
2. **Production aerofoils.** Swap the placeholder sections for the chosen DU / NACA 63-4xx family; the loft accepts any coordinate file.
3. **Root FE and test.** A local model of the root block (15 mm edge distance, glue line between the stud rows) and the stud pull-out test of doc 33 §5.
4. **CAM.** The STEP halves are ready for CAM; the router needs a 6 m bed and 300 mm Z travel at the root.

## 6. Limits

- The structure is the doc 42 hybrid scaled from M8 by similarity. A real Ø12 m turbine needs its own load set before this blade is released.
- Aerofoils are representative, not final.
- The sheath, topcoat and glue lines are counted in the mass but not modelled as solids.
