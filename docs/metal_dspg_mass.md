# Metal DSPG: realistic values

The DSPG part of ISSUES.md, "Metal: realistic values, one gearbox type at a time" (after SSPG,
[metal_sspg_mass.md](metal_sspg_mass.md), CPG, [metal_cpg_mass.md](metal_cpg_mass.md), and WPG,
[metal_wpg_mass.md](metal_wpg_mass.md)). Every change is metal only: the values are in
`dspg_params.json`, `dspg_metal_design_parameters`; 3dp results and the CAD files are
bit-identical, and metal has no CAD model.

Numbers are metal, re-optimised at 15, 20 and 30:1 for U8_Lite and MN8014. DSPG finds no design
above about 30:1 for either motor, in 3dp too; that limit is older than this work and not looked at
here.

## Status

- **M1 done (2026-11-29): planet bearings and rim check**, both stages, as in SSPG (option A; the
  user's pick over keeping two MR128 with a 12 mm hole, as in CPG, which saved only ~13 g and kept
  8 mm planets):
  - One 8 × 16 × 5 mm bearing (NSK 688, 4.02 g) per planet instead of two 8 × 12 × 3.5 mm
    (MR128, ~1 g each): `planet_bearings_per_planet` 2 → 1, `planet_bearing_width1/2` 3.5 → 5,
    `planet_bearing_OD1/2` 12 → 16, `planet_bearing_mass_kg` 0.001 → 0.00402.
  - The smallest planet width is the bearings' width: 8 → **5 mm**. The gear stress needs only
    1.5–6.6 mm, so most planets now sit at 5 mm.
  - The planet hole is the bearing's 16 mm outer diameter (`planet_bore1/2` 10 → 16).
  - New rim check (`planet_min_rim_tooth_heights` 1.2, `planetHoldsBearingConstraint`, each
    stage's planets): the planet's root circle holds the 16 mm bearing with a rim of 1.2 tooth
    heights. At least 40 teeth at module 0.5, 35 at 0.6, 31 at 0.7. 3dp has no check (null).
  - Narrower (3–6 mm), but the bigger planets force larger stages at low ratios: U8_Lite 15:1
    1,181 → 1,310 g, MN8014 15:1 1,429 → 1,590 g, MN8014 20:1 1,618 → 1,724 g; lighter at 30:1
    and at U8_Lite 20:1 (golden): 1,241 → **1,200 g**, 25/32/89 + 26/31/88 at module 0.7.
    The later steps bring every case below where it started.
  - Known limit (not checked): the peak pin load per planet (twice the tooth force) on the final
    designs is about 150–390 N in stage 1 and 650–1,970 N in stage 2, against the 688's static
    rating of 710 N: stage 1 fits, stage 2 is over in every case.
- **M2 done (2026-11-29): motor-to-case gap** (`clearance_motor_and_case_min`) 5 → **2 mm**, as in
  SSPG: a machined case bore is concentric with the motor mount. 3dp keeps 5 mm.
  - The case is 6 mm smaller in diameter, 37–38 g lighter with the same gears. U8_Lite 20:1
    1,200 → **1,163 g**.
- **M3 done (2026-11-29): plates**, as in SSPG: both secondary carriers (`sec_carrier_thickness1/2`,
  aluminium) 5 → **3 mm**, sun hub (`sun_coupler_hub_thickness1`, steel; DSPG has one) 4 → **3 mm**;
  the output bearing retainers stay 2 mm. 3dp keeps 5 / 5 / 4 mm.
  - **5 mm narrower** (stage 1: carrier and hub; stage 2: carrier), 62–83 g lighter with the same
    gears. U8_Lite 20:1 1,163 → **1,095 g**.
- **M4 done (2026-11-29): motor case**, as in SSPG: wall (`Motor_case_thickness`) 2.5 → **2 mm**,
  base plate (`base_plate_thickness`) 4 → **2.5 mm**; the mounting surface stays 4 mm.
  - The case is 1 mm smaller and the actuator 1.5 mm narrower, 46–49 g lighter. U8_Lite 20:1
    1,095 → **1,049 g**.
- **M7 done (2026-11-29): ring walls**, as in SSPG, for each stage with its own module: from the
  pitch circle, max(**3 mm**, 1.25 × module + 1.2 × 2.25 × module), i.e. 3 mm up to module 0.76,
  3.95 mm at 1.0. No module is rejected. 3dp keeps the fixed 5 mm for both
  (`ring_min_rim_tooth_heights` null).
  - Before, one `ring_radial_thickness` served both stages. Now each stage's wall
    (`getRingWallMM(stage)`, `ring_radial_thickness1/2`) goes to its ring's CAD values, its mass
    and, for the stage-2 ring, the stage 1–2 mounting. `a1_ring_radial_thickness` and
    `a2_ring_radial_thickness` are per-stage formulas, no longer one value written twice.
  - The max-diameter rule uses the 3 mm wall (2 mm more ring room on each side); a per-stage
    ring-fits check (`ringFitsConstraint`) keeps each ring with its real wall inside the limit.
  - 26–67 g lighter; U8_Lite 15:1 and 30:1 and MN8014 30:1 pick other gear sets. U8_Lite 20:1
    1,049 → **993 g**.
- Not doing: M5 (print clearances), M6 (walls round bolts), M8 (smallest module), as for SSPG.
  DSPG has no planet carrier or gearbox housing wall setting, so WPG's M3b and M4b don't apply.
  **DSPG metal is done.**

## Results

| Metal, g | U8 15:1 | U8 20:1 | U8 30:1 | MN 15:1 | MN 20:1 | MN 30:1 |
|---|---|---|---|---|---|---|
| dev | 1,181 | 1,241 | 1,601 | 1,429 | 1,618 | 1,929 |
| M1 | 1,310 | 1,200 | 1,524 | 1,590 | 1,724 | 1,811 |
| M2 | 1,273 | 1,163 | 1,487 | 1,552 | 1,686 | 1,774 |
| M3 | 1,200 | 1,095 | 1,424 | 1,469 | 1,616 | 1,710 |
| M4 | 1,154 | 1,049 | 1,378 | 1,421 | 1,568 | 1,662 |
| M7 | **1,128** | **993** | **1,341** | **1,362** | **1,501** | **1,609** |

| Actuator width, mm | U8 15:1 | U8 20:1 | U8 30:1 | MN 15:1 | MN 20:1 | MN 30:1 |
|---|---|---|---|---|---|---|
| dev | 89.05 | 89.05 | 93.05 | 93.50 | 95.50 | 100.44 |
| M7 | 80.55 | 76.55 | 81.69 | 84.00 | 86.00 | 90.01 |

In all, 53–320 g lighter (U8_Lite 20:1 1,241 → 993 g), 7 mm smaller in diameter over the
mounting ears (U8_Lite 111.6 → 104.6 mm) and 8.5–12.5 mm narrower. The 15:1 designs save least:
the 16 mm planet bearing needs large planets, and a 15:1 two-stage gearbox has low stage ratios.
