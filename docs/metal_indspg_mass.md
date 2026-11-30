# Metal INDSPG: realistic values

The INDSPG part of ISSUES.md, "Metal: realistic values, one gearbox type at a time" (after SSPG,
[metal_sspg_mass.md](metal_sspg_mass.md), CPG, [metal_cpg_mass.md](metal_cpg_mass.md), WPG,
[metal_wpg_mass.md](metal_wpg_mass.md), and DSPG, [metal_dspg_mass.md](metal_dspg_mass.md)). Every
value change is metal only: the values are in `indspg_params.json`, `indspg_metal_design_parameters`;
3dp results and the CAD files are bit-identical, and metal has no CAD model. One fix (the step above
the rotor) is in both modes; it leaves every 3dp golden case unchanged.

Numbers are metal, re-optimised at 15, 20 and 30:1 for RI100 and RI80 (the golden case is RI100 20:1).

## Where the metal mass was (RI100 20:1, 1,445 g, motor 500 g)

Four aluminium plates of the full case diameter (stator OD + 2 x 3.5 = 111 mm) made about 370 g, two
thirds of the gearbox structure: the stage-2 ring flange that bolts to the case (6 mm: the 3.5 mm
`stator_casing_thickness` plus the 2.5 mm nut recess, 107 g), the case base plate (95 g), the case wall
round the stator (68 g) and the plate over the stator (67 g). Then the stage-2 planets (75 g), the
stage-2 steel ring (69 g), the carriers (61 + 57 g) and the 50 x 65 x 7 mm output bearing (50 g).

## Status

- **Fix (2026-11-30, both modes): the step above the rotor.** The stage-1 ring housing's part above
  the rotor (`step_above_rotor`) went negative when the ring was narrow (metal: -0.4 mm), which
  subtracted mass (-1.9 g). It is now at least 0. 3dp golden cases unchanged (their step is positive);
  metal 1.6-11 g heavier with the same gears. RI100 20:1 1,445 -> **1,447 g**.
- **M1 done (2026-11-30): stage-2 planet bearings and rim check** (option A, as in SSPG and DSPG):
  - One 8 x 16 x 5 mm bearing (NSK 688, 4.02 g) per stage-2 planet instead of two 15 mm ones counted
    at 1 g each: new keys `planet_bearings_per_planet` (3dp 2, metal 1) and `planet_bearing_mass_kg`
    (3dp 0.001, metal 0.00402); `planet_bearing_OD2` 15 -> 16.
  - The smallest stage-2 planet width is the bearing's width: 11 -> **5 mm**.
  - The planet hole is the bearing's 16 mm outer diameter (`planet_bore2` 10 -> 16). In 3dp the hole
    (10 mm) is still smaller than the bearings (15 mm); left as it is.
  - New rim check on the stage-2 planets (`planet_min_rim_tooth_heights` 1.2,
    `planetHoldsBearingConstraint`, both search paths): at least 35 teeth at module 0.6, 26 at 0.9.
  - Stage 1 keeps its 6 x 9 x 9 mm needle bearing, one per planet (that is why its mass counts one
    bearing per planet: the ISSUES question). Its width floor still assumes two 3.5 mm bearings
    (8 mm) and the CAD writes a fixed 9 mm planet (`fw_p_1_fix`); not changed.
  - 4-5 mm narrower. Lighter at RI100 20:1 (1,447 -> **1,437 g**) and 30:1 and RI80 15:1 and 30:1;
    heavier at RI100 15:1 (+5 g) and RI80 20:1 (**+83 g**). The cause is the cost, not the bearing: at
    RI100 20:1 the former m0.6 stage-2 set is still allowed and would weigh 1,417 g, but the optimiser
    picks a 4-planet m0.9 set that is 3.7 mm narrower (cost 2.26 against 3.36) and 20 g heavier. The
    planned cost weights (ISSUES, after all types) should settle it, as for WPG.
  - Known limit (not checked): the peak pin load per stage-2 planet (twice the tooth force) on the
    final designs is about 620-2,060 N against the 688's static rating of 710 N: only RI80 15:1 fits.
- **M4 done (2026-11-30): case wall and plates** (`stator_casing_thickness`) 3.5 -> **2 mm**
  (machined aluminium): the case wall round the stator, the base plate, the plate over the stator and
  the stage-2 ring flange. The flange's 2.5 mm nut recess (`stator_mounting_hole_wrench_thickness`)
  is kept (the user's pick). 3dp keeps 3.5 mm.
  - 89-125 g lighter with the same gears; the width does not change (the width formula does not use
    this thickness). RI100 20:1 1,437 -> **1,312 g**.
- **M3 done (2026-11-30): plates**: secondary carriers (`sec_carrier_thickness1/2`, aluminium) 4 / 5
  -> **3 mm**, sun hub (`sun_coupler_hub_thickness1`) 4 -> **3 mm**. 3dp keeps 4 / 5 / 4 mm.
  - **4 mm narrower**, 22-43 g lighter with the same gears. RI100 20:1 1,312 -> **1,281 g**.
- **M7 done (2026-11-30): ring walls**, as in SSPG and DSPG, for each stage with its own module: from
  the pitch circle, max(**3 mm**, 1.25 x module + 1.2 x 2.25 x module), i.e. 3 mm up to module 0.76,
  3.55 mm at 0.9. No module is rejected. 3dp keeps the fixed 4 mm (`ring_min_rim_tooth_heights` null).
  - Stage 1's ring housing reaches the rotor bore anyway; its wall is the steel part of it.
  - The stage-2 max-diameter rule (stator winding OD - 2 x `ring2RadialWidthMM`) uses 3 mm in metal
    (was 4), and a ring-fits check (`ringFitsConstraint`) keeps the stage-2 ring with its real wall
    inside it.
  - `a1_ring_radial_thickness` and `a2_ring_radial_thickness` are per-stage formulas
    (`getRingWallMM(stage)`), no longer one value written twice.
  - 4-26 g lighter; RI80 20:1 picks another stage-2 set. RI100 20:1 1,281 -> **1,276 g**.
- Not doing: the nut-recess thickness, M2 (an inrunner's stator sits in the case: no motor-to-case
  gap), M5 (print clearances), M6 (walls round bolts), M8 (smallest module). **INDSPG metal is done.**

## Results

| Metal, g | RI100 15:1 | RI100 20:1 | RI100 30:1 | RI80 15:1 | RI80 20:1 | RI80 30:1 |
|---|---|---|---|---|---|---|
| dev | 1,438 | 1,445 | 1,786 | 1,294 | 1,204 | 1,319 |
| step fix | 1,439 | 1,447 | 1,788 | 1,305 | 1,215 | 1,330 |
| M1 | 1,444 | 1,437 | 1,697 | 1,279 | 1,298 | 1,295 |
| M4 | 1,319 | 1,312 | 1,585 | 1,192 | 1,212 | 1,206 |
| M3 | 1,287 | 1,281 | 1,542 | 1,161 | 1,182 | 1,184 |
| M7 | **1,283** | **1,276** | **1,528** | **1,151** | **1,162** | **1,158** |

| Actuator width, mm | RI100 15:1 | RI100 20:1 | RI100 30:1 | RI80 15:1 | RI80 20:1 | RI80 30:1 |
|---|---|---|---|---|---|---|
| dev | 66.94 | 66.94 | 69.94 | 70.31 | 68.31 | 71.40 |
| M7 | 58.94 | 58.94 | 63.37 | 61.31 | 61.31 | 67.40 |

In all, 42-258 g lighter (RI100 20:1 1,445 -> 1,276 g, the motor is 500 g of that) and 4-9 mm
narrower. RI80 20:1 saves least (42 g): the cost picks a narrow 4-planet stage 2 there.
