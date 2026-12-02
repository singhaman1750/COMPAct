# Metal IDSPG: realistic values

The IDSPG part of ISSUES.md, "Metal: realistic values, one gearbox type at a time" (after SSPG,
[metal_sspg_mass.md](metal_sspg_mass.md), CPG, [metal_cpg_mass.md](metal_cpg_mass.md), WPG,
[metal_wpg_mass.md](metal_wpg_mass.md), DSPG, [metal_dspg_mass.md](metal_dspg_mass.md), INDSPG,
[metal_indspg_mass.md](metal_indspg_mass.md), and INSSPG, [metal_insspg_mass.md](metal_insspg_mass.md)).
Every value change is metal only: the values are in `idspg_params.json`, `idspg_metal_design_parameters`;
each new key is also in the 3dp block with a value that gives today's 3dp result, and metal has no CAD model.
Two fixes (the stage-2 bearing step, ISSUES bug 20, and the double-counted bearings, ISSUES bug 7) are in
both modes and change the 3dp golden case; every other step leaves 3dp and the CAD files bit-identical.

Numbers are metal, re-optimised at RO100 20:1 (the golden case), RO80 20:1 and RO100 30:1.

## Where the metal mass was (RO100 20:1, 2,431 g, motor 710 g)

The motor case (338 g: a full 5.5 mm aluminium base plate of 126.5 mm, 182 g, and the wall round the rotor,
150 g); the stage-1 carrier with the stage-2 sun (221 g, of which the solid steel stage-2 sun was 176 g); the
stage-2 planets (193 g); the stage-1 ring housing with the 5 mm plate over the motor (164 g); the stage-2
steel ring (140 g, 5 mm wall); the stage-2 carrier (92 g). 22 g of bearings were counted twice (bug 7).

## Status

- **Fix (2026-11-30, both modes): the stage-2 bearing step** (ISSUES bug 20). The step from the stage-2 ring
  out to the output bearing's seat went negative when the seat is smaller than the ring, and subtracted mass.
  It is now at least 0 (as INDSPG's step above the rotor). Same gears. 3dp golden 1,825.6 -> **1,828.8 g**
  (RO80 20:1 +0.2 g, RO100 30:1 +3.3 g); metal 2,431.4 -> 2,435.1 g (RO100 30:1 +6.0 g).
- **Fix (2026-11-30, both modes): bearings counted once** (ISSUES bug 7). Each stage's total added the
  sun-shaft and planet bearings a second time. Same gears. 3dp golden 1,828.8 -> **1,804.8 g** (-24 g;
  RO80 20:1 -22 g, RO100 30:1 -22 g); metal 2,435.1 -> 2,413.1 g. The unexplained `2*0.006` in stage 1 now
  has a comment (probably the two 20 x 27 x 4 sun bearings; plan B4).
- **M1 done: planet bearings and rim check.**
  - Stage 2 (option A, as SSPG/DSPG/INDSPG): one 8 x 16 x 5 mm bearing (NSK 688, 4.02 g) per planet instead
    of two 12 mm ones at 1 g; new keys `planet_bearings_per_planet2` (3dp 2, metal 1) and
    `planet_bearing_mass_kg2` (3dp 0.001, metal 0.00402); `planet_bearing_width2` 3.5 -> 5,
    `planet_bearing_OD2` 12 -> 16, hole `planet_bore2` 10 -> 16. Smallest planet 8 -> **5 mm**.
  - Stage 1 (option C): two MR128 (8 x 12 x 3.5) per planet kept (`planet_bearings_per_planet1` 2,
    `planet_bearing_mass_kg1` 1 g in both modes); the hole `planet_bore1` 10 -> **12 mm** so it really holds
    them. The 688 here leaves no RO80 design (the stage-1 ring must fit the 55 mm stator bore).
  - In 3dp both holes stay 10 mm, smaller than the 12 mm bearings (plan B2; a CAD value, not changed).
  - New rim check on the planets of both stages (`planet_min_rim_tooth_heights` 1.2,
    `planetHoldsBearingConstraint`, each stage with its own bearing OD; both search paths): stage 1 at least
    32 teeth at m0.5, stage 2 at least 28 teeth at m0.8, 21 at m1.3.
  - 0.4-3 mm narrower, 5-52 g lighter. RO100 20:1 takes a m1.3 stage 2 (30/28/86) at 2,408 g; the old m0.8 set
    is still allowed and would weigh 2,355 g, but it is 2.3 mm wider (the cost's width term).
  - Known limit (not checked): the peak pin load per planet (twice the tooth force, without the service
    factor) on the final designs is S1 1,212 / 444 / 1,333 N and S2 1,263 / 893 / 2,571 N (RO100 20:1,
    RO80 20:1, RO100 30:1), against about 540 N static for two MR128 and 710 N for the 688: over in all but
    RO80 stage 1.
- **M2 done: rotor-to-case gap** 3 -> **2 mm** (new key `clearance_rotor_and_case`, 3dp 3: the old
  4 x 1.5 on the diameter, bit-identical). With it a ring-fits check (`ringFitsConstraint`, both search
  paths): the stage-2 ring with its wall stays inside the case OD. The stage-2 max-diameter rule in
  gearbox_runner (motor OD + 2 x 1.5) only kept it inside because the 5 mm ring wall and the 3.5 mm case
  wall + 3 mm gap match (plan B5); it cannot bind in 3dp. 15-18 g lighter, same gears.
- **M3 done: plates**: secondary carriers (`sec_carrier_thickness1/2`) 5 -> **3 mm**, sun hub
  (`sun_coupler_hub_thickness1`) 4 -> **3 mm** (aluminium); retainers stay 2 mm. The stage-2 carrier also
  shortens the stage-2 sun. **3 mm narrower**, 43-86 g lighter, same gears.
- **M4 done: motor case.**
  - M4a: case wall (`motor_casing_thickness`) 3.5 -> **2 mm**; also the OD of the plate over the motor and
    of the stage-2 flange (RO100 case 126.5 -> 121.5 mm). 60-93 g lighter. RO80 keeps its gears; on RO100
    the m1.3 stage-2 ring (121.8 mm) no longer fits the case and the optimum moves to 18/36/90 m0.7 +
    57/38/133 m0.8 with 5 planets (2,225 g). A 4-planet 42/28/98 m1.1 set (the plan's pick) would weigh
    2,207 g: the cost's efficiency term (+1 %, worth 20 g) picks the 5-planet set. In the plan the double
    counting (bug 7) still penalised the fifth planet.
  - M4b: new key `case_base_plate_thickness` (3dp null: the full 5.5 mm disc; metal **2.5 mm**) with a boss
    round the bottom sun bearing (bearing OD + 6 x 1.5 = 36 mm) that keeps the 5.5 mm. 56-86 g lighter, same
    gears, same width. The boss size is an assumption.
- **X1 done: plate over the motor** (`a1_ring_gear_thickness_mounting_casing`, the plate from the stator
  bore to the case OD that holds the stator and stage 1) 5 -> **3 mm**. **2 mm narrower**, 31-41 g lighter,
  same gears; `a1_ring_gear_relation` stays positive (RO100 13.75 mm, RO80 5.25 mm). The stage-2 flange
  (`a2_ring_gear_thickness_mounting_casing`) stays **4 mm**: the stator's 2 mm locating step sits under it
  and 3 mm is too thin (user's pick).
- **M7 done: ring walls**, as in SSPG/DSPG/INDSPG, for each stage with its own module: from the pitch
  circle, max(**3 mm**, 1.25 x module + 1.2 x 2.25 x module) (`ring_min_rim_tooth_heights` 1.2): stage 1
  (m0.5-0.7) always 3 mm, stage 2 (m0.8-1.4) 3.16-5.53 mm. No module is rejected. 3dp keeps 5 mm.
  - Each stage has its own key (plan B6): stage 1 `ring1RadialWidthMM`, stage 2 `ring2RadialWidthMM`
    (it was read and never used; stage 2 used `ring_radial_thickness`, which is now read but unused);
    metal 3, 3dp 5. `getRingWallMM(stage)` sets the stage-1 steel ring, `ring_OD2`, the stage-2 ring mass
    and `a1_/a2_ring_radial_thickness` (per stage, no longer one value written twice).
  - `ringFitsConstraint(stage)`: stage 1 inside the stator bore (metal; cannot bind at m <= 0.7), stage 2
    inside the case OD (from M2). The stage-1 max-diameter rule (stator bore - 2 x `ring1RadialWidthMM`)
    gains 4 mm in metal.
  - 28-112 g lighter, other gears: RO100 20:1 stage 1 22/44/110 m0.6 (2,046 g; the M4 set would weigh
    2,042 g, the efficiency term picks the new one), RO80 20:1 24/36/96 m0.5 + 28/28/84 m0.8.
- **X2 done: hollow stage-2 sun** (new key `sun2_rim_tooth_heights`, 3dp null: the solid steel sun with only
  the 5 mm bolt hole; metal 1.2). The bore leaves a wall from the pitch circle of max(3 mm,
  1.25 x module + 1.2 x 2.25 x module), at least the bolt hole (`getSun2BoreMM`); the flange to the stage-1
  carrier stays. **A modelling assumption: there is no CAD for it**; the sun becomes a steel tube that
  carries stage 2's input torque. The stage-1 sun's 16 mm tip bearing (`sun_shaft_bearing_OD2`) still fits
  the bore: 39.3 mm (RO100 20:1), 16.1 mm (RO80 20:1), 19.7 mm (RO100 30:1). 19-122 g lighter, same gears.
- Not doing: B2 in 3dp (the 10 mm holes, a CAD value), M5 (print clearances), M6 (walls round bolts),
  M8 (smallest module). Left as they are: the solid aluminium carrier discs, the steel stage-2 sun flange,
  the fixed 4 g / 1 g sun-shaft and stage-1 planet bearing masses, plan B7 (the stage-1 output bearing must
  sit in the stator bore; not hit: RO100 65 < 74, RO80 50 < 55 mm) and B8 (the re-built `opt_actuator`
  gets no `maxGearboxDiameter_Stg1`; nothing reads it afterwards). **IDSPG metal is done.**

## Results

| Metal, g | RO100 20:1 | RO80 20:1 | RO100 30:1 |
|---|---|---|---|
| dev | 2,431 | 1,488 | 2,740 |
| bearing step fix (bug 20) | 2,435 | 1,488 | 2,746 |
| bearings once (bug 7) | 2,413 | 1,466 | 2,724 |
| M1 planet bearings | 2,408 | 1,456 | 2,672 |
| M2 rotor-to-case gap | 2,390 | 1,441 | 2,654 |
| M3 plates | 2,304 | 1,399 | 2,579 |
| M4a case wall | 2,225 | 1,339 | 2,487 |
| M4b base plate | 2,139 | 1,283 | 2,401 |
| X1 top plate | 2,098 | 1,252 | 2,360 |
| M7 ring walls | 2,046 | 1,140 | 2,332 |
| X2 hollow stage-2 sun | **1,924** | **1,121** | **2,298** |

| Actuator width, mm | RO100 20:1 | RO80 20:1 | RO100 30:1 |
|---|---|---|---|
| dev | 79.60 | 72.45 | 83.25 |
| M1 | 76.60 | 70.45 | 82.87 |
| M3 | 73.60 | 67.45 | 79.87 |
| X1 | 71.60 | 65.45 | 77.75 |
| M7, X2 | 71.60 | 64.45 | 77.64 |

Final designs: RO100 20:1 22/44/110 m0.6 x 3 + 57/38/133 m0.8 x 5; RO80 20:1 24/36/96 m0.5 x 3 +
28/28/84 m0.8 x 4; RO100 30:1 20/46/112 m0.6 x 3 + 22/28/78 m1.4 x 4. Case OD 126.5 -> 121.5 mm (RO100),
105.6 -> 100.6 mm (RO80).

In all, 367-507 g lighter (RO100 20:1 2,431 -> 1,924 g, of which the motor is 710 g) and 5.6-8 mm narrower.
The plan expected 1,920 g (RO100 20:1) and 1,111 g (RO80 20:1) with bug 7 fixed; the difference is the
stage-2 flange kept at 4 mm (with 3 mm: 1,919.5 g and 1,111.2 g, the plan's numbers; same gears).

The cost's width term (`fwPlanet1 + fwPlanet2`, K_Width) also counts the stage-1 face width, which does not
change the actuator width (`fw_s1_used` is set by the motor). With no width term RO100 20:1 would pick
1,850 g at 81.6 mm (30/45/120 m0.5 + 28/28/84 m0.8, 12.3 mm stage-2 planets); RO80 picks the same design
either way. For the cost-weights task.
