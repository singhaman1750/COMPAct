# Actuator map v5

Released COMPAct actuator map: the best gearbox type and the whole actuator's mass, size, torque, speed and reflected inertia for each motor, gear ratio and material. Read it with `tools/actuator_map/map.py` (standalone: copy `map.py` and this folder into another project).

```python
from tools.actuator_map.map import ActuatorMap
amap = ActuatorMap("tools/actuator_map/maps/v5")
a = amap.actuator("U8_Lite", 9.3, "3dp")      # best type at 9.3:1
a.gb_type, a.mass, a.width, a.peak_torque, a.flags
```

Optimise with the smooth fits (the default, with derivatives); read the final design with `method="interp"`. `flags["fit_error_high"]` lists quantities whose fit is more than 5% off at some design.

## Contents

| File | |
|---|---|
| `fits.json` | everything `map.py` needs: fits, best types, motor values, gains, rules |
| `fits.md` | fit quality and best types per motor and material |
| `summary.md` | best type at each swept ratio |
| `table_<material>.csv` | every optimised design (one row per type and ratio) |
| `map.json` | where this map came from, its settings and warnings |
| `plots/fit_overview_<material>_<quantity>.png` | how well the fits follow the designs: every gearbox type with one motor (`tools/actuator_map/plot_fit.py` draws these and single types) |

## Source

- sweep run `full_v5`, COMPAct commit `373ddb7cd5a22260562e4179cb301b8e1c414fcd`
  - from run `full_v4` (commit `28bc426`): every case except metal SSPG; 3dp and other types are bit-identical at the new commit (golden check)
  - from run `sspg_metal_v5` (commit `373ddb7`): metal SSPG re-run with one MR128 planet bearing (PR #153)
- 33 motors, ratios 4-30 (step 1), materials 3dp, metal
- 7452 cases: 3801 with a design, 3621 without, 30 raised (counted as no design)

## Known issues

- **metal-model**: Metal values were set type by type (2026-11/12: one bearing per planet or the real bearing hole with a rim check, 2 mm walls and plates, 3 mm carriers, ring walls from a rim rule; docs/metal_<type>_mass.md). Steel gears are assumed carburised, case-hardened (allowable bending 400 MPa, mesh friction 0.1 greased). There is no metal CAD model: metal sizes come from the mass model only. The bearing-hole rim checks remove small-planet designs: 160 metal CPG, DSPG and WPG cases that had a design in v2 have none (re-run at 34d0256, after the metal PRs and before G1/G2/cost weights, they have none either). Metal SSPG planets hold one MR128 (8 x 12 x 3.5 mm, about 270 N static rating) since map v5 (one 688 before).
- **pin-load**: Planet pin loads exceed the planet bearings' static rating in many metal designs; no type rejects them (ISSUES.md, planet bearing load check). SSPG metal records it: table columns planet_pin_load_N and planet_bearing_overloaded, map flag flags['planet_bearing_overloaded']; 69 of its 123 designs are over the MR128's 270 N (every ratio of the 80 and 100 mm motors), and SSPG is the best metal type at 4-7:1 for most framed motors. Other types (CPG's two MR128 per planet, DSPG / INDSPG stage 2, ...) are not recorded; see docs/metal_<type>_mass.md.
- **bug30**: No contact (pitting) stress check in any type (ISSUES.md bug 30): for hardened steel this can set the face width before bending does, so metal face widths may be too narrow.
- **cost-weights**: Optimiser cost from 2026-12-03 (K_Width 0.01 per mm, relative ratio error): a design's ratio can be off the requested one (median under 2 % in most types; up to ~10 % in ICPG and ~7 % in DSPG at some ratios); the optimiser's width term is the planet face widths that add to the length, not the real actuator width.
- **bug13**: INDSPG raises instead of reporting 'no design' where it has none (ISSUES.md bug 13); those cases count as no design.
- **CAD6**: IDSPG stage-2 parts don't move in the CAD with smaller motors (RO80).
- **CAD7**: INWPG dependent output ring gear and bearing don't move in the CAD (RI80).
- **reflected-inertia**: Reflected inertia is ratio^2 x rotor inertia only; the gears' inertia is not included. Framed motors' rotor inertias are estimates (+-30 %).
- **heat-model**: heat_coefficient (from v3) is the winding's copper loss only (no iron or friction loss), with the cold (~25 C) line-to-line resistance and Kt from KV. T-Motor and MAD do not state their resistance convention (taken as line-to-line), and no maker states whether its peak current is phase amplitude, RMS or battery current.

## Warnings

- RO60 (3dp): no design in any gearbox type at any swept ratio; not in the map
- RO60 (metal): no design in any gearbox type at any swept ratio; not in the map
- MAD_5008_KV170 (metal): no design at ratios 12, 13
- MAD_5010_KV200 (metal): no design at ratios 12, 13
- MN5008_KV170 (metal): no design at ratios 12, 13
- RI80 (3dp): no design at ratios 12
- RI80 (metal): no design at ratios 12, 13
- RO80 (3dp): no design at ratios 9, 10, 26, 27, 28, 29, 30
- RO80 (metal): no design at ratios 9, 10, 27, 28, 29, 30
- RO100 (3dp): the best type is torque-capped (< 80 % of peak) somewhere in the range; check flags['torque_capped'] / ['no_full_torque_design']
- RO80 (3dp): the best type is torque-capped (< 80 % of peak) somewhere in the range; check flags['torque_capped'] / ['no_full_torque_design']
