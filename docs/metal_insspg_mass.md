# Metal INSSPG: realistic values

The INSSPG part of ISSUES.md, "Metal: realistic values, one gearbox type at a time" (after SSPG, CPG,
WPG, DSPG and INDSPG: [metal_indspg_mass.md](metal_indspg_mass.md)). Both types, same values. Every
value change is metal only: the values are in `insspg_params.json`, `insspg_type_1_metal_design_parameters`
and `insspg_type_2_metal_design_parameters`; 3dp results and the CAD files are bit-identical, and metal
has no CAD model.

Numbers are metal, re-optimised for RI100 at 6.5:1 (the golden cases) and 4:1, RI80 type 1 at 6.5:1 and
type 2 at 5:1. Type 1 is the independent type, type 2 the dependent one.

## Where the metal mass was (RI100 6.5:1)

Type 1, 1,499 g (motor 500 g): the motor case 264 g and the ring housing 177 g. One key,
`stator_casing_thickness` (3.5 mm), sets the case wall, the solid 111 mm bottom plate and the ring
housing's plate over the stator. Then the planets (141 g, 3 x 47 g, 8 mm wide because of two 3.5 mm
bearings and a 1 mm gap), the 60 x 78 x 10 mm output bearing (103 g), the carrier (92 g) and the
steel ring (66 g). Type 2, 1,274 g: ring housing 164 g, motor case 161 g, planets 101 g, output
bearing 81 g.

## Steps

- **M1: planet bearings and rim check** (option A, as SSPG, DSPG and INDSPG):
  - One 8 x 16 x 5 mm bearing (NSK 688, 4.02 g) per planet instead of two 12 x 3.5 mm ones counted at 1 g
    each: new keys `planet_bearings_per_planet` (3dp 2, metal 1) and `planet_bearing_mass_kg` (3dp
    0.001, metal 0.00402) replace the literals in both mass functions; `planet_bearing_width` 3.5 -> 5,
    `planet_bearing_OD` 12 -> 16.
  - The smallest planet width is n x width + (n - 1) x gap: 8 mm in 3dp (as before), **5 mm** in metal.
  - The planet hole is the bearing's 16 mm outer diameter (`planet_bore` 10 -> 16). In 3dp the 10 mm
    hole is still smaller than the 12 mm bearings; left as it is.
  - New rim check (`planet_min_rim_tooth_heights` 1.2, `planetHoldsBearingConstraint`, both search
    paths). It does not bind at 5-6.5:1 (45-56-tooth planets); at 4:1 it rules out the 30-tooth planets.
  - Same gear sets at 5-6.5:1, 3 mm narrower. Type 1 1,499 -> **1,404 g**, type 2 1,274 -> **1,199 g**.
  - Known limit (not checked): the peak pin load per planet (twice the tooth force) is about 360-530 N
    against the 688's static rating of 710 N; it fits, but not with the 1.5 service factor.
- **M3: secondary carrier** (`sec_carrier_thickness`, aluminium) 5 -> **3 mm**. The sun hub stays 4 mm
  (the user's pick): in INSSPG a thinner hub makes the sun longer (3 mm saves 0.2 g in type 1 and adds
  1.3 g in type 2), and the hub's countersunk M4 heads are 3 mm deep. 2 mm narrower. Type 1 -> **1,374 g**,
  type 2 -> **1,172 g**.
- **M4: case wall and plates** (`stator_casing_thickness`) 3.5 -> **2 mm**, as INDSPG: the case wall
  round the stator, the bottom plate and the ring housing's plate over the stator. About 3 mm narrower.
  Type 1 -> **1,262 g**, type 2 -> **1,065 g**.
  - To check in the CAD: the ring housing's bolt flange starts at `Stator_OD/2 - hole/2 -
    stator_casing_thickness - 0.75`, so a thinner case narrows it round the stator's M3 holes (ISSUES
    plan B8; mass only, metal has no CAD).
- **M7: ring wall** from the pitch circle, as SSPG: max(**3 mm**, 1.25 x module + 1.2 x 2.25 x module),
  i.e. 3 mm up to module 0.76, 4.74 mm at 1.2 (`ringRadialWidthMM` 3, `ring_min_rim_tooth_heights` 1.2;
  3dp keeps the fixed 4 mm). `getRingWallMM` is now in INSSPG's gearbox class and `setVariables` takes
  the wall from it. No module is rejected.
  - INSSPG's max-diameter rule limits only the ring's pitch circle (stator OD - 8.9 mm; the 5.5 mm
    margin is kept), so a ring-fits check (`ringFitsConstraint`, both search paths) keeps the metal ring
    OD within today's largest ring: that limit + 2 x `ring_fits_wall_MM` (4 mm). It binds only above
    module 0.76 near the limit; none of the cases here.
  - Type 1 -> **1,254 g**, type 2 -> **1,055 g**; no width change.
- Not doing: M2 (the case wraps the stator: no motor-to-case gap), M5, M6 (the 8.5 mm wall round the
  output bearing, 52-77 g), M8; the thin-section output bearing and the pocketed carrier (not in the
  catalogue / need the CAD). **INSSPG metal is done.**

## Results

| Metal, g | T1 RI100 6.5:1 | T2 RI100 6.5:1 | T1 RI80 6.5:1 | T2 RI80 5:1 | T1 RI100 4:1 | T2 RI100 4:1 |
|---|---|---|---|---|---|---|
| dev | 1,499 | 1,274 | 1,220 | 1,014 | 1,217 | 1,091 |
| M1 | 1,404 | 1,199 | 1,145 | 957 | 1,318 | 1,183 |
| M3 | 1,374 | 1,172 | 1,119 | 933 | 1,288 | 1,153 |
| M4 | 1,262 | 1,065 | 1,034 | 853 | 1,168 | 1,044 |
| M7 | 1,254 | 1,055 | 1,027 | 845 | 1,162 | 1,035 |
| bug 24 fix | **1,095** | **980** | **945** | **845** | **1,162** | **1,035** |

INSSPG writes no actuator width (`Actuator_width` = 0 in the results). An estimate from the stack
(2 x case plate + stator + secondary-carrier zone + ring + bearing step + output bearing zone +
retainer) goes from 63.4 to 55.4 mm (type 1) and 62.4 to 54.4 mm (type 2) at RI100 6.5:1.

**Bug 24 fix (2026-11-30, all single-stage types):** the planet clearance check rejected sets that meet
the 2 mm post clearance exactly, because `sin(pi/6)` is 0.49999999999999994 in floating point; it now has a
1e-9 mm tolerance. That lets in 24/54/132 at module 0.5 (exactly 6.5:1, sun exactly 12 mm), which wins at
6.5:1 for both types and both motors: type 1 RI100 1,254 -> 1,095 g, type 2 1,055 -> 980 g (it was 6.48:1),
type 1 RI80 1,027 -> 945 g, with a 50 x 65 x 7 mm output bearing. No 3dp design or mass changes.

In all, 55-404 g lighter (27 % and 23 % at RI100 6.5:1) and 8-11 mm narrower. At 4:1 the rim check moves the
design from 30/30/90 (45 x 58 x 7 mm output bearing) to 42/42/126 (55 x 72 x 9 mm): M1 alone is 101 g
heavier there, and all steps 55 g lighter.

Not changed (logged): ISSUES bug 4 (type 2's old ring-housing block; fixing it would take about 15 g more
off type 2, but changes 3dp and needs the CAD) and the unweighed planet pins (plan B3).
