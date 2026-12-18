# Metal INCPG: realistic values

The INCPG part of ISSUES.md, "Metal: realistic values, one gearbox type at a time" (after SSPG, CPG,
WPG, DSPG, INDSPG and INSSPG: [metal_insspg_mass.md](metal_insspg_mass.md)). Both variants, same values
unless noted. Every value change is metal only: the values are in `incpg_dependent_params.json` /
`incpg_independent_params.json`, `incpg_<variant>_metal_design_parameters`; every new key is also in
`incpg_3DP_design_parameters` with a value that keeps today's 3dp result. 3dp results and the CAD files
are bit-identical, and metal has no CAD model.

Numbers are metal, re-optimised for RI100 at 10:1 (the golden cases) and RI80 at 10:1.

## Where the metal mass was (RI100 10:1)

Dependent, 1,320 g (motor 500 g): the gearbox housing 216 g and the motor case 167 g. One key,
`motor_case_thickness` (4 mm), set the case wall, the 112 mm base plate (100 g alone), the
case-mounting plate and the wall round the stator top. Then the planets (89 g), the 55 x 72 x 9 mm
output bearing (81 g), the carrier (77 g, a solid disc filling the output bearing's bore) and the steel
sun (36 g). Independent, 1,423 g: housing 196 g, motor case 158 g (3.5 mm) and the rotor-top-bearing
holder (119 g, a 4.25 mm plate across the stator top).

## Steps

- **M1: planet bearings and rim check** (option C, as CPG and WPG):
  - The two 8 x 12 x 3.5 mm bearings (MR128, about 1 g each, as the mass model already counts) stay,
    one in each planet gear.
  - The planet hole is their 12 mm outer diameter: new key `planet_bore` (3dp 9.5 = today's
    `planet_bearing_ID + 1.5`, smaller than the bearing; metal 12).
  - New rim check (`planet_min_rim_tooth_heights` 1.2, `planetHoldsBearingConstraint`, both search
    paths): the root circle of **both** planet gears, each with its own module, holds the 12 mm bearing
    with a rim of 1.2 tooth heights. At module 0.5 each gear needs at least 32 teeth.
  - Width floor per gear (plan bug B2), metal only (`planet_width_floor_per_gear`, 3dp false): each
    planet gear is at least 3.5 + 0.5 = 4 mm wide whatever the other's width. Before, the floor applied
    only when the two widths together were under 8 mm, so the metal big planet was 3.43 mm wide while
    holding a 3.5 mm bearing.
  - RI80 keeps its gears and is 11 g lighter (the larger hole). At RI100 the floor lifts the big planet
    to 4 mm and the cost's planet-width term picks narrower, heavier sets: dependent 1,320 -> **1,331 g**
    (18/54/36/108), independent 1,423 -> **1,579 g** (21/63/42/126, a 60 mm output bearing).
  - Known limit (not checked): the peak pin load per planet (sun plus ring tooth force at the motor's
    peak torque) is about 650-840 N against the two MR128s' static rating of about 540 N together;
    over the rating in every case.
- **M3: plates.** Secondary carrier (`sec_carrier_thickness`, aluminium) 6 -> **3 mm**; the aluminium sun
  hub (`sun_coupler_hub_thickness`) 5 -> **4 mm**, not 3: the rotor hub's four M4 screws thread into it.
  The output-bearing retainer stays 2 mm. 3 mm narrower. Dependent -> **1,299 g**, independent ->
  **1,543 g**.
- **M4: motor case.** `motor_case_thickness` (the wall, and the wall round the stator top) 4 / 3.5 ->
  **2 mm**; new key `base_plate_thickness` (3dp = `motor_case_thickness`) -> **2.5 mm**; new key
  `case_mounting_plate_thickness` (3dp = `motor_case_thickness`) keeps its **4 / 3.5 mm** in metal (INCPG's
  mounting surface, as SSPG's). The base plate also sets the actuator width and the dependent sun's
  rotor-bottom journal; the mounting plate the independent casing height. 1-1.5 mm narrower. Dependent
  -> **1,200 g**, independent -> **1,467 g**.
- **M7: ring wall** from the pitch circle, as CPG: max(**3 mm**, 1.25 x module + 1.2 x 2.25 x module)
  with the ring's module, i.e. 3 mm up to module 0.76, 4.74 mm at 1.2 (`ringRadialWidthMM` 3,
  `ring_min_rim_tooth_heights` 1.2; 3dp null keeps today's ring, pitch + module + 2 x 3 mm across).
  `getRingWallMM()` is on INCPG's gearbox class and `getOuterRadiusRingM` uses it; the unused third
  definition (`RingOuterRadiusMM`) is gone (plan B7). No module is rejected.
  - Ring fits: the housing round the ring is `max(bearing holder, casing, steel ring)` across, instead
    of clipping the steel ring with `min()` (plan B8). It never binds in 3dp; in metal only at module
    about 0.9 and above with planets of nearly equal size. The max-diameter rule (big-planet envelope)
    is unchanged.
  - 2 g lighter. Dependent -> **1,198 g**, independent -> **1,465 g**.
- **X2: gearbox casing** round the big planets (`ring_gearbox_casing_thickness`) 5 -> **2 mm**, as WPG's
  gearbox casing 4 -> 2. Dependent -> **1,183 g**, independent -> **1,442 g**.
- **X1 (independent only): rotor-top-bearing holder plate** 2.5 mm: new key
  `rotor_top_bearing_holder_plate_thickness` (3dp null: today's formula, the bearing-seat thickness,
  4.25 mm at RI100, 6.75 mm at RI80). Mass only: the bearing boss still seats the bearing, so the actuator
  width and the CAD values keep the formula. A shape change with no CAD: a modelling assumption.
  Independent -> **1,411 g** (RI80 -> **994 g**).
- Not doing: M2 (the case bore is the stator OD: no motor-to-case gap), M5, M6 (the case-mounting bolts
  may pass through the 2 mm walls; not checked), M8. **INCPG metal is done.**

## Results

Metal mass (g) / actuator width (mm), re-optimised:

| Step | dep RI100 10:1 | indep RI100 10:1 | dep RI80 10:1 | indep RI80 10:1 |
|---|---|---|---|---|
| dev | 1,320.4 / 59.82 | 1,423.0 / 67.07 | 1,036.3 / 61.02 | 1,163.0 / 70.46 |
| M1 | 1,330.9 / 60.24 | 1,578.9 / 67.75 | 1,025.4 / 61.02 | 1,152.4 / 70.46 |
| M3 | 1,299.4 / 57.24 | 1,542.5 / 64.75 | 997.8 / 58.02 | 1,128.1 / 67.46 |
| M4 | 1,199.9 / 55.74 | 1,466.8 / 63.75 | 918.1 / 56.52 | 1,063.7 / 66.46 |
| M7 | 1,197.9 / 55.74 | 1,464.7 / 63.75 | 916.4 / 56.52 | 1,062.1 / 66.46 |
| X2 | 1,182.5 / 55.74 | 1,441.9 / 63.75 | 904.5 / 56.52 | 1,042.0 / 66.46 |
| **X1 (final)** | **1,182.5 / 55.74** | **1,410.6 / 63.75** | **904.5 / 56.52** | **994.0 / 66.46** |

Gear sets: dev RI100 21/54/30/105 m0.6 (both); from M1 dependent RI100 18/54/36/108 m0.6, independent
RI100 21/63/42/126 m0.6; RI80 unchanged (dependent 21/57/33/111 m0.5, independent 21/58/35/114 m0.5).

In all: dependent RI100 −138 g and RI80 −132 g, independent RI100 −12 g and RI80 −169 g; 3-4.5 mm
narrower. The sun hub kept at 4 mm costs 2-7 g against the plan's 3 mm.

**Cost-weight issue (for the cost-weights task).** The 4 mm per-gear floor makes the old golden set's big
planet wider, and the cost counts planet width at 0.2 per mm (200 g per mm): at RI100 the optimiser now
prefers sets with narrower planets but more mass. With all steps the old golden set 21/54/30/105 would
weigh 1,173 g (dependent, 9 g lighter than the pick) and 1,259 g (independent, **151 g lighter** than the
21/63/42/126 pick with its 60 x 78 x 10 mm output bearing). The planned weights would pick
21/58/35/114 m0.5 for both (plan: about 1,087 g dependent).

Logged in ISSUES.md, not changed: the catalogue mass of the 25 x 32 x 4 mm bearing (plan B4, cross-type),
the dependent motor case's uncounted bearing boss (B5), the independent CAD-vs-mass sun length (B6) and
the CAD's unused `case_mounting_surface_height` (B9): all need a catalogue or CAD check.
