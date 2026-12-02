# Metal INWPG: realistic values

This is the INWPG part of ISSUES.md, "Metal: realistic values, one gearbox type at a time". It follows SSPG, CPG,
WPG, DSPG, INDSPG and INSSPG; see [metal_wpg_mass.md](metal_wpg_mass.md) for the outrunner version. It covers
both variants (dependent and independent), with the same values.

Every value change is metal only. The values are in the new blocks `inwpg_dependent_metal_design_parameters`
(in `inwpg_params_dependent.json`) and `inwpg_independent_metal_design_parameters` (in
`inwpg_params_independent.json`). Every new key also has a 3dp value that reproduces today's formula (null or
today's number). The 3dp results and the CAD files are bit-identical, and metal has no CAD model.

All numbers are metal and re-optimised: RI100 and RI80 at 15, 20 and 30:1. RI100 20:1 is the golden case.

## Where the metal mass was (RI100 20:1)

INWPG had no metal block, so "metal" meant the 3dp design values with steel gears and an aluminium structure.

- **Dependent, 1,674 g** (motor 500 g):
  - Gearbox housing 281 g.
  - Motor case 167 g. Its base plate alone is 100 g: a full disc, 4 mm thick.
  - 70 × 90 × 10 mm output bearing, 134 g.
  - Planets 125 g.
  - Small-ring housing 82 g.
- **Independent, 1,802 g:**
  - Housing 255 g.
  - Motor case 158 g.
  - 75 × 95 × 10 mm output bearing, 149 g.
  - Solid steel sun 134 g.
  - Rotor-top bearing holder 119 g.

One key, `motor_case_thickness` (dependent 4 mm, independent 3.5 mm), sets the case wall, the base plate and
the case mounting plate. The rings had 3dp walls: module + 5 mm (big ring) and module + 4 mm (small ring),
each inside a 5 mm housing wall.

## Steps

- **M1: planet bearings and rim check (option C10).**
  - **Bearings:** two 5 × 10 × 4 mm bearings (MR105, 1.2 g each) per planet, one in each planet gear, on the
    5 mm pin. Before, the model had two 8 × 12 × 3.5 mm MR128 counted at 1 g each.
  - **Bearing keys, metal values:** `planet_bearing_OD` 10, `planet_bearing_ID` 5 (the carrier's pin shafts
    follow), `planet_bearing_width` 4. The new `planet_bearing_mass_kg` is 3dp 0.001, metal 0.0012.
  - **Width floor:** each planet gear's smallest width is now 4.5 mm (it was 4 mm).
  - **Planet hole:** it is the bearing's 10 mm outer diameter (new `planet_bore`: 3dp null keeps
    8 + 1.5 = 9.5 mm). The 3dp hole is still smaller than the MR128; that is left as it is.
  - **Rim check** (`planet_min_rim_tooth_heights` 1.2, `planetHoldsBearingConstraint`): it applies to both
    planet gears, each with its own module: module × (Np − 2.5) ≥ 10 + 2 × 1.2 × 2.25 × module.
  - **Why C10 and not MR128:** the 12 mm MR128 (option C12, as WPG) left no design at RI80 20:1 and
    RI100 15:1. C10 keeps both.
  - **RI100 20:1:** dependent 1,674 → **1,662 g** (same set). For the independent, 54/30/24 m0.6 fails the
    rim check, so it moves to 63/35/28 m0.5 n7: 1,802 → **1,784 g**.
  - **RI100 15:1 gets heavier:** dependent **+71 g**, independent **+95 g**. Dev's optimum there was
    24/30/18 m0.8. Its 18-tooth small planet has a 12.4 mm root circle, which cannot hold a 10 mm bearing
    plus the rim (that needs 14.3 mm). Dev allowed that set only because the bearing was never checked to
    fit: the model put a 12 mm MR128 into it. The next sets that hold their bearings are 36/54/30 m0.5
    (dependent) and 50/45/30 m0.5 (independent). The user accepted this, with the 1.2 rim factor that every
    type uses. After all the steps, 15:1 is still 307 g (dependent) and 298 g (independent) lighter than dev.
  - **RI80 20:1:** it moves to 28/44/28 m0.5, 54 g lighter (dependent) and 114 g lighter (independent).
  - **Known limit (not checked): the MR105 load rating.**
    - The carrier floats, so each planet bearing carries about the small-ring tooth force.
    - At peak torque (with the service factor) that is about 1,650 N on dependent RI100 20:1, 1,210 N on RI80
      20:1 and 670 N on independent RI100 20:1.
    - An MR105's static rating is roughly 0.17 kN; check the datasheet before relying on that number. The
      MR128's is roughly 0.27 kN.
    - Neither bearing carries the peak load: this is a modelling limit for the mass, not a sized pin bearing.
- **M3 and M3b: plates.**
  - Secondary carrier 6 → **3 mm**, sun hub 5 → **3 mm**, planet carrier 7 → **4 mm** (as WPG's M3b), all
    aluminium. 3 mm narrower (the carrier is not in the width).
  - With the thinner plates, the dependent mass model's case mounting step (`case_mounting_structure_height`)
    would be negative: −2.25 mm on RI100, a negative volume (plan bug 4). Metal clamps it at
    `case_mounting_structure_min_height` = 0; 3dp is null, so its step (+2.75 mm) is unchanged.
  - RI100 20:1 → **1,593 / 1,689 g** (dependent / independent).
- **M4: case wall and plates.** `motor_case_thickness` → **2 mm**, one key for the wall, the full base plate and
  the case mounting plate (no separate base-plate key). The independent rotor-top bearing holder also
  shrinks, because it reaches the case OD. 2 mm narrower (dependent) and 1.5 mm narrower (independent).
  RI100 20:1 → **1,456 / 1,588 g**.
- **M4b: gearbox housing wall.** `ring_gearbox_casing_thickness` 5 → **2 mm**, as WPG's M4b. This key is the wall
  round ring gear 1, the casing top and the case mounting step, and half of it is in the output-bearing
  holder's height. It is not in the width. RI100 20:1 → **1,402 / 1,539 g**.
- **M7: ring walls.**
  - **Rule:** each ring's wall from the pitch circle is max(**3 mm**, 1.25 × module + 1.2 × 2.25 × module),
    with that ring's module. That is 3 mm up to module 0.76 and 4.74 mm at module 1.2. One
    `getRingWallMM(module, floor)` on the gearbox class serves both rings.
  - **Keys:** `ringRadialWidthMMBig` 5 → 3 and `ringRadialWidthMMSmall` 4 → 3; in metal these are the floor,
    measured from the pitch circle. `ring_min_rim_tooth_heights` is 1.2; 3dp is null and keeps module + 5 /
    module + 4.
  - **Output bearing:** the small ring's wall sets the output bearing's bore. RI80 drops to 60 × 78 mm and
    RI100 30:1 to 70 × 90 mm. The independent RI100 golden case also drops to 70 × 90 mm (it was 75 × 95).
  - **Ring-fits check:** INWPG's max-diameter rule limits only the big ring's pitch circle. A metal-only
    `ringFitsConstraint` keeps the big ring's outer diameter within that limit + 2 × `ring_fits_wall_MM`
    (5 mm, the 3dp big-ring wall). The metal wall is at most 4.74 mm, so it does not bind.
  - RI100 20:1 → **1,340 / 1,454 g**. No width change.
- **T: thin output bearing.**
  - **Rule:** the bearing round the small ring is the lightest catalogue bearing whose bore is at most
    `output_bearing_bore_slack_MM` (**11 mm**) over the required bore (`lightest_bearing_by_id`). 3dp is null:
    the smallest bore that fits.
  - **RI100:** this is the thin 76.2 × 88.9 × 6.35 mm (70 g) instead of 70 × 90 × 10 (134 g), and 3.65 mm
    narrower. The wider sleeve between the ring and the bearing is in the mass model. RI80 keeps 60 × 78 × 10.
  - The thin bearing has a lower load rating; this is not checked.
  - RI100 20:1 → **1,266 / 1,382 g**.
- **Not doing:**
  - H, the hollow independent sun: −82 g on independent RI100, but it needs a CAD look at how the sun is
    coupled.
  - M2: not applicable. The motor case bore is the stator OD, so there is no gap key.
  - M5, M6, M8.
  - Bugs 5 and 7, and the shared 25 × 32 × 4 catalogue row. These are logged in ISSUES.md.

## Results

Each cell is metal mass (g) / actuator width (mm). RI80 15:1 has no design in dev or after any step, in either
variant.

| Case | dev | M1 | M3+M3b | M4 | M4b | M7 | T |
|---|---|---|---|---|---|---|---|
| dep RI100 15:1 | 1,556 / 62.3 | 1,627 / 65.5 | 1,555 / 62.5 | 1,418 / 60.5 | 1,371 / 60.5 | 1,323 / 60.5 | **1,249 / 56.8** |
| dep RI100 20:1 | 1,674 / 68.3 | 1,662 / 68.3 | 1,593 / 65.3 | 1,456 / 63.3 | 1,402 / 63.3 | 1,340 / 63.3 | **1,266 / 59.6** |
| dep RI100 30:1 | 1,828 / 70.8 | 1,810 / 70.8 | 1,743 / 67.8 | 1,603 / 65.8 | 1,546 / 65.8 | 1,435 / 65.8 | **1,362 / 62.1** |
| dep RI80 20:1 | 1,403 / 71.6 | 1,349 / 72.1 | 1,298 / 69.1 | 1,193 / 67.1 | 1,144 / 67.1 | 1,089 / 67.1 | **1,089 / 67.1** |
| dep RI80 30:1 | 1,499 / 74.2 | 1,480 / 74.2 | 1,428 / 71.2 | 1,323 / 69.2 | 1,268 / 69.2 | 1,148 / 69.2 | **1,148 / 69.2** |
| ind RI100 15:1 | 1,640 / 61.8 | 1,735 / 62.4 | 1,647 / 59.4 | 1,549 / 57.9 | 1,498 / 57.9 | 1,413 / 57.9 | **1,342 / 54.2** |
| ind RI100 20:1 | 1,802 / 62.5 | 1,784 / 62.6 | 1,689 / 59.6 | 1,588 / 58.1 | 1,539 / 58.1 | 1,454 / 58.1 | **1,382 / 54.4** |
| ind RI100 30:1 | 2,074 / 70.9 | 2,050 / 70.9 | 1,963 / 67.9 | 1,866 / 66.4 | 1,795 / 66.4 | 1,685 / 66.4 | **1,580 / 62.8** |
| ind RI80 20:1 | 1,578 / 74.0 | 1,464 / 71.6 | 1,403 / 68.6 | 1,325 / 67.1 | 1,268 / 67.1 | 1,207 / 67.1 | **1,207 / 67.1** |
| ind RI80 30:1 | 1,616 / 73.8 | 1,596 / 73.8 | 1,533 / 70.8 | 1,455 / 69.2 | 1,393 / 69.2 | 1,267 / 69.2 | **1,267 / 69.2** |

Gear sets after all steps:

| Case | 15:1 | 20:1 | 30:1 |
|---|---|---|---|
| dep RI100 | 36/54/30 m0.5 n4 | 18/36/21 m0.8 n3 | 20/32/24 m0.8 n4 |
| dep RI80 | – | 28/44/28 m0.5 n4 | 20/32/24 m0.7 n4 |
| ind RI100 | 50/45/30 m0.5 n5 | 63/35/28 m0.5 n7 | 45/50/40 m0.5 n5 |
| ind RI80 | – | 28/44/28 m0.5 n4 | 20/32/24 m0.7 n4 |

In all, metal INWPG is 307–494 g lighter (dependent RI100 20:1 −24 %, independent −23 %) and 4.5–8.7 mm narrower.

- **Against the plan** (which used MR128 for M1): the plan expected 1,265 / 1,380 g at RI100 20:1 with T, and
  1,087 / 1,206 g at RI80 20:1. The results are within 3 g.
- **Cost weights:** no case picked a heavier set because of the cost weights. The only heavier steps are the
  RI100 15:1 rim-check losses under M1 (above).
- **Cost tie:** on independent RI100 20:1, the 63-tooth-sun set ties on mass with 28/44/28 (plan); it wins on
  its narrower planets.
