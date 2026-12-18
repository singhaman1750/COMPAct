# Metal ISSPG: realistic values

The ISSPG part of ISSUES.md, "Metal: realistic values, one gearbox type at a time" (after SSPG, CPG,
WPG, DSPG, INDSPG and INSSPG: [metal_insspg_mass.md](metal_insspg_mass.md)). Both variants, inside and
compact, same values where both read them. Every value change is metal only: the values are in
`isspg_params.json`, `isspg_inside_metal_design_parameters` and `isspg_compact_metal_design_parameters`
(new: ISSPG had no metal values before). Every new key is also in `isspg_3DP_design_parameters` with a
value that keeps today's 3dp result (null or today's number). 3dp results and the CAD files are
bit-identical, except bug B1 (below, both modes), and metal has no CAD model.

Numbers are metal, re-optimised for RO100 at 6.5:1 (the golden cases) and RO80 at 5:1. RO60 has no
ISSPG design in either mode (an older limit, not looked at here). "in" = inside, "co" = compact.

## Where the metal mass was

| Case | Total | Motor | Top gearbox parts (g) | Width |
|---|---|---|---|---|
| in RO100 6.5 | 1,782 | 710 | case 428, sun hub 127, planets 116, ring housing 88, input bearing 82, carrier 80 | 54.6 |
| in RO80 5 | 1,148 | 352 | case 287, input bearing 149, sun hub 120, carrier 55, ring housing 46, ring steel 34 | 50.4 |
| co RO100 6.5 | 1,702 | 710 | case 360, sun hub 124, planets 116, ring housing 93, carrier 93, ring steel 69 | 56.2 |
| co RO80 5 | 1,007 | 352 | case 265, sun hub 98, carrier 55, ring housing 51, ring steel 40, sun-2 bearing 31 | 50.4 |

The gearbox sits inside the outrunner's stator, so the stack fills the motor height: when the ring hub
is at its 3 mm minimum (RO100 always, RO80 after M3), any thinner gear part makes the solid middle
carrier plate thicker instead. That is why M3 and M1 make RO100 heavier on their own, and why the
carrier-fill step (X5) matters there.

## Steps

In the plan's order; each mass is a fresh metal optimum with all earlier steps applied.

- **M2: motor-to-case gap** (`clearance_motor_and_case`) 4 -> **2 mm**: the gap is to the outrunner's
  spinning rotor; a machined bore is concentric with the motor mount (as SSPG). Case 14-34 g lighter.
- **M4: case wall and both plates** (`motor_case_thickness`) 2.5 -> **2 mm**: one key, as before, for
  the side wall, the top and the bottom plate (no new key to keep the bottom plate thicker). Also enters
  the ring hub, the output-bearing holder and the width: 0.5-1 mm narrower.
- **M3: secondary carrier** (`sec_carrier_thickness`, aluminium) 6.4 -> **3 mm**. ISSPG has no retainers;
  its sun hub part is X3. RO80 24-34 g lighter and 2.5-3.4 mm narrower; **RO100 7.5 g heavier**: the ring
  hub is at its minimum, so the 3.4 mm go into the solid middle carrier plate (7.7 -> 11.1 mm inside).
  Expected by the plan; X5 takes it back.
- **X5: carrier fill as a tube** (new key `carrier_fill_wall_mm`, 3dp null, metal **3 mm**): the part of
  the middle carrier plate above `carrier_thickness_mid_min` is a 3 mm-wall tube at the plate's outer
  diameter, not a solid disc; longer planet pins span that height. **A modelling assumption on the mass
  only, with no CAD.** RO100 -18 g (in), -28 g (co).
- **X1: middle carrier minimum** (`carrier_thickness_mid_min`) 6 -> **4 mm**, like WPG's carrier.
  -4 to -8 g. Bug B8 fixed with it: `_branches_isspg` in `tests/variable_helpers.py` hard-coded 6; it now
  reads `carrier_thickness_mid_min`.
- **X2 (inside): lightest input bearing** (new key `input_bearing_bore_slack_mm`, 3dp null = the
  smallest bore that fits, metal **3 mm**): `lightest_bearing_by_id` picks the lightest bearing whose bore
  is within 3 mm above the required one. RO80 needs a 75 mm bore: 75 x 95 x 10 mm (149 g) -> 76.2 x 88.9 x
  6.35 mm (70 g), and the hub becomes 76.2 x 8.35 mm. **RO80 -99 g, 2.9 mm narrower**; RO100 already had
  the thin 88.9 mm bearing. Compact has a fixed 17 x 26 x 5 mm input bearing (keys) and does not read the
  key. Bug B5 fixed with it: the output, input and sun-2 bearing masses are the bearings chosen in
  `setVariables()` (compact: the output bearing; its sun-2 already was), not a second lookup by bore.
- **M1: planet bearings, option C1**: **one MR128** (8 x 12 x 3.5 mm, about 1 g) per planet instead of
  two. New keys `planet_bearings_per_planet` (3dp 2, metal 1), `planet_bearing_mass_kg` (3dp and metal
  0.001) and `planet_min_rim_tooth_heights` (3dp null, metal **1.2**) replace the literals in the width
  floor (n x width + (n - 1) x gap: 3dp 8 mm, metal 3.5 mm), the planet pockets and the bearing mass.
  `planetHoldsBearingConstraint` (root circle >= 12 mm + 2 x 1.2 tooth heights) is in ISSPG's gearbox
  class and in both search paths. The 688 (option A) leaves no RO80 design, so it is not used.
  RO80 -35 to -41 g, planets 8 -> 3.6 mm (the actuator only 0.7 mm narrower inside: the carrier fill takes
  the rest). **RO100 6.4 g heavier**: its 10 mm planets are stress-set, so dropping one pocket adds steel
  (bug B3 makes this worse). Expected by the plan. The rim check removes metal RO80 4:1 (the 28-tooth
  planets); 4.5-6:1 remain.
- **M7: ring wall** from the pitch circle, as SSPG: max(**3 mm**, 1.25m + 1.2 x 2.25m), i.e. 3 mm up to
  module 0.76 (3dp: module + 3 mm, 3.5 mm at m0.5). `getRingWallMM()` is in ISSPG's gearbox class
  (`ring_min_rim_tooth_heights` 3dp null, metal 1.2; the 3 mm floor is `ring_stator_case_thickness`, no new
  key). The ring-fits check `maxRingGearOD` uses the same wall in metal: Nr x m + 2 x wall <= stator bore
  (1 mm more room at m0.5). RO100 -6/-7 g. RO80 now picks 24/36/96 (exactly 5.0:1, which the ratio weight
  prefers): +0.7 g inside, -0.6 g compact.
- **X3: sun hub as a 3 mm web + rim** (new key `sun_hub_web_thickness`, 3dp null = solid, metal **3 mm**):
  a web over the hub's full diameter (the rotor bolts go through it) plus, inside, a 3 mm rim at the hub
  OD at full height (the input bearing's seat; the central bolt hole then runs through the web only) and,
  compact, the centre boss plus a 3 mm wall round the sun-2 bearing pocket. **A modelling assumption with
  no CAD.** -63 g (in RO100), -41 g (in RO80), -44 g (co RO100), -38 g (co RO80).
- **X4 (inside): input-bearing seat** (new key `input_bearing_seat_wall_mm`, 3dp null, metal **3 mm**): the
  case's ring from the input bearing's OD to the case bore becomes a 3 mm seat ring; the bottom plate
  already closes the case. **A modelling assumption with no CAD.** -39 g (RO100), -6 g (RO80).
- **Bug B1 (both modes)**: the output-bearing holder runs from `stator_ID - 2 x ring_stator_case_thickness`
  to the output bearing's OD; at RO80 that is a 49 mm bore round a 50 mm bearing, a negative volume.
  Clamped at 0. 3dp golden RO80 5:1 re-recorded: inside 822.9 -> 823.6 g, compact 689.0 -> 689.8 g (same
  designs and CAD values). Where the bearing really sits (the case top plate?) needs a CAD check.

Known limit (not checked): the peak pin load per planet is about 2 x the tooth force, **2,000 N at RO100
and 670 N at RO80**: far above one MR128's static rating (and above a 688's at RO100).

Not doing: M5, M6 (the 6 bolt bosses, 30-34 g, and the mount bracket, 24-30 g, are candidates later), M8.
`output_bearing_ID_clearance` 20 mm sets a 40 mm output bearing and a 29 g solid carrier top; could be
looked at later. **ISSPG metal is done.**

## Results

| Metal, g / width mm | in RO100 6.5:1 | in RO80 5:1 | co RO100 6.5:1 | co RO80 5:1 |
|---|---|---|---|---|
| dev | 1,782 / 54.6 | 1,148 / 50.4 | 1,702 / 56.2 | 1,007 / 50.4 |
| M2 gap 2 mm | 1,749 / 54.6 | 1,114 / 50.4 | 1,686 / 56.2 | 994 / 50.4 |
| M4 case 2 mm | 1,697 / 53.6 | 1,081 / 49.9 | 1,634 / 55.2 | 962 / 49.9 |
| M3 sec carrier 3 mm | 1,704 / 53.6 | 1,057 / 47.4 | 1,641 / 55.2 | 928 / 46.5 |
| X5 carrier fill tube | 1,685 / 53.6 | 1,055 / 47.4 | 1,613 / 55.2 | 928 / 46.5 |
| X1 mid carrier 4 mm | 1,678 / 53.6 | 1,051 / 47.4 | 1,606 / 55.2 | 923 / 46.4 |
| X2 input bearing | 1,678 / 53.6 | 952 / 44.5 | – | – |
| M1 one MR128 | 1,684 / 53.6 | 911 / 43.8 | 1,612 / 55.2 | 889 / 46.4 |
| M7 ring wall | 1,679 / 53.6 | 911 / 43.8 | 1,605 / 55.2 | 888 / 46.4 |
| X3 hub web + rim | 1,616 / 53.6 | 870 / 43.8 | 1,562 / 55.2 | 850 / 46.4 |
| X4 input-bearing seat | 1,576 / 53.6 | 865 / 43.8 | – | – |
| B1 holder clamp | **1,576 / 53.6** | **866 / 43.8** | **1,562 / 55.2** | **852 / 46.4** |

Gear sets: RO100 24/54/132 m0.5, 3 planets at every step; RO80 23/34/91 m0.5 up to M1, 24/36/96 from M7.
The numbers match the plan's what-ifs to 0.3 g (the bug 24 fix did not move these optimums); B1 adds
1.7 g at RO80.

In all: inside RO100 1,782 -> **1,576 g** (-206 g, -12 %), RO80 1,148 -> **866 g** (-281 g, -25 %, 6.6 mm
narrower); compact RO100 1,702 -> **1,562 g** (-140 g, -8 %), RO80 1,007 -> **852 g** (-156 g, -15 %,
4 mm narrower). Width barely moves at RO100 (-1 mm): the motor height sets it. The cost did not pick a
heavier set except RO80 inside at M7 (+0.7 g, the ratio weight).

Over 4-8:1 (metal, whole ratios and halves): RO100 is lighter at every ratio (inside 193-230 g, compact
122-177 g); RO80 has designs at 4.5-6:1 (866-873 g inside, 852-861 g compact), loses 4:1 to the rim check
and gains 5.5:1.

Not changed (logged in ISSUES.md): B2 (carrier pins counted 2 x number of planets at full planet width;
likely double, about 2.5 g 3dp, 5 g metal at RO100), B3 (the 8 mm pin hole is not cut from the planet
outside the bearing pockets, ~1 g per planet; with it C1's RO100 penalty would be about +2 g), B6 (ring
length: inside `ringFwMM`, compact `ringFwMM + clearance_planet`). All three change 3dp and need the CAD.
