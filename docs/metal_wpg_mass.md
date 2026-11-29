# Metal WPG: realistic values

The WPG part of ISSUES.md, "Metal: realistic values, one gearbox type at a time" (after SSPG,
[metal_sspg_mass.md](metal_sspg_mass.md), and CPG, [metal_cpg_mass.md](metal_cpg_mass.md)). Every
change is metal only: the values are in `wpg_params.json`, `wpg_metal_design_parameters`; 3dp
results and the CAD files are bit-identical, and metal has no CAD model.

Numbers are metal, re-optimised at 15, 20, 30 and 40:1 for U8_Lite and MN8014 (WPG has no design
at 10:1 for either motor).

## Status

- **M1 done (2026-11-29): planet bearings and rim check**, as in CPG. The planets keep the 3dp
  layout: two 8 × 12 × 3.5 mm bearings (MR128) per planet, one in each planet gear, about 1 g
  each (what the mass model already counts). Metal changes:
  - The planet hole is the bearings' 12 mm outer diameter (`planet_bore` 10 → 12).
  - New rim check (`planet_min_rim_tooth_heights` 1.2, `planetHoldsBearingConstraint` on
    `wolfromPlanetaryGearbox`): the root circle of **both** planet gears must hold the 12 mm
    bearing with a rim of 1.2 tooth heights. At module 0.5 each gear needs at least 32 teeth.
    3dp has no check (null).
  - Where the gears stay the same, 9–25 g lighter (the larger hole). Where the old gear set
    can't hold the bearing the optimiser picks another one: U8_Lite 15:1 1,089 → 1,142 g
    (40/56/32), MN8014 20:1 1,450 → 1,473 g (45/40/30, module 0.6). U8_Lite 20:1 (golden)
    1,238 → **1,229 g**, same gears.
  - Known limit (not checked): the planet carrier carries no torque, so each planet is pushed
    one way at the big gear and the other way at the small gear, and each of its two bearings
    takes about the small-ring tooth force: about 320–620 N for U8_Lite and 360–1,100 N for
    MN8014 at peak torque (final designs), against a static rating of roughly 270 N per MR128.
- **M2 done (2026-11-29): motor-to-case gap** (`clearance_motor_and_case_min`) 5 → **2 mm**, as in
  SSPG and CPG: a machined case bore is concentric with the motor mount. 3dp keeps 5 mm.
  - The case is 6 mm smaller in diameter (U8_Lite 111.6 → 105.6 mm over the mounting ears, MN8014
    112.3 → 106.3 mm) and 17–18 g lighter, with the same gears and width. U8_Lite 20:1
    1,229 → **1,211 g**.
- **M3 done (2026-11-29): plates**, as in SSPG and CPG: secondary carrier (`sec_carrier_thickness`,
  aluminium) 5 → **3 mm**, sun hub (`sun_coupler_hub_thickness`, steel) 4 → **3 mm**; the output
  bearing retainer stays 2 mm. 3dp keeps 5 / 4 / 2 mm.
  - The housing step `case_dist` (6.5 → 3.5 mm) and the sun are shorter: the actuator is **3 mm
    narrower** and 46–51 g lighter, with the same gears. U8_Lite 20:1 1,211 → **1,160 g**,
    72.49 → 69.49 mm.
- **M3b done (2026-11-29): planet carrier** (`carrier_thickness`, aluminium) 6 → **4 mm**; WPG only
  (SSPG and CPG have no such plate setting). It sets the carrier mass, the small ring's wall round
  the carrier and the actuator width. 3dp keeps 6 mm.
  - **2 mm narrower** and 25–28 g lighter, with the same gears. U8_Lite 20:1 1,160 → **1,132 g**,
    69.49 → 67.49 mm.
- **M4 done (2026-11-29): motor case**, as in SSPG and CPG: case wall (`Motor_case_thickness`)
  2.5 → **2 mm** and base plate (`base_plate_thickness`) 4 → **2.5 mm**, machined aluminium; the
  case mounting surface stays 4 mm. 3dp keeps 2.5 / 4 / 4 mm.
  - The case is 1 mm smaller in diameter and the actuator 1.5 mm narrower; 44–47 g lighter with
    the same gears. U8_Lite 20:1 1,132 → **1,088 g**, 67.49 → 65.99 mm.
- **M4b done (2026-11-29): gearbox housing wall** round the big ring (`gearbox_casing_thickness`)
  4 → **2 mm**, machined aluminium as the motor case wall; WPG only. It is the spacer wall's
  thickness and half of it is in the output bearing holder's height; only the mass model uses it
  (not the CAD file). 3dp keeps 4 mm.
  - 26–45 g lighter with the same gears and width. U8_Lite 20:1 1,088 → **1,059 g**.
- **M7 done (2026-11-29): ring walls**, as in SSPG and CPG: both ring gears' walls from the pitch
  circle are max(**3 mm**, 1.25 × module + 1.2 × 2.25 × module), each with its own module (3 mm up
  to module 0.76, 3.95 mm at 1.0, 4.74 mm at 1.2). No module is rejected. 3dp keeps its walls
  (`ring_min_rim_tooth_heights` null). `getRingWallBigMM()` / `getRingWallSmallMM()` on
  `wolfromPlanetaryGearbox`. Metal values: `ringRadialWidthMMBig` and `ringRadialWidthMMSmall`
  5 → 3 (the floor), `ring_min_rim_tooth_heights` 1.2.
  - **Small ring (the output):** it carries the output bearing on its outside, so its outer
    diameter is the bearing bore needed. 3dp: pitch + 2 × (module + 4 mm); metal: pitch + 2 ×
    the rule wall, 3 mm thinner at module 0.5. Where that brings the ring to 76.2 mm or less the
    catalogue's thin 76.2 × 88.9 × 6.35 mm bearing (70 g) replaces the 80 × 100 × 10 mm one (151 g).
    The thin bearing's load rating is lower; not checked (as the pin load).
  - **Big ring:** the mass model's ring reaches the output bearing's bore + 6 mm; metal also keeps
    it at least pitch + 2 × the rule wall (with a small bearing it could be thinner, or negative).
    The CAD values still use the fixed `ring_radial_thickness` (3 mm in metal).
  - **Max-diameter rule:** `ringRadialWidthMMBig` 3 allows a 4 mm larger big ring (U8_Lite 77.1 →
    81.1 mm); the motor case stays motor + 2 × gap.
  - U8_Lite 20:1 1,059 → **902 g** (same gears, 76.2 mm bearing). U8_Lite 15–40:1 and MN8014
    15:1 and 40:1 are 28–195 g lighter.
  - **MN8014 20:1 and 30:1 get heavier** (1,297 → 1,467 g, 1,427 → 1,568 g): the wider
    max-diameter rule lets in module-0.6 sets (63/35/28 and 54/39/33, big ring 79.8 and
    79.2 mm) whose small ring needs the 85 × 110 × 13 mm bearing (263 g). The optimiser's cost
    counts 1 mm of planet width as 200 g, and these sets are 2.7 mm narrower. With the cost
    weights chosen for later (ISSUES.md, "Optimiser cost weights") the lighter set wins (45/40/30
    module 0.6 at 20:1, 1,224 g).
- Not doing: M5 (print clearances), M6 (walls round bolts), M8 (smallest module), as for SSPG and
  CPG. **WPG metal is done.**

## Results

Metal mass (g), re-optimised after each step (`wpg_sweep` in the session scratchpad; the golden
case is U8_Lite 20:1).

| Step | U8 15:1 | U8 20:1 | U8 30:1 | U8 40:1 | MN 15:1 | MN 20:1 | MN 30:1 | MN 40:1 |
|---|---|---|---|---|---|---|---|---|
| dev | 1,089 | 1,238 | 1,261 | 1,330 | 1,390 | 1,450 | 1,626 | 1,742 |
| M1 | 1,142 | 1,229 | 1,251 | 1,316 | 1,376 | 1,473 | 1,608 | 1,717 |
| M2 | 1,124 | 1,211 | 1,233 | 1,299 | 1,358 | 1,455 | 1,590 | 1,699 |
| M3 | 1,079 | 1,160 | 1,186 | 1,250 | 1,312 | 1,404 | 1,542 | 1,650 |
| M3b | 1,053 | 1,132 | 1,159 | 1,223 | 1,287 | 1,376 | 1,515 | 1,623 |
| M4 | 1,009 | 1,088 | 1,115 | 1,179 | 1,241 | 1,330 | 1,469 | 1,577 |
| M4b | 982 | 1,059 | 1,085 | 1,147 | 1,209 | 1,297 | 1,427 | 1,533 |
| M7 | **936** | **902** | **922** | **981** | **1,171** | **1,467** | **1,568** | **1,337** |

- U8_Lite: 153–339 g lighter; MN8014 15:1 and 40:1: 219 and 405 g lighter; MN8014 20:1 and 30:1
  +17 g and −58 g (see M7).
- Case 7 mm smaller in diameter (U8_Lite 111.6 → 104.6 mm, MN8014 112.3 → 105.3 mm over the
  mounting ears); 6.8–9.2 mm narrower (U8_Lite 72.3–74.5 → 65.5–68.0 mm).
