# Metal CPG: realistic values

The CPG part of ISSUES.md, "Metal: realistic values, one gearbox type at a time" (SSPG was first:
[metal_sspg_mass.md](metal_sspg_mass.md)). Every change is metal only: the values are in
`cpg_params.json`, `cpg_metal_design_parameters`; 3dp results and the CAD files are bit-identical,
and metal has no CAD model.

Numbers are metal, re-optimised at 6, 8, 10, 12 and 15:1 for U8_Lite and MN8014.

## Status

- **M1 done (2026-11-28): planet bearings and rim check.** The planets keep the 3dp layout:
  two 8 × 12 × 3.5 mm bearings (MR128) per planet, one in each planet gear, with a 1 mm gap, so
  each gear is at least 4 mm wide. Their mass, about 1 g each (0.95–0.99 g in catalogues), is
  what the mass model already counts. Metal changes:
  - The planet hole is the bearings' 12 mm outer diameter (`planet_bore` 10 → 12).
  - New rim check (`planet_min_rim_tooth_heights` 1.2, `planetHoldsBearingConstraint`): the root
    circle of **both** planet gears must hold the 12 mm bearing with a rim of 1.2 tooth heights
    (AGMA backup ratio, as in SSPG). At module 0.5 each gear needs at least 32 teeth. 3dp has no
    check (null).
  - The other options looked at: one 688 (8 × 16 × 5 mm) in the big gear only (it forces the
    big gear to 5 mm: about 35 g saved on average, sometimes heavier); one 685 (5 × 11 × 5 mm)
    through both gears (about the same saving as this layout, but a 5 mm pin and a static
    rating of about 280 N).
  - Where the gears stay the same, 8–12 g lighter (the larger hole). Where the old gear set
    can't hold the bearing the optimiser picks another one: U8_Lite 6:1 700 → 748 g,
    10:1 (golden) 802 → **811 g** (21/58/35/114), 12:1 906 → 978 g.
  - Known limit (not checked): the peak pin load per planet, about 290–1,000 N, against the two
    bearings' static rating of about 540 N together (U8_Lite fits up to 12:1, MN8014 only at 6:1).
- **M2 done (2026-11-28): motor-to-case gap** (`clearance_motor_and_case_min`) 5 → **2 mm**, as in
  SSPG: a machined case bore is concentric with the motor mount. Assumes the motor's wires leave
  from its base. 3dp keeps 5 mm.
  - The case is 6 mm smaller in diameter (U8_Lite 102.1 → 96.1 mm, MN8014 102.8 → 96.8 mm) and
    22–39 g lighter, with the same gears and width. U8_Lite 10:1 811 → **788 g**.
- **M3 done (2026-11-28): plates**, as in SSPG: secondary carrier (`sec_carrier_thickness`,
  aluminium) 5 → **3 mm**, sun hub (`sun_coupler_hub_thickness`, steel) 4 → **3 mm**; the output
  bearing retainer stays 2 mm. 3dp keeps 5 / 4 / 2 mm.
  - The housing step `case_dist` and the sun are shorter: the actuator is **3 mm narrower** and
    27–29 g lighter, with the same gears. U8_Lite 10:1 788 → **762 g**, 64.55 → 61.55 mm.
- **M4 done (2026-11-28): motor case**, as in SSPG: case wall (`Motor_case_thickness`) 2.5 → **2 mm**
  and base plate (`base_plate_thickness`) 4 → **2.5 mm**, machined aluminium; the case mounting
  surface stays 4 mm. 3dp keeps 2.5 / 4 / 4 mm.
  - The case is 1 mm smaller in diameter and the actuator 1.5 mm narrower; 43–48 g lighter with
    the same gears. U8_Lite 10:1 762 → **717 g**, 61.55 → 60.05 mm.
- **M7 done (2026-11-28): ring wall**, as in SSPG: from the pitch circle, max(**3 mm**, 1.25 ×
  module + 1.2 × 2.25 × module), i.e. the dedendum plus a rim of at least 1.2 tooth heights, with
  CPG's small module (the ring's): 3 mm up to module 0.76, 3.95 mm at 1.0, 4.74 mm at 1.2. No
  module is rejected. 3dp keeps the fixed 5 mm (`ring_min_rim_tooth_heights` null).
  - `getRingWallMM()` on `compoundPlanetaryGearbox` gives the wall to the CAD values, the mass and
    the gearbox's outer ring radius. CPG's max-diameter rule is the motor diameter alone and the
    metal wall is never thicker than the 3dp 5 mm, so no ring-fits check is needed.
  - Unchanged: where the ring is smaller than the output bearing, the CAD values still grow it to
    reach the bearing while the mass model keeps the minimum wall (ISSUES.md bug 17). In metal this
    only affects the reported CAD values (`ring_radial_thickness` 5.5 mm on the golden design).
  - 13–20 g lighter with the same gears; MN8014 12:1 now picks 24/72/36/132 (1,133 → 1,059 g).
    U8_Lite 10:1 717 → **701 g**.
- Not doing: M5 (print clearances), M6 (walls round bolts), M8 (smallest module), as for SSPG.
  **CPG metal is done.**

## Results

| Metal, g | 6:1 | 8:1 | 10:1 | 12:1 | 15:1 |
|---|---|---|---|---|---|
| U8_Lite before | 700 | 772 | 802 | 906 | 1000 |
| U8_Lite M1 | 748 | 764 | 811 | 978 | 991 |
| U8_Lite M2 | 726 | 742 | 788 | 956 | 968 |
| U8_Lite M3 | 699 | 716 | 762 | 926 | 939 |
| U8_Lite M4 | 654 | 671 | 717 | 881 | 894 |
| **U8_Lite M7 (final)** | **641** | **657** | **701** | **864** | **874** |
| MN8014 before | 923 | 999 | 1077 | 1244 | 1256 |
| MN8014 M1 | 916 | 991 | 1069 | 1235 | 1244 |
| MN8014 M2 | 893 | 968 | 1045 | 1210 | 1216 |
| MN8014 M3 | 866 | 941 | 1017 | 1181 | 1186 |
| MN8014 M4 | 818 | 893 | 969 | 1133 | 1138 |
| **MN8014 M7 (final)** | **805** | **877** | **951** | **1059** | **1108** |

In all, 42–185 g lighter (average 114 g; U8_Lite 10:1 802 → 701 g), 7 mm smaller in diameter
(U8_Lite 102.1 → 95.1 mm) and 3.5–4.5 mm narrower. U8_Lite 6:1 and 12:1 save least: the rim check
rules out their lightest gear sets.
