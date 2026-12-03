# Metal SSPG: why the mass is too high, and what would fix it

Analysis from 2026-10-29. Nothing in the code or config was changed for it. The numbers come from
`tools/metal_analysis/sspg_mass_whatif.py`, which rebuilds one optimised design and re-weighs it
with changed values (see [Reproduce](#reproduce)).

## Status

- **Change #1 done for SSPG (2026-10-30):** only the ring (ring pitch circle to `ring_OD`,
  `fw_r + clearance_planet` long) is weighed as steel; the rest of the gearbox casing (output-bearing
  holder, case-mounting ring, fillet) is aluminium. 3dp results are bit-identical; the CAD is
  unchanged.
  - MN8014 6:1 metal: 1,357 → **1,067 g** (same gear set).
  - U8_Lite 6.5:1 metal: 1,224 → **979 g**; the optimiser now picks module 0.5, 25/56/137
    (ratio 6.48) instead of module 0.6, 23/52/127 (the metal golden baseline was re-recorded).
  - With the ring steel, a thinner ring wall (#9) now saves about 20 g.
- **CPG done too (2026-10-30):** the same split (steel ring of the mass model's 5 mm thickness);
  U8_Lite 10:1 metal 1,032 → 802 g with a new gear set.
- **Change #2 done for SSPG (M1, 2026-11-28):** metal planets hold **one** bearing, NSK 688
  (8 × 16 × 5 mm, 4.02 g; Cr 1,770 N, C0r 710 N, from NSK's 688ADD page), instead of two
  8 × 12 × 3.5 mm ones with a 1 mm gap. The planet hole is the bearing's 16 mm OD; the pin stays
  8 mm. Settings in `sspg_params.json`, `sspg_metal_design_parameters`; 3dp keeps two bearings and
  is bit-identical. Metal has no CAD model, so the Onshape model is unchanged.
  - Planet and ring 8 → 5 mm wide; U8_Lite 6.5:1 979 → **886 g**, 65.05 → 62.05 mm (same gears);
    U8_Lite and MN8014 at 5–7:1 about 80–100 g lighter and 3 mm narrower.
  - New metal-only rim check (`planet_min_rim_tooth_heights` 1.2, `planetHoldsBearingConstraint`):
    the planet's root circle must hold the bearing with a rim of 1.2 tooth heights (AGMA backup
    ratio), so at module 0.5 a planet needs at least 40 teeth. At 4:1 the 30/30 design (planet
    too small for the bearing) gives way to 45/45, about 80 g heavier than map v3.
  - Known limit (not checked): the peak pin load per planet, about 290 N (U8_Lite) to 490 N
    (MN8014), against the bearing's static rating of 710 N.
  - At 3:1 the only design (30-tooth planets, 15 mm) can't hold the bearing, so SSPG metal has no
    3:1 design any more. 8:1 had none before either.
  - **Replaced 2026-12-03 (user's choice): one MR128** (8 × 12 × 3.5 mm, about 1 g, static rating
    C0r about 270 N) instead of the 688; planet hole 12 mm (`planet_bearing_C0r_N` 270 in
    `sspg_metal_design_parameters`). The 16 mm bearing needed Np ≥ 40 at module 0.5, which made
    SSPG's ring (and output bearing, carrier, case) bigger than CPG's, whose planets hold 12 mm
    bearings. Now Np ≥ 32 at module 0.5.
    - The planet and ring are 3.5 mm wide (5 before): U8_Lite 6.5:1 (same gears) 749 → **717 g**,
      55.55 → 54.05 mm. In a scratch re-run of all SSPG metal cases every case keeps a design and
      gets 22–166 g lighter (median 51 g); MAD_5008 5:1 467 → 358 g (CPG: 403 g).
    - **The bearing is under-rated for many designs.** The optimiser does not reject them; it warns
      (`PlanetBearingOverloadWarning`) when the peak pin load, 2 × T_motor,peak / (planets × sun
      pitch radius), is above 270 N: 69 of the 123 cases (all ratios of the 80 and 100 mm motors;
      the U8_Lite golden design carries about 291 N). The load check is an open task (ISSUES.md,
      "Planet bearing load check").
- **Change #3 done for SSPG (M2, 2026-11-28):** metal motor-to-case gap
  (`clearance_motor_and_case_min`) 5 → **2 mm**, since a machined case bore is concentric with the
  motor mount. Assumes the motor's wires leave from its base, not to the side. 3dp keeps 5 mm.
  - The case is 6 mm smaller in diameter: U8_Lite 102.1 → 96.1 mm (with the mounting ears
    113.6 → 107.6 mm), MN8014 102.8 → 96.8 mm.
  - U8_Lite 6.5:1 886 → **850 g**; at 4–7:1 U8_Lite about 37 g and MN8014 about 38 g lighter,
    with the same gears and width. Less than the 91 g estimated below, which was made with the
    whole casing steel.
- **Change #4 done for SSPG (M3, 2026-11-28):** metal secondary carrier (`sec_carrier_thickness`,
  aluminium) 5 → **3 mm** and sun hub (`sun_coupler_hub_thickness`, steel, part of the sun) 4 →
  **3 mm**; the output bearing retainer stays 2 mm (it takes the output's axial load, and 1.5 mm
  would save only 3 g). 3dp keeps 5 / 4 / 2 mm.
  - Loads are light: about 290–490 N per planet pin at peak, shared by the two carrier plates;
    at most about 3 N·m from the motor on the hub's 4 M4 screws. Not checked in the code.
  - Assumes the M5 planet-pin nut sits outside the secondary carrier, not threaded into it
    (3 mm would give about 4 threads). The hub's countersunk M4 heads (about 2.5 mm) leave
    0.5–1 mm of steel under them.
  - The housing step `case_dist` 6.5 → 3.5 mm and the sun 2 mm shorter; the actuator is
    **3 mm narrower**. U8_Lite 6.5:1 850 → **812 g**, 62.05 → 59.05 mm (same gears).
  - At 4–7:1 U8_Lite and MN8014 are about 30–46 g lighter and 3 mm narrower. Same gears except
    at 4:1, where the optimiser now picks 42/42 instead of 45/45 (still holds the bearing).
- **Change #5 done for SSPG (M4, 2026-11-28):** metal motor case wall (`Motor_case_thickness`)
  2.5 → **2 mm** and base plate (`base_plate_thickness`) 4 → **2.5 mm**, machined aluminium; the
  case mounting surface stays 4 mm (lowering it only moves material from the motor case to the
  gearbox housing: same width, a few grams heavier). 3dp keeps 2.5 / 4 / 4 mm.
  - Loads are light: the peak output torque (about 18 N·m) gives about 1 MPa shear in the wall;
    the motor's reaction torque (at most about 3 N·m) goes through 4 M4 screws in the base plate.
    In metal the driver's M3 holes would be tapped in the base plate (5 threads at 2.5 mm).
  - The case is 1 mm smaller in diameter (U8_Lite 96.1 → 95.1 mm) and the actuator 1.5 mm
    narrower. U8_Lite 6.5:1 812 → **766 g**, 59.05 → 57.55 mm (same gears).
  - At 4–7:1 U8_Lite about 46 g and MN8014 about 48 g lighter, with the same gears.
- **Change #9 done for SSPG (M7, 2026-11-28):** metal ring wall (from the pitch circle) =
  max(**3 mm**, 1.25 × module + 1.2 × 2.25 × module), i.e. the dedendum plus a rim of at least 1.2
  tooth heights behind the teeth (AGMA backup ratio, as the planet in M1): 3 mm up to module 0.76,
  3.95 mm at module 1.0, 4.74 mm at 1.2. No module is rejected; a large module gets a thicker ring.
  3dp keeps the fixed 5 mm (`ring_min_rim_tooth_heights` null).
  - `getRingWallMM()` gives the wall to the CAD values, the mass and the gearbox's outer radius.
    The max-diameter rule reads the 3 mm minimum (U8_Lite 77.1 → 81.1 mm ring pitch circle);
    `ringFitsConstraint()` keeps the ring's outer diameter, with its real wall, within that limit.
  - The thinner steel ring becomes aluminium housing. Same gear set: U8_Lite 6.5:1 766 → 749 g,
    MN8014 6:1 854 → 838 g; width and diameter unchanged.
  - Re-optimised at 4–7:1: 12–18 g lighter; at 4:1 the optimiser goes back to 45/45 planets.
  - At 6.5:1 (the golden case) the larger limit lets an exact 6.5 set fit (module 0.6, 24/54/132,
    ring pitch circle 79.2 mm), and the cost's ratio term (10 × ratio error; 6.48 instead of 6.5
    costs as much as 200 g) picks it over the 6.48 set: 766 → **815 g**, 58.55 mm (U8_Lite);
    MN8014 930 → 979 g. The 6.48 set is still there at 749 g.
  - **Later (2026-11-30, ISSUES bug 24):** a rounding error in the planet clearance check had been
    rejecting the exact 6.5 set at module 0.5 (24/54/132, sun exactly at the 12 mm limit). With it fixed
    the U8_Lite 6.5:1 metal golden case is module 0.5: 815 → **676 g**, 55.55 mm.
- Not doing: #6 (print clearances, M5), #7 (walls round bolts, M6: 7 mm instead of 8 mm saves
  only 7–9 g; 6 mm leaves 1 mm between the tapped M4 holes and the output bearing seat) and the
  smallest module (M8). SSPG metal is done; #1 is still open for the other gearbox types.
- The tables below are the analysis **before** change #1. `tools/metal_analysis/sspg_mass_whatif.py`
  now starts from the code with #1 in it.

## Summary

Metal mode (`--material metal`: steel gears, aluminium structure) reuses the 3D-printed SSPG design,
so metal masses come out too high. For MN8014 at 6:1, the metal optimum (1,357 g) is **heavier than
the 3D-printed one** (778 g). For comparison, a commercial metal actuator of the U8 class (T-motor
AK80-6, U8-size motor, 6:1) weighs about 485 g (from memory, not checked against the datasheet).

Two causes carry most of the extra mass:

1. **The whole gearbox casing is weighed as steel.** The casing (ring gear + output-bearing holder +
   case-mounting ring + fillet) is one printed part, and the mass code weighs all of it at gear
   density. A metal actuator would use a steel ring in an aluminium housing. This is already
   follow-up task 1 under "Material modes" in [ISSUES.md](../ISSUES.md).
2. **The planet width is set by two printed-style planet bearings, not by the steel.** The planet
   must hold two 3.5 mm bearings plus a 1 mm gap (8 mm). Steel needs only 1.7 mm (U8_Lite) or
   3.6 mm (MN8014).

The other 3D-printing values (wall thicknesses, clearances, plate thicknesses) add more. This is
follow-up task 2 under "Material modes" in ISSUES.md.

## Mass breakdown of the metal optimum

| Part | U8_Lite, 6.5:1 | MN8014, 6:1 |
|---|---|---|
| Design | Ns 23 / Np 52 / Nr 127, module 0.6, 3 planets | Ns 26 / Np 52 / Nr 130, module 0.5, 3 planets |
| **Total** | **1,224 g** | **1,357 g** |
| Motor | 238 g | 392 g |
| **Gearbox casing (steel)** | **455 g** (ring 95 g + rest 360 g) | **524 g** (ring 82 g + rest 442 g) |
| Motor case (aluminium) | 157 g | 168 g |
| Planets (3×) | 129 g | 85 g |
| Output bearing | 81 g | 50 g |
| Carrier | 73 g | 51 g |
| Sun | 49 g | 47 g |
| Secondary carrier, retainer, small bearings | 43 g | 40 g |
| Planet width: actual / steel needs | 8.0 / 1.7 mm | 8.0 / 3.6 mm |
| Ring gear OD / motor OD | 86.2 / 87.1 mm | 75.0 / 87.8 mm |

For MN8014 the ring gear is much smaller than the motor case, so the code fills the space between
them with a solid ring ("case mounting" + "fillet"), all weighed as steel.

## Candidate changes

Savings are for each change alone, on the designs above. They overlap, so they don't add up exactly.

| # | Change | U8_Lite | MN8014 | Confidence it is realistic | Why |
|---|---|---|---|---|---|
| 1 | Casing as aluminium, only the ring gear as steel (mass code) | −236 g | −290 g | **High** | Metal actuators use a steel ring in an aluminium housing; the geometry is unchanged, only the material. |
| 2 | One planet bearing instead of two (planet ≈ stress width, ≥ 3.5 mm) | −168 g | −161 g | **High** on direction, **medium** on value | The value depends on the bearing chosen; very narrow planets raise alignment concerns. |
| 3 | `clearance_motor_and_case_min` 5 → 2 mm | −91 g | −92 g | **Medium** | Machined parts sit closer; the limit depends on wiring and cooling around the motor. |
| 4 | `sec_carrier_thickness` 5 → 3, `sun_coupler_hub_thickness` 4 → 3, `bearing_retainer_thickness` 2 → 1.5 | −76 g | −110 g | **Medium** | Aluminium is about 3× stronger and stiffer than PLA; engineering judgement, no stress check. |
| 5 | `Motor_case_thickness` 2.5 → 1.5, `base_plate_thickness` 4 → 2.5, `case_mounting_surface_height` 4 → 3 | −75 g | −67 g | **Medium** | Common machined-aluminium sizes; the base plate carries the motor, so be careful below 2.5 mm. |
| 6 | `clearance_planet`, `standard_clearance_1_5mm`, `clearance_sun_coupler_sec_carrier` 1.5 → 0.5 mm | −61 g | −70 g | **Medium–low** | `standard_clearance_1_5mm` is used in many places, not all of them print gaps; it would need splitting by role first. |
| 7 | `bearing_mount_wall_bolt_dia_multiple` 2 → 1.5 | −47 g | −36 g | **Low–medium** | Threads in aluminium allow thinner walls than plastic with inserts; the output load needs checking. |
| 8 | `planet_shaft_dia` 8 → 4 mm | −10 g | −9 g | **Low** | Small effect; the pin size should follow the bearing choice in #2. |
| 9 | Ring wall (`ringRadialWidthMM`) 5 → 3 mm | +4 g | +4 g | **High** that it doesn't help alone | With the ring smaller than the motor, the material just moves into the case-mounting ring. It only helps after #1. |
| — | `tight_clearance_3DP` 0.4, `loose_clearance_3DP` 0.8 | 0 g | 0 g | **High** they should differ for metal | CAD fits only; no mass effect. |

**Combined:**

| | U8_Lite, 6.5:1 | MN8014, 6:1 |
|---|---|---|
| Now | 1,224 g, 65.0 mm wide | 1,357 g, 67.5 mm wide |
| #1 + #2 | 847 g, 60.5 mm | 950 g, 63.1 mm |
| Everything | 672 g, 51.5 mm | 766 g, 54.1 mm |

## Would the Onshape CAD break?

Predictions from how the variables are used; the model was not opened (no Onshape API calls).
Each can be checked in the browser by typing the value into the SSPG document's variables.

| # | CAD changes? | Risk | Why |
|---|---|---|---|
| 1 | No (mass code only) | **None** | But the CAD still draws a one-piece ring + casing, not a steel ring in an aluminium housing. |
| 2 | Yes | **High** | The planet is drawn for two 3.5 mm bearing pockets, and the gap between them is drawn in the CAD, not sent from the code. A ~3.6 mm planet would make the pockets overlap. Needs a one-bearing planet in the CAD. |
| 3 | Yes | **Low–medium** | The CAD already handles values ≥ 5 (the gap grows when the ring is wider). Below 5 is untested: the chamfer, grip pattern and wire slot could reach the motor space. |
| 4 | Yes | **Medium–high** | Bolt heads are sunk into these plates (M5 head 5 mm, M3 head 3 mm); in 3 mm plates the counterbores cut through or leave zero thickness. |
| 5 | Yes | **High** (case wall), **medium** (others) | The grip pattern is cut 2 mm deep (`pattern_depth`), so a 1.5 mm wall gets holes. `case_mounting_bolt_depth` (4.5) is deeper than a 3 mm mounting surface. |
| 6 | Yes | **Medium–high** | Small clearances make faces touch or coincide, a common cause of Onshape boolean failures; one value drives many features. |
| 7 | Yes | **High** | The output bolt sits mid-wall, 3 mm from the bearing seat with a 6 mm wall; its M4 nut pocket (7 mm across flats) reaches 3.5 mm, cutting 0.5 mm into the seat. With 8 mm it clears by 0.5 mm. |
| 8 | Yes | **High** | The planet pin is an M5 bolt and can't pass through a 4 mm shaft; the shaft must also match the planet bearings' bore (8 mm). |
| 9 | Yes | **Low** | Only the ring OD changes, inside a case sized by the motor. |

## Suggested way forward

1. Do #1 in the mass code (no CAD risk); it changes metal results only, so the metal golden
   baselines are re-recorded in the same commit.
2. Try #3 by hand in the Onshape browser to see whether the CAD survives a 2 mm gap.
3. Plan the rest as a **metal SSPG variant**: a metal design block in `sspg_params.json` chosen in
   metal mode, plus CAD work for a one-bearing planet, smaller or shallower fasteners, a shallower
   grip pattern, and possibly a separate ring part.

## Caveats

- One gear set per motor. With other values the optimiser may choose a different design, so real
  savings differ somewhat.
- The suggested values are engineering judgement, not stress or tolerance calculations.
- The 3dp results and the Onshape interface are not affected by any of this.

## Reproduce

```bash
python tools/metal_analysis/sspg_mass_whatif.py U8_Lite 6.5
python tools/metal_analysis/sspg_mass_whatif.py MN8014 6
```

The script runs the SSPG optimiser for the motor and ratio (metal and 3dp), prints the metal
mass breakdown, then rebuilds the same gear set with each change and prints the new mass. It runs
in a temporary CAD folder and changes no files. Since change #1 is in the code, the script's base
already has the steel ring and aluminium housing (it also prints the mass the same gear set had
with the whole casing steel); the numbers in the tables above were made before, with #1 estimated
by re-weighing the non-ring part of the casing.
