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
    takes about the small-ring tooth force: about 320–620 N for U8_Lite and 560–1,100 N for
    MN8014 at peak torque, against a static rating of roughly 270 N per MR128.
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
