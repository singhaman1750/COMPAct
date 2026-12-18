# Metal weight reduction: plan for the remaining types

Written 2026-11-30, after INDSPG (PR #142). One section per type, in the order I suggest doing them: the
inrunner (IN) types first, as you asked, then the outrunner (I) types. Nothing here is implemented; each
section ends with the questions to answer before I start it. Review them one at a time.

How the numbers were made: for each family I ran read-only analyses (part-by-part mass breakdowns and
cumulative "what-if" re-optimisations, by overriding metal values or patching the module in memory). The
repo was not changed. The scripts and raw outputs are in the session scratchpad
(`...\scratchpad\plan\<type>\`). The what-ifs are estimates of what each step does; the real
implementation re-runs every check (tests, 58 golden cases, CAD md5) step by step as for INDSPG, and the
numbers may move by a few grams.

## Overview

| Type | Golden case | Metal now | After the standard steps | With the type's extras | Width change |
|---|---|---|---|---|---|
| INSSPG type 1 | RI100 6.5:1 | 1,499 g | 1,254 g | – | −8 mm (est.) |
| INSSPG type 2 | RI100 6.5:1 | 1,274 g | 1,055 g | –15 g more with bug B1 fixed | −8 mm (est.) |
| INCPG dependent | RI100 10:1 | 1,320 g | 1,178 g (golden set would be 1,169) | – | −4.1 mm |
| INCPG independent | RI100 10:1 | 1,423 g | **1,440 g** (cost issue; golden set would be 1,288) | −31 g (X1) | −3.3 mm |
| INWPG dependent | RI100 20:1 | 1,673 g | 1,339 g | 1,265 g (thin output bearing) | −5 to −9 mm |
| INWPG independent | RI100 20:1 | 1,802 g | 1,451 g | 1,298 g (thin bearing + hollow sun) | −4 to −8 mm |
| ISSPG inside | RO100 6.5:1 | 1,782 g | 1,704 g | 1,576 g (RO80: 1,148 → 864 g) | −1 mm |
| ISSPG compact | RO100 6.5:1 | 1,702 g | 1,641 g | 1,562 g (RO80: 1,007 → 850 g) | −1 mm |
| ICPG | RO100 10:1 | 2,125 g | 1,949 g | 1,882 g; 1,800 g if one input bearing (CAD) | −3.3 mm |
| IDSPG | RO100 20:1 | 2,431 g | 2,075 g | 1,954 g (hollow stage-2 sun) | −8 mm |

## Decisions that come up in several types

1. **M1 planet bearings: the 688 does not fit everywhere.** Each type gets its own option:
   - INSSPG: option A (one 688), as SSPG/DSPG/INDSPG.
   - INCPG, ICPG, INWPG (compound/Wolfrom planets, two gears per planet): keep two small bearings with a
     hole that really fits them (option C, as CPG/WPG). But in ICPG the rim check removes the RO80 8:1 golden
     design, and in INWPG the MR128 rim check removes RI80 20:1 and RI100 15:1 (a smaller MR105 keeps them).
   - ISSPG: the 688 leaves no RO80 design; one or two MR128 with a rim check instead.
   - IDSPG: 688 in stage 2, two MR128 in stage 1 (as INDSPG kept its stage-1 needle bearing).
2. **M4 base plate**: most types use one key for the case wall and the plates. 2 mm for all (as INDSPG), or
   a new key to keep the base plate at 2.5 mm (as SSPG/WPG; costs 11–35 g per type)?
3. **Bugs that change 3dp results if fixed** (each type lists its own). As for INDSPG's step fix, I'd fix
   the plain formula errors (negative volumes) in both modes, and leave the ones that need a CAD look
   (double-counted bearings, part lengths) for a separate task unless you say otherwise.
4. **Lighter bearing choice** (ISSPG inside input bearing, ICPG input bearing, INWPG output bearing): the
   lookup picks the smallest bore, not the lightest bearing; on RO80 that is 149 g instead of 70 g. A metal-only
   rule "lightest bearing within N mm of the required bore" would serve all three (one shared option in
   `bearings_discrete`, off by default).
5. **Shape changes with no CAD** (sun hub web, carrier as a tube, hollow sun, thinner holder plates): each
   type marks them as extras. They are worth a lot in ISSPG, ICPG and IDSPG, but they are modelling
   assumptions. Say which you accept.
6. **The cost's width term** shows again: INCPG independent ends up 17 g heavier after all steps because a
   narrower, heavier gear set wins (the golden set would be 135 g lighter); IDSPG's cost also counts the
   stage-1 face width, which doesn't change the actuator width. Both are for the cost-weights task.
7. **Shared catalogue entry** `[25, 32, 4, 0.021]` in `CommonComponents.py`: 21 g looks like the
   25 × 37 × 7 mass; a 25 × 32 × 4 bearing is about 8 g. It changes 3dp for every type that picks it. Log it in
   ISSUES.md for now?

---

## INSSPG metal weight reduction: plan (types 1 and 2)

Read-only analysis, 2026-11-30, on branch `metal-indspg` (the repo was not changed). Module
`ActuatorandGearbox_INSSPG.py`, params `config_files/insspg_params.json` (no metal block yet; both types
read the same two blocks, `sspg_design_parameters` + `sspg_3DP_design_parameters`). Metal blocks will be
`insspg_type_1_metal_design_parameters` and `insspg_type_2_metal_design_parameters` (one per type, same
values). Type 1 = independent, type 2 = dependent (ISSUES bug 9).

Scripts and outputs are in this folder: `insspg_lib.py` (harness: overrides and patches),
`insspg_parts.py`, `insspg_whatif.py`, `m3_hub.py`, `m4_alt.py`, `final_only.py`, `bug4_check.py`, and
`parts_*.txt`, `whatif.txt`. Each optimisation takes 0–2 s, so I ran about 46 of them (under 2 minutes
in all).

**Width:** INSSPG never computes an actuator width. The results CSV writes `Actuator_width` = 0 (bug
B6). The widths below are my own estimate of the stack: 2 × `stator_casing_thickness` + stator height
+ secondary-carrier zone (`sec_carrier_thickness` + 1.5 + 0.8) + ring width + bearing step (1.5 + 0.8)
+ output bearing zone (bearing width + 0.8 + 1.5) + retainer (2). Use them for the changes, not as
absolute values. For reference, Onshape measured 69.56 mm (type 1) and 63.59 mm (type 2) on the
3dp golden designs.

### Current metal mass

Metal optimum today (steel gears and ring, aluminium structure; ring-steel split and sun hubs already
done). Gearbox structure = all aluminium parts (motor case, ring housing, carrier, secondary carrier,
retainer, sun hub).

| Case | Design | Total | Motor | Gearbox structure (Al) | Top 6 parts (g) |
|---|---|---|---|---|---|
| T1 RI100 6.5:1 (golden) | 24/54/132 m0.6, 3 pl, bearing 60×78×10 | **1,499 g**, ~63.4 mm | 500 | 585 | motor case 264, ring housing 177, planets 141 (3 × 47), output bearing 103, carrier 92, ring gear 66 |
| T2 RI100 6.5:1 (golden) | 25/56/137 m0.5 (6.48), bearing 55×72×9 | **1,274 g**, ~62.4 mm | 500 | 455 | ring housing 164, motor case 161, planets 101, output bearing 81, carrier 71, ring gear 57 |
| T1 RI80 6.5:1 | 25/56/137 m0.5 (6.48), bearing 55×72×9 | **1,220 g**, ~64.4 mm | 411 | 468 | motor case 210, ring housing 141, planets 101, output bearing 81, carrier 71, ring gear 57 |
| T2 RI80 5:1 | 30/45/120 m0.5, bearing 50×65×7 | **1,014 g**, ~62.4 mm | 411 | 339 | motor case 127, ring housing 117, sun (steel) 79, planets 60, ring gear 51, output bearing 50 |

Sub-volumes, T1 RI100 (aluminium, g): motor case = bottom plate 95 (solid Ø111 × 3.5 mm) + middle
wall 61 + upper casing 94 (rotor-bearing seat 28, plate 33, wall round the stator's top windings 32)
+ bottom boss 20 + bearing seat 13 − hole 18. Ring housing = bottom part 93 (3.5 mm plate over the
stator from the ring to the case OD, plus the bolt flange) + top mount 77 (8.5 mm wall round the output
bearing) + 7 small. Carrier = solid disc Ø60 × 10 mm, 76 g, + three arms 16 g.

For reference, the 3dp golden masses are 1,036 g (T1) and 899 g (T2): metal is 40–45 % heavier today.

### Why it is heavy

- **Motor case and ring housing (440 g of 585 g Al in T1 RI100).** One key, `stator_casing_thickness`
  (3.5 mm), sets the case wall, the solid Ø111 mm bottom plate and the ring housing's plate over the
  stator. Type 1 also has the upper casing that seats the rotor's upper bearing (94 g).
- **Planets 8 mm wide.** The width floor is two 3.5 mm planet bearings plus a 1 mm gap
  (`planet_bearing_width` × 2 + `planet_bearing_gap`, line 884). Steel needs only 2.9–3.9 mm. The
  planets are large (Ø28–32 mm), so 3 mm of width is 50–70 g of steel.
- **Output bearing and carrier.** The bearing's bore must clear the planets and the pin heads
  (`module × (Ns + Np) + 8.5 + 1.6`, line 425), so it is 55–60 mm (81–103 g). The carrier is weighed as a
  solid aluminium disc of the bearing's bore and width (58–76 g).
- **Ring housing top mount.** A wall of `case_mounting_wrench_size` + 1.5 = 8.5 mm round the output
  bearing (52–77 g). This is a "walls round bolts" item (M6), not done for any type.

### Proposed steps

All results are cumulative and re-optimised. The gear set never changed in the four main cases.

| Step | T1 RI100 6.5 | T2 RI100 6.5 | T1 RI80 6.5 | T2 RI80 5 |
|---|---|---|---|---|
| Now | 1,499 g / 63.4 | 1,274 / 62.4 | 1,220 / 64.4 | 1,014 / 62.4 |
| M1 (option A) | 1,404 / 60.4 | 1,199 / 59.4 | 1,145 / 61.4 | 957 / 59.4 |
| M3 | 1,374 / 58.4 | 1,173 / 57.4 | 1,119 / 59.4 | 935 / 57.4 |
| M4 | 1,262 / 55.4 | 1,066 / 54.4 | 1,034 / 56.4 | 855 / 54.4 |
| M7 | **1,254 / 55.4** | **1,057 / 54.4** | **1,027 / 56.4** | **847 / 54.4** |

### M1 planet bearings (option A proposed)

What the 3dp code assumes now:
- 2 bearings per planet at 1 g each, hard-coded in both mass functions (type 2 lines 1109–1111,
  type 1 lines 1363–1365).
- Bearing 12 × 3.5 mm (`planet_bearing_OD`, `planet_bearing_width`). The width floor is 2 × 3.5 + 1 = 8 mm
  (lines 884–886).
- Planet hole `planet_bore` 10 mm, which is smaller than the bearing's 12 mm OD. The mass code removes
  only a 10 mm hole over the whole width (lines 1092 / 1349). It is probably the CAD's shoulder between
  the two bearing pockets, so the mass is slightly too high: 0.3 g PLA per planet (bug B4).
- Count, floor and bearing size agree with each other, but none of them is a key.

Keys (3dp → metal):
- `planet_bearings_per_planet` (new) 2 → 1.
- `planet_bearing_mass_kg` (new) 0.001 → 0.00402.
- `planet_bearing_width` 3.5 → 5.
- `planet_bearing_OD` 12 → 16.
- `planet_bore` 10 → 16.
- `planet_min_rim_tooth_heights` (new) null → 1.2.
- `planet_shaft_dia` stays 8.

Code changes:
- Mass: read the count and mass keys instead of the literals (lines 1109–1110, 1363–1364).
- Width floor (line 884): `n × width + (n − 1) × gap`. For 3dp this gives 2 × 3.5 + 1 = 8.0 exactly.
- Rim check: add `planetHoldsBearingConstraint` (`module × (Np − 2.5) ≥ planet_bearing_OD + 2 × 1.2 × 2.25
  × module`) to INSSPG's own `singleStagePlanetaryGearbox`. It does not share SSPG's class. Call it
  with `passes_base` (lines 1728–1730) and in the PSC optimiser.

Result: planets and ring 8 → 5 mm. 57–96 g lighter, 3 mm narrower, same gears. The rim check does not
bind at 5–6.5:1, because the planets have 45–56 teeth. At 4:1 (T1 RI100) it rules out the 30-tooth
planets. With all steps, the 4:1 design becomes 42/42/126 with a 55×72×9 output bearing instead of
45×58×7: 1,217 → 1,162 g, about 6 mm narrower. SSPG behaved the same at 4:1.

Option C (keep two 8×12×3.5 bearings, set `planet_bore` 10 → 12, nothing else): saves only 6.5 g and the
width stays 8 mm. Option A is the clear choice, as for SSPG, DSPG and INDSPG.

Pin load (noted, not checked): twice the peak tooth force, 4.95 or 4.1 N·m / (3 × sun radius), is
about 460 N (T1 RI100), 530 N (T2 RI100), 440 N (T1 RI80) and 360 N (T2 RI80). That is under the 688's
static rating of 710 N, but over it if the 1.5 service factor is applied.

Risks:
- 3dp stays identical as long as the new keys default to 2 / 0.001 / null.
- 3 new keys go into `sspg_3DP_design_parameters`. Add them to both `insspg_type_*_variables.json` as
  code_only, and raise `tests/variable_helpers.py` code_only from 65 → 68 for both types (68 → 69 with
  M7's key).
- The metal golden files `insspg_type_1/2__RI100__6.5__metal.json` change.
- `tests/test_metal_ring_mass.py` `INSSPG_METAL_DESIGNS` masses (1.499 / 1.274) change.
- Metal has no CAD. The 3dp CAD draws two bearing pockets.

### M2 motor-to-case gap: does not apply

The case wraps the stator directly at `Stator_OD`, so there is no gap.
`clearanceMotorandCaseMM` (2.3) is in the older block but is never read.

### M3 plates

Keys (3dp → metal):
- `sec_carrier_thickness` 5 → 3.
- `bearing_retainer_thickness` stays 2.
- Sun hub `sun_coupler_hub_thickness` 4 → 3 is the standard step, but I suggest keeping it at **4** for
  INSSPG. The reasons are below.

No code change. The secondary carrier also sets the ring housing's bolt-flange height and the sun's
length (`fw_s_used`).

Result: 21–30 g lighter and 2 mm narrower.

Why the sun hub should stay 4 mm:
- In INSSPG a thinner hub makes the sun longer. `fw_s_used` contains `− sun_coupler_hub_thickness`
  (type 1) and `Rotor_height − 2 − hub` (type 2, also the sun's upper support). So 3 mm saves 0.2 g in
  type 1 and *adds* 1.3 g in type 2 (`m3_hub.py`).
- The hub's countersunk M4 heads are 3.0 mm deep (`rotor_mount_hole_CSK_head_hight`). In a 3 mm hub
  nothing would be left under them.

Risks:
- 3 mm secondary carrier: the M5 planet-pin nut (8 mm across flats) and the M3 heads of the carrier arm
  bolts must sit outside the plate, as assumed for SSPG.
- In type 2 the secondary carrier also seats the 25×32×4 sun bearing. Its support ring is unchanged.
- Once bug 4 is fixed, the type-2 flange height goes negative with M3 (see B1).

### M4 motor case

Keys (3dp → metal):
- `stator_casing_thickness` 3.5 → 2, as INDSPG.
- `stator_bearing_support_casing_thickness` (type 1 upper plate, 2.5, weighed as 1.75 mm) stays.

No code change. Result: 80–112 g lighter (case −54 to −80 g, ring housing −26 to −37 g) and about
3 mm narrower. This is the biggest single step.

Option:
- 2 mm everywhere (INDSPG's choice; above).
- A 2.5 mm plate, closer to SSPG's 2.5 mm base plate. With one key for both wall and plates,
  2.5 everywhere gives T1 1,291 g, T2 1,090 g: about 35 g heavier than 2 mm.
- A 2 mm wall with 2.5 mm plates needs a new key, because one key drives the wall, the bottom plate
  and the ring housing's plate.

Risks:
- The ring housing's bolt flange starts at `Stator_OD/2 − hole/2 − stator_casing_thickness − 0.75`
  (lines 1429, 1441, type-2 1200). A thinner case moves its inner edge outwards: 9.25 → 6.25 mm wide
  (B8). Check that it still covers the stator's M3 holes.
- `stator_casing_hole_socket_head_dia` 7.25 counterbores and the type-2 sun bottom bearing seat
  (`5 − (t − 1.5)`) sit in this plate.
- No negative volumes at t = 2 (checked: type-2 sun bottom part 2 mm, bearing seat 4.5 mm).

### M7 ring walls

Keys (3dp → metal):
- `ringRadialWidthMM` 4 → 3. It is in `sspg_design_parameters`; the override works because `build`
  merges both blocks first.
- `ring_min_rim_tooth_heights` (new) null → 1.2.

Code changes:
- Port `getRingWallMM()` into INSSPG's `singleStagePlanetaryGearbox`.
- The actuator reads `ringRadialWidthMM` once in `__init__` (line 361). It must take `getRingWallMM()`
  in `setVariables` (the module changes), so that the mass code (lines 1034, 1292) and the CAD value
  `ringRadialWidthMM` use it.

Result: 7–10 g lighter, no width change.

Max-diameter and ring-fits:
- INSSPG's max-diameter rule (`gearbox_runner.py` 163–164 / 172–173: stator OD − 5.5 − 3 − 0.4 = 95.1 mm
  ring PCD for RI100) does not use the ring wall. So it needs no change.
- Without a ring-fits check, a module-1.2 ring at the 95.1 mm limit would be 104.6 mm OD instead of
  today's 103.1. That still fits inside the 2 mm case OD (108 mm, or 89 mm for RI80 against 76.1 +
  9.5 = 85.6 mm).
- Option: add `ringFitsConstraint` (ring OD ≤ max PCD + 2 × 4 mm, today's largest ring) or not. It
  binds only above module 0.76 near the limit; none of the cases here.

Risks:
- New key: code_only count +1.
- 3dp stays at the fixed 4 mm (null).

### Type-specific extras looked at, not proposed

- **Thinner output bearing:** the bore lookup table (`CommonComponents.bearings_discrete`, ID branch)
  has nothing lighter within +7 mm of the bores needed. The 618-series sizes are already thin, and
  63.5×76.2×6.35 is only in the OD table. A thin-section catalogue would be a separate change.
- **Carrier disc:** solid Ø`bearing_ID` × `bearing_height` aluminium (58–76 g). A real output carrier
  would be pocketed, but that is a mass-model and CAD question, not a value. Also see B3.
- **Top-mount wall (8.5 mm round the output bearing, 52–77 g):** this is M6, not done for any type.

### Bugs found

| # | Where | Effect | 3dp impact if fixed | Suggested fix |
|---|---|---|---|---|
| B1 | Type 2 `_getMassKG_3DP_type2`: old ring block L1197–1203 overwrites the new block L1166–1193 (ISSUES bug 4) | Metal golden housing 164 → 149 g (−15 g) with the new block; RI80 5:1 117 → 115 g. **Also:** the new block's flange height `sec_carrier − (stator_height − bottom_step − Rotor_height) + clearance_planet` (L1176 / L1189) is 1.5 mm for RI100 today and **−0.5 mm with M3**, so it would give a negative volume once bug 4 is fixed | Yes: type-2 3dp ring housing 75 → 69 g PLA, re-record type-2 baselines | Delete the old block (with CAD check); clamp that height at ≥ 0, as INDSPG's step |
| B2 | Type 1 L1333 `(14/2)** - (...)**2` (ISSUES bug 10) | Sun bottom ring almost zero: missing ~2.4 g PLA / ~5 g Al | Yes (type 1) | `(14/2)**2 - ...` after the CAD check |
| B3 | Carrier mass computed twice: L1058–1061 (type 2) / L1316–1319 (type 1) are overwritten by L1158 / L1412 | The planet pins (`carrier_shaft`, 2 × numPlanet × Ø8 × (fw + 3) mm) are not weighed at all: ~3.3 cm³ (4 g PLA; 9 g Al or 26 g steel at fw 8) | Yes | Ask the designer what the pins are (printed shafts or steel pins); add them once, delete the dead block |
| B4 | `planet_bore` 10 < `planet_bearing_OD` 12 (insspg_params.json); mass L1092 / L1349 | Planet weighed with a 10 mm hole over its full width; the two 12 mm pockets (7 of 8 mm) are not removed: +0.3 g PLA, +2 g steel per planet | Tiny (mass only) | Leave for 3dp; metal sets bore 16 (M1) |
| B5 | Planet bearing count and mass hard-coded L1109–1111, L1363–1365; floor L884–886 | Consistent today, but cannot be changed per material | None if keyed with 3dp defaults | Keys in M1 |
| B6 | No `actuator_width`; results CSV L1646 writes 0 | Width is not reported and not in the cost (the cost uses planet face width) | CSV column changes (golden `results_files`), not mass or design | Add a width from the CAD stack (needs the Onshape models), separate task |
| B7 | Type 2 rotor-bearing masses typed in, L1108 (ISSUES bug 6); OD lookups L470–496 return a bearing larger than the space (ISSUES bug 5) | Known, open | Yes | As in ISSUES |
| B8 | Bolt-flange inner radius uses `stator_casing_thickness` (L1429, L1441; type 2 L1200) | A thinner case narrows the flange round the stator holes (M4) | No (3dp value unchanged) | Check in the CAD whether the flange really depends on the wall |
| B9 | `gearbox_mass` adds literal +0.01 kg (type 2, L1235) / +0.02 kg (type 1, L1488), not in the actuator mass | Only `opt_parameters[14]` | No effect on the optimum | Explain or remove |
| B10 | Literals in the mass code: Ø50 boss (L1389), −2.5 (L1134 / L1388), four Ø9/Ø5.5 × 2 bosses (L1139), +2 (L1075), Ø14 (L1333) | They do not follow metal values | — | Keys when the CAD is checked |

### Expected result

All steps: M1A, M3 (secondary carrier 3, hub kept 4), M4 (2 mm), M7. With a 3 mm hub, T1 is 0.2 g
lighter and T2 1.3 g heavier.

| Case | Now | After all steps | Width now → after (est.) |
|---|---|---|---|
| T1 RI100 6.5:1 (golden) | 1,499 g | **1,254 g** (−245 g, −16 %) | 63.4 → 55.4 mm |
| T2 RI100 6.5:1 (golden) | 1,274 g | **1,055 g** (−219 g, −17 %) | 62.4 → 54.4 mm |
| T1 RI80 6.5:1 | 1,220 g | **~1,027 g** (−193 g) | 64.4 → 56.4 mm |
| T2 RI80 5:1 | 1,014 g | **~847 g** (−167 g) | 62.4 → 54.4 mm |
| T1 RI100 4:1 | 1,217 g (30/30/90) | 1,162 g (42/42/126; rim check) | 60.4 → 54.4 mm |

The same gear sets are kept at 5–6.5:1. The cost-weight problem (narrower but heavier wins) did not
show here, because every planet sits on the 5 mm bearing floor. Type 2 RI100 keeps 6.48:1 because of
its carrier-fit check (`check_type2_geometry`), not the cost. Fixing B1 would take about 15 g more
off type 2.

### Questions for the user

1. M1: option A (one 688, 16 mm hole, rim check) as for SSPG, DSPG and INDSPG? Option C saves only
   6.5 g.
2. M3: keep the sun hub at 4 mm for INSSPG (no gain at 3 mm, and the 3 mm countersinks would cut
   through)?
3. M4: `stator_casing_thickness` 2 mm for wall and plates (as INDSPG), or 2.5 mm (about 35 g
   heavier)? Or a new key for 2 mm wall and 2.5 mm plates?
4. M7: add a ring-fits check (ring OD ≤ today's largest, max PCD + 8 mm), or none, since the max-diameter
   rule here does not use the wall?
5. B1 (type-2 ring block, ISSUES bug 4): fix it now with a ≥ 0 clamp on the flange height (changes
   3dp type 2), or leave it for the CAD check?

---

## INCPG metal weight reduction: plan (both variants)

Read-only analysis, 2026-11-30. Variants `incpg_dependent` and `incpg_independent`
(`ActuatorAndGearbox_INCPG_dependent.py`, `ActuatorAndGearbox_INCPG_independent.py`; params
`incpg_dependent_params.json` and `incpg_independent_params.json`, which have no metal block yet).
Cases: RI100 10:1 (golden) and RI80 10:1. Metal means steel gears (7850) and aluminium structure (2700).
The rotor hub is aluminium in both modes.

Scripts and outputs are in `C:\Users\Asus\AppData\Local\Temp\claude\7a4a37acbe89d923\55c5c054-c702-4d3a-8b2c-d580e69ca4ae\scratchpad\plan\incpg\`:
- `incpg_parts.py`: the optimum, its part masses and sub-volumes.
- `incpg_whatif.py`: cumulative what-ifs. The step keys are overrides. The code changes are made on an
  in-memory copy of the module. Nothing is written to the repo.
- Outputs: `base.txt`, `wA_*.txt`, `wB*.txt`, `wM4_dep_RI100.txt`.

An INCPG optimisation takes 1–11 s. I ran about 55 of them, which is more than the brief's ~25, but
they took under 5 minutes in all.

### Current metal mass

Grams. "Gearbox structure" is the aluminium part of the motor case plus the gearbox housing (the steel
ring is listed on its own).

| Case | Gears | Total | Motor | Gearbox structure (case + housing) | Top 6 parts |
|---|---|---|---|---|---|
| dep RI100 10:1 (golden) | 21/54/30/105 m0.6 n3, fw 3.43+4.88 | **1320.4** (w 59.82) | 500 | 383 (167 + 216) | housing 216, motor case 167, planets 89, output bearing 81, carrier 77, sun steel 36 |
| indep RI100 10:1 (golden) | 21/54/30/105 m0.6 n3, fw 3.43+4.88 | **1423.0** (w 67.07) | 500 | 354 (158 + 196) + rotor-top-bearing holder 119 | housing 196, motor case 158, rotor-top holder 119, planets 89, output bearing 81, carrier 77 |
| dep RI80 10:1 | 21/57/33/111 m0.5 n3, fw 4.09+5.43 | **1036.3** (w 61.02) | 411 | 294 (130 + 164) | housing 164, motor case 130, planets 78, carrier 56, output bearing 50, ring 33 |
| indep RI80 10:1 | 21/58/35/114 m0.5 n3, fw 4.08+5.13 | **1163.0** (w 70.46) | 411 | 272 (124 + 148) + rotor-top holder 111 | housing 148, motor case 124, rotor-top holder 111, planets 83, carrier 56, output bearing 50 |

Sub-volumes for dep RI100 (from `incpg_parts.py`):
- Motor case: base plate (4 mm, from 112 mm across to the 27 mm bearing hole) 100 g; wall 67 g.
- Housing:
  - output-bearing holder (89 mm across, 11 mm tall) 64 g
  - case-mounting plate (4 mm) 52 g
  - aluminium ring band, from the steel ring out to 90.4 mm, 45 g
  - wall round the stator top 28 g
  - casing round the big planets (5 mm wall) 28 g
- Carrier: solid disc from 13 mm to 55 mm across, 11 mm thick, 67 g; pins 10 g.
- Sun (dep): rotor-top journal (25 mm across, solid steel) 19 g; gear 19 g; aluminium hub 15 g; bottom journal 9 g.
- Planet (each): big 20 g (32.4 mm across, 3.43 mm wide); small 9 g.

Independent RI100: the rotor-top-bearing holder (119 g) is a 4.25 mm plate across the stator top
(82 g), plus the wall round the stator top (25 g) and the bearing boss (13 g).

### Why it is heavy

- **Motor case and the plates that use its thickness:** 37–45 % of the structure. One key,
  `motor_case_thickness` (dep 4 mm, indep 3.5 mm), sets the case wall, the base plate, the
  case-mounting plate and the wall round the stator top. The base plate alone is a 4 mm disc across
  the whole motor (100 g at RI100).
- **Gearbox housing:** 150–216 g. The output-bearing holder is wide: the bearing's OD plus two M4
  nuts plus 3 mm. The case-mounting plate and the 5 mm casing (`ring_gearbox_casing_thickness`) wrap
  the big planets.
- **Independent only:** the rotor-top-bearing holder (110–119 g). Its plate thickness comes from a
  formula (bearing width + 2 − space above the rotor; 4.25 mm at RI100, 6.75 mm at RI80), and the
  plate runs right across the stator top.
- **Carrier:** 56–77 g. It is a solid aluminium disc filling the output bearing's bore (bearing
  width + 2 mm). No key sets this.
- **Planets:** 78–89 g. They are steel, with a 9.5 mm hole although the 12 mm bearings sit inside
  them (bug B1). The secondary carrier is 6 mm (`sec_carrier_thickness`) and the sun hub 5 mm
  (`sun_coupler_hub_thickness`).

### Proposed steps (in order)

The 3dp values stay. Every new key also goes into `incpg_3DP_design_parameters` with a value that
reproduces today's 3dp result. M2 is not needed: the motor case's bore is the stator OD, so there is
no motor-to-case gap (dep :1867, indep :1869). M5, M6 and M8 are not done, as for the other types.

Cumulative what-ifs (overrides plus in-memory code), metal, grams / actuator width in mm:

| Step | dep RI100 | indep RI100 | dep RI80 | indep RI80 |
|---|---|---|---|---|
| W0 now | 1320.4 / 59.82 | 1423.0 / 67.07 | 1036.3 / 61.02 | 1163.0 / 70.46 |
| W1 M1 (option C) | 1330.9 / 60.24 (18/54/36/108) | 1578.9 / 67.75 (21/63/42/126) | 1025.4 / 61.02 | 1152.4 / 70.46 |
| W2 + M3 | 1292.8 / 57.24 | 1540.3 / 64.75 | 992.2 / 58.02 | 1126.5 / 67.46 |
| W3 + M4 (mount plate 2.5) | 1175.9 / 55.74 | 1461.6 / 63.75 | 903.2 / 56.52 | 1059.4 / 66.46 |
| W4 + M7 | 1173.9 / 55.74 | 1459.4 / 63.75 | 901.5 / 56.52 | 1057.7 / 66.46 |
| W5 + X2 casing 2 mm | 1160.7 / 55.74 | 1434.1 / 63.75 | 891.6 / 56.52 | 1035.7 / 66.46 |
| All, mount plate kept at its 3dp value (4 / 3.5) | 1178.1 / 55.74 | 1439.6 / 63.75 | 901.0 / 56.52 | 1040.4 / 66.46 |

The gears stay as in W0 unless a gear set is shown.

### Step 1: M1, planet bearings (option C: keep two MR128 per planet, as in CPG)

**What the 3dp code assumes:**
- Two 8 × 12 × 3.5 mm bearings (MR128) per planet, one in each gear, with a 1 mm gap.
- Mass 1 g each. This is hard-coded at dep :2090–2091 and indep :2108–2109, and is about right.
- The planet hole in the mass is `planet_bearing_ID + 1.5` = 9.5 mm, smaller than the bearing's 12 mm OD
  (bug B1).
- The width floor is 3.5 + 0.5 = 4 mm per gear, but it only applies when the two widths together are
  under 8 mm (bug B2). The golden metal big planet is 3.43 mm wide while holding a 3.5 mm bearing.
- `planetPCDConstraint` checks the small gear's pitch circle (not its root) against 12 + 2 mm.

**Keys (3dp → metal):**
- `planet_bore`: new key, 9.5 (= today's formula) → 12.
- `planet_min_rim_tooth_heights`: new key, null → 1.2.

**Code:**
- The mass function uses `planet_bore` instead of `planet_bearing_ID + standard_clearance_1_5mm`
  (dep :2022, indep :2045).
- New rim check (CPG's `planetHoldsBearingConstraint`): `m·(Np − 2.5) ≥ 12 + 2·1.2·2.25·m` for both
  planet gears. Add it to the optimiser's constraint chain (dep :2443–2449, indep :2465–2470). At
  module 0.5 each gear needs at least 32 teeth; at 1.2, 18 teeth. No module is rejected.
- Per-gear width floor (4 mm each, whatever the sum): fix the `if` at dep :1622 and indep :1631.

**What-if:**
- RI80 keeps its gears and gets 11 g lighter (the larger hole only).
- RI100 dep changes gears (18/54/36/108) and is 10 g heavier.
- RI100 indep jumps to 21/63/42/126 (a 60 mm output bearing), 156 g heavier.

Why the RI100 cases get heavier: the per-gear floor lifts the big planet from 3.43 to 4 mm. The cost
counts 1 mm of planet width as 200 g, so a narrower but heavier set wins (the known cost-weight issue).
With the golden gear set kept, every step is lighter: see the expected-result notes.

**Option A, one 688 (8 × 16 × 5, 4.02 g) per planet in the big gear:**
- 16 mm hole in the big gear, 9.5 mm in the small gear.
- Big gear at least 5 mm wide; rim check on the big gear only.
- W1 results: 1349.0, 1591.9, 1043.4 and 1170.7 g. That is 13–18 g heavier than option C in every
  case, plus a 5 mm bearing for a planet about 10 mm wide.
- I recommend option C (CPG's choice for the same planet layout).

**Risks:**
- 3dp stays identical: 9.5 is the formula's exact value; the floor and the rim check apply in metal
  only (or see question 2).
- Pin load is a known limit, not checked. The peak load per planet is the sun tooth force plus the
  ring tooth force, about 650–840 N at the motor's peak torque. Two MR128 together are rated about
  540 N static, so the bearings are over their static rating in every case. A 688 (710 N) would be
  0.9–1.2×.

**Tests:**
- `variable_helpers.py` code_only counts: dep 23 → 25 and indep 22 → 24 (+1 if the floor gets a key).
- Add `planet_bore` and `planet_min_rim_tooth_heights` to both `config_files/variables/incpg_*_variables.json`.
- New `tests/test_incpg_metal_planet_bearing.py`.
- Re-record the two RI100 metal golden baselines and `test_metal_ring_mass.py` `INCPG_METAL` (:736).

### Step 2: M3, plates

**Keys (3dp → metal):** `sec_carrier_thickness` 6 → **3**, `sun_coupler_hub_thickness` 5 → **3**.
The output bearing retainer stays 2 mm (`bearing_step_width`, which is also used for the steps). No
code change.

**What-if:** 26–39 g lighter and 3 mm narrower in every case, with the same gears.

**Risks:**
- INCPG's sun hub is aluminium, not steel as in SSPG and CPG. The rotor hub's four M4 screws thread into
  it, and 3 mm of aluminium gives about 4 threads. Option: keep the hub at 4 mm (about 3–4 g more).
- The M5 planet-pin nut must sit outside the 3 mm secondary carrier, as SSPG assumed.
- In indep, the CAD's sun length (`fw_s_used`, :859) grows when the hub gets thinner; the mass model's
  sun length does not (see B6).

### Step 3: M4, motor case

**Keys (3dp → metal):**
- `motor_case_thickness` (dep 4 / indep 3.5) → **2**. This is the wall, and the wall round the stator top.
- New key `base_plate_thickness` (3dp = today's `motor_case_thickness`) → **2.5**.
- New key `case_mounting_plate_thickness` (3dp = today's `motor_case_thickness`): see the option below.

**Code:** `motor_case_thickness` today sets the wall, the base plate, the case-mounting plate and the wall
round the stator top. The split needs these lines:
- base plate: dep :1878, indep :1880
- case-mounting plate: dep :1929, indep :1947
- the dep sun bottom journal height: :1992
- the indep casing height: :1928
- `actuator_width`: dep :874, indep :863 (its first term is the base plate)

**What-if (W3, mount plate 2.5):** 67–117 g lighter, 1–1.5 mm narrower, same gears.
Dep RI100 alone (`wM4_dep_RI100.txt`):

| Case wall / base / mount plate | Mass |
|---|---|
| all 2 mm | 1187.0 g |
| base 2.5 | 1199.0 g |
| base 2.5, mount plate 2.5 | 1204.5 g |
| base 2.5, mount plate 4 | 1221.0 g |

**Option, the case-mounting plate:**
- It joins the motor case top to the gearbox casing: INCPG's "mounting surface".
- SSPG kept its mounting surface at 4 mm. Keeping 4 / 3.5 mm here costs 17 g (dep RI100), 5 g (indep
  RI100) and 9 g (dep RI80) more than 2.5 mm.
- In indep a thinner plate makes the casing above it taller, so it saves little.

**Risks:**
- The case-mounting bolts (M3 dep, M4 indep) may go into the 2 mm wall. I can't see this without the
  CAD; it belongs to M6.
- The CAD has its own `case_mounting_surface_height` (4), which the mass model never uses (see B9).

### Step 4: M7, ring wall

**Keys (3dp → metal):** `ringRadialWidthMM` 3 → 3, new key `ring_min_rim_tooth_heights` null → **1.2**.

**Code:**
- The steel ring's OD today is pitch + module + 2 × 3 mm, a 3.3 mm wall at m0.6 (dep :1864, indep :1866).
- Use `getRingWallMM()`, as in CPG (wall from the pitch circle = max(3, 1.25m + 1.2·2.25m) =
  max(3, 3.95m)).
- Also use it for the gearbox class's `getOuterRadiusRingM` (:440).

**Ring-fits check:**
- Today the steel ring is clipped with `min(ring_OD, ring_OD_used)` (dep :1950, indep :1967).
  Change it to `ring_OD_used = max(holder OD, casing OD, ring_OD)`.
- This is bit-identical in 3dp: the ring can't exceed the casing there, because Np_small ≤ Np_big and
  the casing is 5 mm.
- In metal (casing 2 mm, wall 3.95m) the ring could exceed the casing only at module ≥ ~0.9 with
  Np_big − Np_small ≤ 2.
- The max-diameter rule (big-planet envelope ≤ 0.8 / 0.85 × motor OD, :422) doesn't include the ring
  or the casing, so it stays right.

**What-if:** 2–3 g lighter (the 0.3 mm of steel becomes aluminium at m0.5–0.6).

**Risks:** `test_metal_ring_mass.py` :767 and :785 use the old ring formula for metal; the metal test
needs the new wall. 3dp is unchanged.

### Step 5 (type-specific): X2, gearbox casing wall

**Key (3dp → metal):** `ring_gearbox_casing_thickness` 5 → **2**, as WPG's gearbox casing 4 → 2.
No code change.

**What-if:** 10–25 g lighter, same width and gears.

**Option:** 3 mm, for about 2/3 of the saving.

**Risk:** if the case-mounting bolts pass through this wall, 2 mm is too thin (M6, not checked).

### Optional (type-specific, indep only): X1, rotor-top-bearing holder plate

**Idea:** a new key for the holder's plate (null in 3dp keeps the formula; for example 2.5 in metal).
The bearing boss (`rotor_top_bearing_holder_extrude`, already counted) still seats the bearing.

**Code:** indep :1888–1902.

**Estimate (after M4; not run):** RI100 about 31 g lighter, RI80 about 48 g lighter (its plate is 6.75 mm).

**Risk:** this changes the part's shape, not only a thickness; with no metal CAD it is a modelling
assumption. Also, `actuator_width` uses the holder thickness, which would then mean the boss.

### Bugs found

| # | Where | Effect | 3dp impact if fixed | Suggested fix |
|---|---|---|---|---|
| B1 | dep :2022, indep :2045 | The planet hole is 9.5 mm (`planet_bearing_ID + 1.5`), but the 12 mm MR128s sit inside the planet (as `planetPCDConstraint` assumes). Each planet is overweighted: about 3.3 g steel (metal golden), about 2.6 g PLA (3dp golden). | Yes (3dp masses change by about 8 g; designs probably not). | Metal-only `planet_bore` key (step 1); 3dp 9.5. |
| B2 | dep :1622–1627, indep :1631–1636 | The 4 mm per-gear floor applies only when the two planet widths together are under 8 mm. The golden metal big planet is 3.43 mm wide with a 3.5 mm bearing in it. | None on the golden cases (3dp planets are 18–31 mm wide). Possible only where a 3dp gear is under 4 mm. | Apply the floor per gear; metal-only switch, or both modes after a 3dp sweep (question 2). |
| B3 | dep :595–606, indep :596–607 | `planetPCDConstraint` uses `moduleBig` for the small planet and checks the pitch circle, not the root. At m0.5, Np_small 29 (indep allows 18 teeth) leaves a 0.6 mm rim round the bearing. | Yes. | Leave 3dp; metal uses the rim check (step 1). |
| B4 | `CommonComponents.py`:114 | Catalogue row `[25, 32, 4, 0.021]`: a 25 × 32 × 4 mm bearing (6705) weighs about 8–9 g; 21 g is the 25 × 37 × 7 row's mass. It is dep RI100's rotor top bearing (bore ≥ 25), and any ID lookup between 21 and 25 mm in any type lands on it. | Yes, across types (about −13 g where it is chosen). | Correct the mass after checking a catalogue; a cross-type commit with golden re-record. `tests/test_common_components.py`:25 asserts 0.021. |
| B5 | dep :1875–1876 | The dependent motor case's bearing boss round the rotor bottom bearing is computed but never added to the volume (indep adds its boss at :1882). About 2 g PLA, 4–6 g aluminium missing. | Yes (small). | Add it, or delete the dead lines. |
| B6 | indep :859 vs :2002 | The CAD's sun length (`fw_s_used` = 2 + bearing width − hub + 2 + 1.5 + secondary carrier + 1.5 + planets) is 5–6 mm longer than the mass model's (planets + 1.5 + secondary carrier + 1.5). About 5 g steel. | Yes. | Check against the CAD first. |
| B7 | dep :1813, :1864, :440 | Three ring-OD definitions: pitch + m + 2w (mass), pitch/2 + 1.25m + w (`RingOuterRadiusMM`, unused), pitch/2 + w (`getOuterRadiusRingM`). | No (only the first is used in the mass). | One `getRingWallMM()` (step 4). |
| B8 | dep :1950, indep :1967 | `min(ring_OD, ring_OD_used)` silently clips the steel ring if it were larger than the housing. | No (never larger in 3dp). | `ring_OD_used` includes `ring_OD` (step 4). |
| B9 | dep :1929, indep :1947 | The case-mounting plate uses `motor_case_thickness` (indep 3.5) while the CAD has `case_mounting_surface_height` (4), which the mass model never reads. | Yes for indep, if it should be 4. | Check against the CAD; the M4 key `case_mounting_plate_thickness` makes it explicit. |
| B10 | dep/indep `mitStressAnalysisMinFacewidth` | The floor is applied to the small planet's tooth width, but the small planet body is 1.5 mm wider than its teeth (`fwPlanetSmallMM + 1.5` in the mass), so the bearing would fit with 2.5 mm of teeth. | n/a | Note only; it only matters when the small planet sits at the floor (indep RI100 W1). |

Other observations:
- **Cost-weight issue, seen strongly here.** With all steps, indep RI100 chooses 21/63/42/126
  (1439.6 g) over the golden set (1288.2 g) because its planets total 8.0 mm instead of 8.88 mm.
  Dep RI100 chooses 18/54/36 (1178.1 g) over the golden set (1168.9 g). With the planned weights
  (0.01 per mm of actuator width, ratio error relative):
  - dep RI100 picks 21/58/35/114 m0.5: 1087.4 g, 56.12 mm
  - indep RI100 picks 21/58/35/114 m0.5: 1214.5 g, 63.87 mm
  - RI80 doesn't change
  (These runs had the mount plate at 2.5.)
- Known issue 15: `actuator_width` for INCPG dep is 1.25–2.75 mm wider than the CAD. Not changed here.

### Expected result

All five steps: option C, M3, M4 with the mount plate kept at 4 / 3.5, M7, casing 2 mm.

| Case | Now (g / mm) | After all steps (g / mm) | Change | Notes |
|---|---|---|---|---|
| dep RI100 10:1 | 1320.4 / 59.82 | 1178.1 / 55.74 | −142 g, −4.1 mm | Gears 18/54/36/108. The golden set would be 1168.9 g; new cost weights give 1087 g. |
| indep RI100 10:1 | 1423.0 / 67.07 | 1439.6 / 63.75 | +17 g, −3.3 mm | Cost-weight issue: 21/63/42/126 wins. The golden set would be 1288.2 g (−135 g); new cost weights give about 1227 g. |
| dep RI80 10:1 | 1036.3 / 61.02 | 901.0 / 56.52 | −135 g, −4.5 mm | Same gears. |
| indep RI80 10:1 | 1163.0 / 70.46 | 1040.4 / 66.46 | −123 g, −4.0 mm | Same gears. |

With the mount plate at 2.5 mm instead: a further 5–17 g lighter. With X1 (indep only): a further
about 31 g (RI100) and 48 g (RI80) lighter, estimated.

### Questions for the user

1. **M1 layout:** keep two MR128 per planet with a 12 mm hole and a rim check on both gears (option C,
   as CPG)? One 688 in the big gear (option A) is 13–18 g heavier in every case.
2. **Width floor (B2):** fix the per-gear floor in metal only (3dp bit-identical), or in both modes? No
   3dp golden case changes, but other 3dp designs might.
3. **M3 sun hub:** INCPG's hub is aluminium with the rotor hub's M4 screws threaded into it. 3 mm
   (about 4 threads) or keep 4 mm?
4. **M4 case-mounting plate:** keep the 3dp value (4 dep / 3.5 indep), as SSPG's mounting surface, or 2.5?
5. **X2 gearbox casing** (`ring_gearbox_casing_thickness`) 5 → 2 mm (WPG precedent) or 3 mm?
6. **X1 (indep):** thin the rotor-top-bearing holder plate to 2.5 mm (a shape change, about 31–48 g)?
7. **B4 catalogue mass** (25 × 32 × 4 at 21 g): fix it now as a cross-type change, or log it in
   ISSUES.md for later?

---

## INWPG metal weight-reduction plan (dependent and independent)

Read-only analysis. Nothing in the repo was changed. Scripts and outputs are in this folder (`parts.py`,
`whatif.py`, `fixeval.py`, `feas.py`, `p_*.txt`, `w_*.txt`, `a_*.txt`, `fixeval.txt`, `feas*.txt`).
Cases: RI100 20:1 (golden) and RI80 20:1, for both variants. INWPG has no metal block yet, so "metal now" is the
3dp design values with steel gears and aluminium structure. Each optimisation took about 15 s; 29 were run.

### Current metal mass

| Case | Total | Width | Gears | Motor | Gearbox structure (Al) | Top 6 parts (g) |
|---|---|---|---|---|---|---|
| dep RI100 20:1 (golden) | **1,673** | 68.3 | 18/36/21, m0.8, 3 planets | 500 | 680 | housing 281, motor case 167, output bearing 134, planets 125, small-ring housing 82, small ring gear 73 |
| dep RI80 20:1 | **1,403** | 71.6 | 18/36/21, m0.7, 3 | 411 | 572 | housing 238, motor case 130, output bearing 128, planets 96, small-ring housing 73, small ring gear 68 |
| ind RI100 20:1 (golden) | **1,802** | 62.5 | 54/30/24, m0.6, 6 | 500 | 804 | housing 255, motor case 158, output bearing 149, sun (steel) 134, rotor-top bearing holder 119, small-ring housing 93 |
| ind RI80 20:1 | **1,578** | 74.0 | 33/33/24, m0.6, 3 | 411 | 692 | housing 245, output bearing 128, motor case 124, rotor-top bearing holder 111, ring gear 1 79, planets 76 |

Gearbox housing split (dep RI100, Al): output-bearing holder 103, case mounting plate 59, casing top 58, casing
round the motor's wire end 28, wall round ring gear 1 24, case mounting step 9.
Motor case (dep RI100): base plate 100 (a full disc from 112 mm down to 27 mm, 4 mm thick), wall 67.

### Why it is heavy

- **Motor case and plates use one key, `motor_case_thickness` (dep 4 mm, ind 3.5 mm)**: wall, full base
  plate and the case mounting plate. In metal these are 3dp thicknesses.
- **Gearbox housing walls**: `ring_gearbox_casing_thickness` 5 mm round both rings, plus ring walls of
  module + 5 mm (big ring) and module + 4 mm (small ring) from the pitch circle (`ringRadialWidthMMBig/Small`).
- **Output bearing and its holder**: the small ring carries the output bearing on its outside. Its bore must
  clear pitch + 2 × (m + 4), which lands on 70×90×10 (134 g) or 75×95×10 (149 g). Then the holder round it is
  about 100 g.
- **Plates**: carrier 7 mm, secondary carrier 6 mm, sun hub 5 mm (3dp values).
- **Independent only**: the big solid steel sun (Ns 54 to 63 at m 0.5 to 0.6, about 32 mm across and 21 mm long, 110 to 134 g),
  and the rotor-top bearing holder, a 4.25 mm plate from the stator bore out to the case (about 110 g).

### Proposed steps

Every value below is metal only, in new blocks `inwpg_dependent_metal_design_parameters` (in
`inwpg_params_dependent.json`) and `inwpg_independent_metal_design_parameters` (in
`inwpg_params_independent.json`). The block name follows `METAL_DESIGN_KEY` with the GEARBOXES name. 3dp stays
bit-identical when every new key has a 3dp value that reproduces today's formula (null or today's number).

Results come from re-optimisation, cumulative, with M1 as in WPG (two MR128, 12 mm hole):

| Step | dep RI100 | dep RI80 | ind RI100 | ind RI80 |
|---|---|---|---|---|
| now | 1,673 / 68.3 | 1,403 / 71.6 | 1,802 / 62.5 | 1,578 / 74.0 |
| M1 (12 mm hole) | 1,664 / 67.3 (28/44/28 m0.6 n4) | **no design** | 1,749 / 66.8 (28/44/28 m0.6 n4) | **no design** |
| M3 + M3b | 1,595 / 64.3 | 1,350 / 68.6 (no M1) | 1,672 / 63.8 | 1,508 / 71.0 (no M1) |
| M4 | 1,457 / 62.3 | 1,247 / 66.6 | 1,574 / 62.3 | 1,431 / 69.5 |
| M4b | 1,407 / 62.3 | 1,195 / 66.6 | 1,514 / 62.3 | 1,368 / 69.5 |
| M7 | **1,350 / 62.3** | **1,085 / 66.6** | **1,450 / 62.3** | **1,244 / 69.5** |

(g / width mm.) Per-step deltas at a fixed design are in "Expected result".

### M1 planet bearings (code change; user choice)

What the code assumes now (both variants): two 8×12×3.5 mm bearings (MR128) per planet, one in each planet gear
(`planet_bearing_OD/ID/width` 12/8/3.5, `planet_bearing_gap` 1). Each is counted at 1 g, `numPlanet*2` of them
(dep :2687, ind :2691). The planet hole in the mass model is `planet_bearing_ID + 1.5` = **9.5 mm, smaller than the
12 mm bearing** (dep :2614, ind :2623). The planet check `planetPCDConstraint` (dep :847–856) only asks that the
small planet's pitch circle is over 14 mm. It uses the big module for the small planet, and it checks no rim.
The width floor (each gear at least bearing + gap/2 = 4 mm) applies only when the two widths add up to less
than 8 mm (dep :2292).

Options:
- **C12 (as WPG)**: keep two MR128. Add a new key `planet_bore` with 3dp null (null keeps today's 8 + 1.5) and
  metal 12. Add `planet_min_rim_tooth_heights` with 3dp null and metal 1.2, plus a rim check on **both** planet
  gears, `m*(Np-2.5) >= 12 + 2*1.2*2.25*m` (as WPG's `planetHoldsBearingConstraint`). Planets get 9–17 g lighter
  where the gears stay the same.
  **But it removes designs**: no INWPG design is left at RI80 20:1 (either variant), RI100 15:1 (either
  variant) or ind RI80 25:1 (`feas.txt`: sets passing now / C12 / C10 per ratio, e.g. dep RI100 15:1 17/0/10).
  The golden RI100 20:1 still works but moves to 28/44/28 m0.6 n4.
- **C10 (smaller bearing)**: two MR105 (5×10×4 mm, about 1.2 g each) on a 5 mm pin. `planet_pin_bolt_dia` is
  already 5. Metal values: `planet_bearing_OD` 10, `planet_bearing_ID` 5, `planet_bearing_width` 4,
  `planet_bore` 10, same rim check. Every ratio that has a design now keeps one (RI100 15:1 keeps 10 of 17 sets
  dep, 19 of 33 ind; RI80 20:1 keeps 2 of 2 dep, 1 of 1 ind). The width floor becomes 4.5 mm per gear. At a fixed
  design: −13 to −23 g. Cost: a smaller bearing with a lower load rating.
- **A (one 688, 16 mm hole)**: leaves no design below 30:1 (`feas16.txt`), and one bearing would tilt a two-gear
  planet. Not proposed.

Recommendation to discuss: C10 if the user wants RI80 20:1 and 15:1 to stay; C12 if consistency with WPG matters more.
Limit (noted, not checked): the carrier is free, so each planet bearing takes about the small-ring tooth force:
about 670–1,650 N at peak torque for the final designs, against roughly 270 N static for an MR128 (less for an MR105).
Code: `planet_bore` in the mass model (2 places); the rim check replaces or adds to `planetPCDConstraint`;
make the bearing mass a key (`planet_bearing_mass`, 1 g) if C10 is chosen.
Risks: new keys need entries in `config_files/variables/inwpg_*_variables.json` (code_only). If C10 changes the
written planet bearing values, `test_every_config_key_is_accounted_for` and the classification need them too.
The metal golden designs change (both RI100 baselines, `tests/test_metal_ring_mass.py` INWPG_METAL designs and
masses 1.673/1.802, `tests/test_fresh_design_state.py` rows 26–27).

### M2 motor-to-case gap: not applicable

The motor case bore is the stator OD (`motor_case_ID = motor_OD`, dep :2430). The frameless stator sits in the
case and there is no gap key.

### M3 plates (override only, plus one clamp)

- `sec_carrier_thickness` 6 → **3**, `sun_coupler_hub_thickness` 5 → **3** (sun hub; aluminium in the mass model).
  The bearing retainer is `bearing_step_width` 2 and stays.
- **M3b** `carrier_thickness` 7 → **4** (WPG went 6 → 4).
- At a fixed design: M3 −22 to −57 g and 3 mm narrower; M3b −29 to −42 g (the carrier is not in the width).
- **Code change needed (dependent)**: `case_mounting_structure_height` (dep :2469–2471) goes **negative** with a
  thinner hub and sec carrier: −2.25 mm (RI100) and −3.75 mm (RI80), which gives a negative volume. Clamp it
  with `max(0, …)` as INDSPG's step-above-rotor fix (4d3bafa). In 3dp it is +2.75 / +1.25 mm, so 3dp is unchanged.
  The what-ifs used the clamp.

### M4 motor case (override only)

- `motor_case_thickness` dep 4 → **2**, ind 3.5 → **2** (as INDSPG's `stator_casing_thickness`). This one key is
  the case wall, the full base plate, the case mounting plate and 2 mm of width (ind 1.5 mm). The independent
  rotor-top bearing holder also shrinks, because it reaches the case OD.
- −77 to −139 g, 1.5–2 mm narrower. This is the biggest single step: the base plate is a full disc.
- Option: WPG kept the base plate at 2.5 mm with a separate key. Here wall and plates share one key, so 2.5 mm for
  the plate would need a new key (`base_plate_thickness`, 3dp = `motor_case_thickness`). Using 2.5 for the
  whole key costs about +35 g (dep RI100).

### M4b gearbox housing wall (override only; INWPG extra, as WPG's M4b)

- `ring_gearbox_casing_thickness` 5 → **2**. It is the housing wall round ring gear 1, the casing top, the case
  mounting step, and half of it is in the output-bearing holder's height. It is not in the width.
- −49 to −63 g, same gears. It is also written to the CAD file (3dp only; metal writes no repo CAD).

### M7 ring walls (code change)

- Both rings: wall from the pitch circle = max(**3 mm**, 1.25m + 1.2 × 2.25m), each ring with its own module (as
  WPG's `getRingWallBigMM()` / `getRingWallSmallMM()`). Today the walls are m + 5 (big) and m + 4 (small).
- Code: add the two getters on `inrunnerWolfromPlanetaryGearbox` and use them at `ring_OD` (dep :2457, ind
  :2465), `small_ring_OD` (dep :2506, ind :2509), the output-bearing bore in the mass model (dep :2382) and in
  setVariables (dep :1107, ind :1084). New key `ring_min_rim_tooth_heights` (3dp null keeps m + `ringRadialWidthMM*`),
  metal `ringRadialWidthMMBig` 5 → 3 and `ringRadialWidthMMSmall` 4 → 3 (the floor).
- The smaller small ring can drop the output bearing one size (RI80: 65×85 → 60×78, −25 g).
- At a fixed design: −50 to −124 g, no width change.
- **Max-diameter rule**: INWPG's rule is the ring's pitch diameter ≤ 0.8 (dep) / 0.7 (ind) × motor diameter. It does
  not use the ring wall, so M7 does not let bigger rings in (unlike WPG, where it made MN8014 heavier). Ring
  fit: the housing OD after all steps is pitch + 2 × wall + 4 = 93.5 mm (dep RI100), inside the 108 mm case. No
  extra check is needed. Raising the factor in metal is possible but not proposed.
- `tests/test_metal_ring_mass.py` `inwpg_ring_volumes_m3` assumes pitch + 2m + 2 × `ringRadialWidthMM*` and
  needs the getters.

### Options found (code change; user choice)

- **T: lighter output bearing.** Allow the lightest catalogue bearing whose bore is up to 11 mm over the
  required bore. For RI100 that is the thin 76.2×88.9×6.35 mm (70 g) instead of 70×90×10 (134 g). The wider
  sleeve between ring and bearing is in the mass model. At the final design: dep RI100 −74 g and 3.65 mm
  narrower; ind RI100 −71 to −108 g and 3.65 mm narrower; RI80 no change (it already gets 60×78).
  Lower load rating, not checked. Keep it INWPG-local (a key), not in `CommonComponents.bearings_discrete`.
- **H: hollow sun (independent mainly).** Today the sun is a solid steel cylinder with only the 5 mm bolt hole.
  A bore of root circle − 2 × 1.2 tooth heights: ind RI100 (63-tooth sun) −82 g, others −4 to −34 g. It needs a CAD
  check that the independent sun can be hollow (it is coupled to the hub through CSK bolts).

### Bugs found

1. **Planet hole smaller than its bearing**: hole 9.5 mm, MR128 OD 12 mm (dep :2614, ind :2623). 3dp impact
   if fixed for 3dp: planets lighter and the gear-set feasibility changes. Fix in metal only (M1); ask about 3dp.
2. **`planetPCDConstraint` is not a rim check, and it uses the wrong module**: `moduleBig * NpSmall` against
   OD + 2 mm on the pitch circle (dep :847–856, ind :848–857). It is latent because both modules are always equal
   (see 3). Replace with the root-circle rim check (M1). 3dp: unchanged if gated by the null key.
3. **Two modules searched but only equal ones pass**: the optimiser sets `NrSmall = Ns + NpBig + NpSmall`, so
   `geometricConstraint` (dep :84) holds only when moduleBig == moduleSmall. The moduleSmall loop does 8× the work
   for nothing, and the mass model's use of moduleBig for small-ring and small-planet sizes (dep :2339, :2382,
   :2506) is latent. No 3dp impact. Suggest dropping the inner module loop (speed), or keep it and use moduleSmall.
4. **Negative `case_mounting_structure_height` with thin plates** (dep :2469). Only with metal M3. Clamp at 0.
   No 3dp impact.
5. **Rotor bottom bearing mass hard-coded 5 g** (dep :2677, ind :2681). The independent uses 30×42×7 (RI100) and
   25×37×7 (RI80), 24 g and 21 g in the catalogue, so 16–19 g are missing in 3dp and metal. Fixing it changes 3dp
   masses and golden values (a constant per motor, so the optimum should not change). Use the catalogue mass.
6. **Catalogue row `[25, 32, 4, 0.021]`** (CommonComponents.py:114): 21 g is the 25×37×7 mass. A 25×32×4 bearing is
   nearer 7–8 g (check a datasheet). It sets the dep RI100 rotor-top bearing (21 g). It is a shared table: fixing
   it changes 3dp for every type that picks this bearing. Flag only; not part of this plan.
7. **Independent sun length differs between CAD and mass model**: setVariables' `fw_s_used` (ind :1132) is
   2 × step + rotor-top bearing width − hub (5 mm RI100, 6 mm RI80) longer than the mass model's (ind :2580). With
   metal hub 3 mm the CAD sun grows 2 mm more, and the mass model does not see it. The sun is under-counted by
   about 30 g steel (Ns 54, m0.6). It changes 3dp if fixed. Needs a CAD check of which length is right.
8. **Width floor for the planet bearings only when the sum is small** (dep :2292, ind :2281; WPG has the same
   code). One planet gear can be narrower than its 3.5 mm bearing if the other is wide. Not hit in these cases
   (smallest planet width 4.8 mm). Latent. Fix: floor each gear separately. 3dp probably unchanged (3dp widths
   are large); check the goldens.
9. **Possible double plate (independent)**: the rotor-top bearing holder plate (stator bore to case OD, 4.25 mm,
   ind :2448) and the case mounting plate (housing OD to case OD, ind :2491) overlap radially. A CAD check is
   needed before changing anything. Minor: the local name `rotor_top_bearing_holder_volume` is reused for the
   rotor hub's holder (ind :2660). The mass is right, but the name is confusing.
10. Minor: the dependent mass model's housing stack (case mounting plate + step + rings + casing top + bearing
    holder) is about 2.75 mm longer than `actuator_width` (RI100). Low priority; CAD check.

### Expected result

Re-optimised with all steps (M1 as C10, M3, M3b, M4, M4b, M7), without the options:

| Case | Now (g / mm) | After all (g / mm) | Gears after | + T thin bearing | + H hollow sun |
|---|---|---|---|---|---|
| dep RI100 20:1 | 1,673 / 68.3 | **1,339 / 63.3** (−334) | 18/36/21 m0.8 n3 | 1,265 / 59.6 | 1,259 |
| dep RI80 20:1 | 1,403 / 71.6 | **1,087 / 67.1** (−316) | 28/44/28 m0.5 n4 | 1,087 | 1,075 |
| ind RI100 20:1 | 1,802 / 62.5 | **1,451 / 58.1** (−351) | 63/35/28 m0.5 n7 | 1,380 / 54.4 | 1,298 |
| ind RI80 20:1 | 1,578 / 74.0 | **1,206 / 67.1** (−372) | 28/44/28 m0.5 n4 | 1,206 | 1,194 |

With M1 as C12 instead: dep RI100 1,350, ind RI100 1,450, and RI80 20:1 has no design.
The options (T, H) were evaluated at the final design, not re-optimised.

Per-step deltas at the final design (fixed gears; `fixeval.txt`):

| Step | dep RI100 | dep RI80 | ind RI100 | ind RI80 |
|---|---|---|---|---|
| now | 1,673 | 1,367* | 1,803* | 1,482* |
| M1 C10 | −13 | −19 | −23 | −19 |
| M3 sec/hub 3 | −31 (−3 mm) | −22 (−3 mm) | −54 (−3 mm) | −33 (−3 mm) |
| M3b carrier 4 | −37 | −29 | −40 | −29 |
| M4 case 2 | −137 (−2 mm) | −105 (−2 mm) | −100 (−1.5 mm) | −78 (−1.5 mm) |
| M4b housing 2 | −54 | −49 | −49 | −57 |
| M7 ring rule | −62 | −55 | −86 | −61 |
| = all | 1,339 | 1,087 | 1,451 | 1,206 |

*The final gear set is not today's optimum (or not feasible today), so its "now" differs from the table above.

Cost-weight issue: the independent RI100 optimum goes to 54–63-tooth suns with 6–7 planets because their planets
are narrow (10.6 mm of planet vs 14.8 mm). At the end it ties on mass with 28/44/28 (1,451 vs 1,455). With the
hollow sun (H) the big-sun set is clearly lighter (1,369 vs 1,439). No case found where a heavier, narrower
design wins by much.

### Questions for the user

1. M1: C12 (two MR128, 12 mm hole, as WPG; loses RI80 20:1 and RI100 15:1) or C10 (two MR105 5×10×4 on a 5 mm
   pin; keeps them, lower load rating)?
2. M4: one key for wall and plates. Take 2 mm for all (as INDSPG), or add a base-plate key for 2.5 mm (as WPG,
   about +35 g)?
3. M3b and M4b: carrier 7 → 4 and housing wall 5 → 2, as in WPG?
4. Options T (thin 76.2 mm output bearing for RI100, −71 to −108 g, −3.65 mm) and H (hollow sun, mostly
   independent): include them? H needs a CAD look at the independent sun.
5. Bugs 5 and 7 change 3dp results (rotor bottom bearing mass, independent sun length). Fix them now with the
   golden updates, or leave them for later?

---

## ISSPG metal: weight-reduction plan (inside and compact)

Read-only analysis; nothing in the repo was changed. Scripts and raw output are in this folder:
`common.py`, `parts.py` (-> `parts.txt`), `whatif.py` (-> `whatif_C.txt`, `whatif_AC.txt`), `final.py`
(-> `final.txt`), `feas.py`. Every what-if is a metal override or a wrapper around `getMassKG_3DP` and the
constraint methods, re-optimised each time (each run takes under a second). Cases: RO100 6.5:1 (golden)
and RO80 5:1. RO60 has no ISSPG design at all, in 3dp or in metal (older limit, not looked at here).

### Current metal mass

| Case | Total | Motor | Gearbox structure* | Top 6 gearbox parts (g) | Width |
|---|---|---|---|---|---|
| inside RO100 6.5 | 1,782 | 710 | 758 | case 428, sun hub 127, planets 116, ring housing 88, input bearing 82, carrier 80 | 54.6 |
| inside RO80 5 | 1,148 | 352 | 537 | case 287, input bearing 149, sun hub 120, carrier 55, ring housing 46, ring steel 34 | 50.4 |
| compact RO100 6.5 | 1,702 | 710 | 705 | case 360, sun hub 124, planets 116, ring housing 93, carrier 93, ring steel 69 | 56.2 |
| compact RO80 5 | 1,007 | 352 | 497 | case 265, sun hub 98, carrier 55, ring housing 51, ring steel 40, sun-2 bearing 31 | 50.4 |

*Case + ring housing + carrier + sun hub + secondary carrier, all aluminium.

Gear sets: RO100 24/54/132 m0.5, 3 planets, face width 10 mm (set by tooth stress). RO80 23/34/91 m0.5,
3 planets, 8 mm (set by the two-bearing floor).

Biggest sub-volumes (aluminium, g):

| Sub-volume | in RO100 | in RO80 | co RO100 | co RO80 |
|---|---|---|---|---|
| case side wall | 130 | 99 | 135 | 99 |
| case bottom plate | 83 | 57 | 81 | 56 |
| case top plate | 74 | 48 | 74 | 48 |
| case input-bearing ring (bearing OD to case bore, solid) | 79 | 28 | – | – |
| case 6 bolt bosses / mount bracket | 33 / 30 | 30 / 24 | 34 / 30 | 30 / 24 |
| sun hub disc, solid (before the recess) | 140 (88.9 x 8.35) | 143 (75 x 12) | 161 (87 x 10) | 131 (75 x 11) |
| carrier mid / top / pins | 40 / 29 / 11 | 17 / 29 / 9 | 53 / 29 / 11 | 17 / 29 / 9 |
| ring: output-bearing holder / stator tube / ring hub | 34 / 28 / 23 | **−1.6** / 15 / 28 | 34 / 33 / 23 | **−1.6** / 14 / 34 |

### Why it is heavy

- **Motor case** (265–428 g): one key, `motor_case_thickness` 2.5 mm, sets the side wall and both plates;
  the case bore is `motor_OD + 2 x clearance_motor_and_case` (4 mm). In inside, the input bearing sits in a
  solid aluminium ring that runs out to the case bore (79 g at RO100).
- **Sun hub** (98–127 g): a solid aluminium disc as wide as the input bearing's bore (inside) or the rotor
  bolt circle (compact), as thick as the bearing it carries plus 2–3 mm. Its thickness is not a key, so the
  standard M3 "sun hub 3 mm" can't be applied as a value.
- **Input bearing, inside RO80** (149 g): `bearings_discrete` picks the smallest bore >= 75 mm, a
  75 x 95 x 10 mm bearing; a 76.2 x 88.9 x 6.35 mm thin bearing of 70 g is in the same table.
- **Planets, RO100** (116 g): three 27 mm steel planets, 10 mm wide, solid except two 12 x 3.5 mm pockets.
- **The stack fills the motor height.** The gearbox sits inside the stator, so the case height is at least
  motor height + `ring_hub_thickness_min` + hub + 2 mm. When the ring hub is at its 3 mm minimum (RO100
  always, RO80 after M3), any thinner gear part makes the solid carrier mid plate thicker instead
  (lines inside 798–806, compact 792–800). That is why M3 alone makes RO100 heavier (see step 3).

### Proposed steps

Cumulative; each mass is a fresh metal optimum with all earlier steps applied. M1 is shown with option C1
(the table at the end also gives C2). "in" = inside, "co" = compact.

| Step | in RO100 | in RO80 | co RO100 | co RO80 |
|---|---|---|---|---|
| now | 1,782 / 54.6 | 1,148 / 50.4 | 1,702 / 56.2 | 1,007 / 50.4 |
| 1 M2 gap 4 → 2 | 1,749 / 54.6 | 1,114 / 50.4 | 1,686 / 56.2 | 994 / 50.4 |
| 2 M4 case 2.5 → 2 | 1,697 / 53.6 | 1,081 / 49.9 | 1,634 / 55.2 | 962 / 49.9 |
| 3 M3 sec carrier 6.4 → 3 | 1,704 / 53.6 | 1,057 / 47.4 | 1,641 / 55.2 | 928 / 46.5 |
| 4 X5 carrier fill as tube | 1,686 / 53.6 | 1,055 / 47.4 | 1,613 / 55.2 | 928 / 46.5 |
| 5 X1 mid carrier min 6 → 4 | 1,678 / 53.6 | 1,051 / 47.4 | 1,606 / 55.2 | 923 / 46.4 |
| 6 X2 light input bearing (inside) | 1,678 / 53.6 | 952 / 44.5 | – | – |
| 7 M1 C1 (one MR128) | 1,685 / 53.6 | 911 / 43.8 | 1,612 / 55.2 | 889 / 46.4 |
| 8 M7 ring walls | 1,679 / 53.6 | 911 / 43.8 | 1,605 / 55.2 | 888 / 46.4 |
| 9 X3 sun hub web | 1,615 / 53.6 | 870 / 43.8 | 1,562 / 55.2 | 850 / 46.4 |
| 10 X4 input-bearing seat (inside) | **1,576 / 53.6** | **864 / 43.8** | – | – |

Grams / actuator width in mm.

### 1. M2 motor-to-case gap
- Key: `clearance_motor_and_case` 4 → **2** (ISSPG's 3dp value is 4, not 5). Override only, no code.
- Result: case 33–34 g lighter (inside), 14–16 g (compact). Width unchanged.
- Note: here the gap is to the outrunner's spinning rotor (`motor_OD` is the rotor OD). Same reasoning as
  SSPG: a machined bore is concentric with the motor mount.
- Risks: none for 3dp. Metal golden values change.

### 2. M4 motor case
- Key: `motor_case_thickness` 2.5 → **2**. ISSPG has one key for the side wall, top plate and bottom
  plate; it also enters the stack (ring hub, output-bearing holder, magnet holder) and the width.
- Result: 32–52 g lighter, 0.5–1 mm narrower.
- Option: SSPG kept its base plate at 2.5 mm. Doing that here needs a new key (e.g.
  `case_bottom_plate_thickness`, 3dp = `motor_case_thickness`) in the bottom-plate formula (inside 1440,
  compact 1431). Estimate: about +16 g at RO100, +11 g at RO80, and 0.5 mm wider, against the all-2 mm
  version.
- Risks: none for 3dp if the override is metal only. A new key changes the counts in
  `tests/variable_helpers.py` (isspg_inside / isspg_compact) and the variables JSONs.

### 3. M3 plates
- Key: `sec_carrier_thickness` 6.4 → **3**. No retainers in ISSPG. The sun hub part of M3 is step 9.
- Result: RO80 24–34 g lighter, 2.5–3.4 mm narrower. **RO100 7–8 g heavier**: the ring hub is already at
  its minimum, so the 3.4 mm saved goes into a thicker solid carrier mid plate (7.7 → 11.1 mm in inside).
  Step 4 fixes that.
- Risks: none for 3dp.

### 4. X5 (ISSPG extra) carrier fill as a tube
- What: when the ring hub hits its minimum, the part of the carrier mid plate above
  `carrier_thickness_mid_min` is modelled as a 3 mm-wall tube at the carrier's outer diameter, not a
  solid disc. In metal, longer pins and a tube or spokes would span that height.
- Code: new key, e.g. `carrier_fill_wall_mm` (3dp `null` = solid as now, metal 3), used in the carrier mass
  (inside 1556–1560, compact 1547–1551). Mass only. Metal has no CAD.
- Result: RO100 −18 g (inside), −28 g (compact); RO80 0–2 g.
- Risk: a design choice with no CAD. The user should confirm the carrier can be built that way.

### 5. X1 (ISSPG extra) middle carrier plate
- Key: `carrier_thickness_mid_min` 6 → **4** (like WPG's carrier 6 → 4).
- Result: −4 to −8 g here. Worth 21 g and 2 mm at inside RO80 once step 6 frees the ring hub (C2 path).
- Risk: `tests/variable_helpers.py:99` (`_branches_isspg`) hard-codes `carrier_thickness_mid != 6`. It
  should read `a.carrier_thickness_mid_min`. 3dp is unchanged.

### 6. X2 (inside only) lightest input bearing
- What: among bearings whose bore is within 3 mm above the required one, take the lightest one, not the
  first one. RO80 needs a 75 mm bore: 75 x 95 x 10 (149 g) → 76.2 x 88.9 x 6.35 (70 g). The hub becomes
  76.2 x 8.35 mm instead of 75 x 12. RO100 already gets the 88.9 x 101.6 x 6.35 thin bearing (needs 87 mm),
  so nothing changes there.
- Code (metal only):
  - add an optional argument to `bearings_discrete`, e.g. `lightest_within_mm=None`. When it is set, pick
    the lightest table entry with bore in [required, required + value]. With `None` the behaviour is
    unchanged for every other caller.
  - New key `input_bearing_bore_slack_mm` (3dp `null`, metal 3), passed at inside line 766.
  - Store the chosen bearing's mass in `setVariables` and use it at line 1657–1660, as compact already
    does for sun-2 (bug 1). The re-lookup by bore happens to return the same bearing today, but it would
    not with any other selection rule.
- Result: inside RO80 −99 g, 2.9 mm narrower. The case's input-bearing ring grows by 11 g, which is
  included. Compact has a fixed 17 x 26 x 5 mm input bearing (keys), so this does not apply.
- Risk: none for 3dp (`null`). The variables JSON reason for `input_bearing_ID` ("smallest one that
  fits") needs a metal note.

### 7. M1 planet bearings
What the code assumes now (both variants): **two** bearings per planet (hard-coded, inside 1643 /
compact 1632); 8 x 12 x 3.5 mm (MR128, keys); **1 g each** (hard-coded, 1642 / 1631); two 12 mm x 3.5 mm
pockets cut from the planet (1528–1530 / 1519–1521), which matches the bearing OD; width floor
`2 x 3.5 + 1` = 8 mm (1190 / 1184), which matches. Pin = 8 mm (`planet_bearing_ID`), which matches the
MR128 bore. Inconsistencies: no rim check (at 28 teeth, module 0.5, the root circle is 12.75 mm round a
12 mm pocket, a 0.4 mm rim); the pin is counted twice (bug B2); the pin hole is not cut from the planet
(bug B3); the stale comment `# 4` on `planet_bearing_ID`.

Code for any option: keys `planet_bearings_per_planet` (3dp 2), `planet_bearing_mass_kg` (3dp 0.001)
and `planet_min_rim_tooth_heights` (3dp null). Use them in the floor, the pockets and the bearing mass,
and add a `planetHoldsBearingConstraint` to the optimiser's constraint list (inside 1988–1993, compact
1976–1981). Same names as SSPG/DSPG. ISSPG's gearbox class is its own (`internalsingleStagePlanetaryGearbox`
in each module), so the method goes in both modules.

Options:
- **A (688, 8 x 16 x 5, 4.02 g, 16 mm hole, rim check): not usable for ISSPG.** It needs at least 40 planet
  teeth at module 0.5. With the stator bore limit, that leaves **no design at any ratio for RO80** (or
  RO60). RO100 keeps 3.6–7.9:1 (was 2.9–7.9) at about the same mass (+1 g).
- **C1 (one MR128 per planet, 12 mm hole, floor 3.5 mm, rim check 1.2 tooth heights)**: RO80 −41 g (inside),
  −35 g (compact), face width 8 → 3.6 mm (actuator only 0.7 mm narrower: the carrier fill takes the rest).
  **RO100 +6 g**: its width is stress-set at 10 mm, so dropping a pocket adds steel (bug B3 makes this
  worse; with the pin hole cut, C1 would be about +2 g). The rim check drops RO80 3.5–4.0:1 (keeps
  4.1–6.0).
- **C2 (keep two MR128, add only the rim check)**: no mass change in these cases. It is the safer choice
  for the pin load.
- Pin load (limit, not checked): about 2 x tooth force per planet = **2,000 N at RO100, 670–700 N at
  RO80**. That is far above an MR128's static rating, even split over two, and above the 688's 710 N at
  RO100.
- Risks: 3dp identical with null/2/0.001. Counts in `tests/variable_helpers.py` and the variables JSONs
  change. The metal golden values change.

### 8. M7 ring walls
- Now: steel ring = pitch circle + module + `ring_stator_case_thickness` (3 mm) on each side
  (inside 1512, compact 1503). The fit check `maxRingGearOD` (1032 / 1026) uses the same wall. The
  aluminium runs on to the stator bore.
- Proposed: wall from the pitch circle max(3 mm, 1.25m + 1.2 x 2.25m) (3 mm at m0.5). Fit check:
  `Nr x m + 2 x wall <= stator_ID`. Code: `getRingWallMM()` in ISSPG's own gearbox class (both modules),
  keys `ring_min_rim_tooth_heights` (3dp null → today's m + 3 mm rule and today's fit check) plus a 3 mm
  floor (new key, or reuse `ring_stator_case_thickness`; user's call).
- Result: RO100 −6/−7 g (steel 0.5 mm thinner, aluminium instead). RO80 picks 24/36/96, exactly 5.0:1,
  which the ratio weight prefers: +0.7 g / −0.6 g. 1 mm more ring room in diameter at m0.5.
- Risks: none for 3dp with null.

### 9. X3 (ISSPG version of M3 "sun hub 3 mm") sun hub as web + rim
- What: the hub becomes a 3 mm web over its full diameter plus a 3 mm-wall rim where it carries a bearing:
  - inside: the rim at the hub OD is the input bearing's seat, at full hub height;
  - compact: a 3 mm wall round the sun-2 bearing pocket, plus the centre boss.

  The rotor bolts go through the web.
- Code: new key `sun_hub_web_thickness` (3dp null = solid disc as now, metal 3). Used in the hub volume
  (inside 1584–1592, compact 1573–1581). Mass only.
- Result: −63 g (inside RO100), −41 g (inside RO80), −44 g (compact RO100), −38 g (compact RO80).
- Risk: needs the user's OK on the shape (no CAD). 3dp identical.

### 10. X4 (inside only) input-bearing seat
- What: the case's solid ring from the input bearing's OD to the case bore (inside 1449–1454) becomes a
  3 mm seat ring round the bearing. The bottom plate already closes the case.
- Code: new key `input_bearing_seat_wall_mm` (3dp null, metal 3).
- Result: −39 g (RO100), −6 g (RO80).

Not proposed: M5, M6 (the 6 bolt bosses at 30–34 g and the mount bracket at 24–30 g are candidates
later), M8. `output_bearing_ID_clearance` 20 mm sets a 40 mm output bearing and a 29 g solid carrier top.
This could be looked at later.

### Bugs found

| # | Where | Effect | 3dp impact | Suggested fix |
|---|---|---|---|---|
| B1 | inside 1496–1502, compact 1487–1493 | Output-bearing holder runs from `stator_ID − 2 x ring_stator_case_thickness` to the output bearing OD. At RO80 that is 49 → 50 mm: **negative volume** (−1.6 g metal). The 40 x 50 bearing does not fit the bore. | yes, RO80 3dp ~+0.7 g if clamped | Clamp at 0 now; CAD check whether the bearing sits in the case top plate instead |
| B2 | inside 1552–1559, compact 1543–1550 | Carrier pins counted `2 x numPlanet`, each the full planet width + 3 mm: likely double (5 g metal at RO100) | yes (~2.5 g 3dp) | CAD check: one pin per planet, or two half-length |
| B3 | inside 1527–1530, compact 1518–1521 | Planet volume subtracts only the bearing pockets, not the 8 mm pin hole through the rest of the width. The pin is also counted in the carrier. | yes, small (~1 g/planet) | Subtract the pin hole over `fw − pockets` |
| B4 | no check | 3dp planets can hold the 12 mm pocket with a 0.4 mm rim (28 teeth, m0.5) | only if a check is added to 3dp | Leave 3dp; add the rim check in metal (step 7) |
| B5 | inside 1649–1668 | Bearing masses are looked up again by the chosen bore, not taken from `setVariables` | no today | Store masses in `setVariables` (step 6) |
| B6 | inside 1485 vs compact 1476 | Ring length: inside `ringFwMM`, compact `ringFwMM + clearance_planet` — the two variants disagree | yes, either way | CAD check which is right |
| B7 | inside 630, compact 634 | Comment `# 4` on `planet_bearing_ID`; value is 8 | no | Fix comment |
| B8 | `tests/variable_helpers.py:99` | `_branches_isspg` hard-codes 6 for the carrier mid minimum | no | Use `a.carrier_thickness_mid_min` |
| — | compact 747–749 | Sun-2 bearing by OD picks one larger than the space (ISSUES bug 5, known): 50 x 62 x 6 mm, 36 g at RO100 | — | as in ISSUES |

### Expected result

| Case | Now (g / mm) | After all, M1 = C1 | After all, M1 = C2 |
|---|---|---|---|
| inside RO100 6.5 | 1,782 / 54.6 | 1,576 / 53.6 (−206) | 1,570 / 53.6 (−212) |
| inside RO80 5 | 1,148 / 50.4 | 864 / 43.8 (−284) | 906 / 44.5 (−242) |
| compact RO100 6.5 | 1,702 / 56.2 | 1,562 / 55.2 (−140) | 1,555 / 55.2 (−147) |
| compact RO80 5 | 1,007 / 50.4 | 850 / 46.4 (−157) | 885 / 46.4 (−122) |

Only the standard steps (M2, M4, M3, M1 C1, M7, no X-steps; `standard.txt`): inside RO100 1,704 / 53.6,
inside RO80 1,033 / 47.4, compact RO100 1,641 / 55.2, compact RO80 902 / 46.4. The X-steps carry most of
the gain (inside RO80: the input bearing alone is ~100 g).
Width barely moves at RO100 (−1 mm, the motor height sets it). The known narrow-width cost issue did not
show in these runs. The one heavier pick (RO80 M7, +0.7 g) comes from the ratio weight.

### Questions for the user

1. M1: C1 (one MR128, narrower and lighter at RO80, +6 g at RO100) or C2 (keep two MR128, rim check only)?
   Option A (688) leaves no RO80 design, so I suggest not using it for ISSPG.
2. M4: one 2 mm value for wall and both plates, or a new key to keep the bottom plate at 2.5 mm (~+11–16 g)?
3. Do you accept the ISSPG-specific shapes with no CAD: X3 (hub as a 3 mm web + rim), X4 (inside
   input-bearing seat as a 3 mm ring), X5 (carrier fill as a tube)? Together they are worth 120 g at
   inside RO100.
4. X2: the "lightest bearing within 3 mm of bore" rule for the inside input bearing in metal. Is 3 mm the
   right slack?
5. Bugs B1, B2, B6 change 3dp masses. Fix them (with a CAD check) or leave them for now?

---

## ICPG metal weight-reduction plan

Read-only analysis (2026-11-30). Module `ActuatorandGearbox_ICPG.py`, params `config_files/icpg_params.json`
(design block `cpg_3DP_design_parameters`; the metal block would be `icpg_metal_design_parameters`, which
does not exist yet, so metal today is the 3dp geometry in steel and aluminium). Cases: golden RO100 10:1,
RO80 8:1, and RO100 6:1. Each run takes 1–3 s, so cost was not an issue. Scripts and raw output are in this
folder: `icpg_lib.py` (in-memory patches, nothing in the repo is touched), `base.py`, `m1.py`, `chain.py`,
`base_*.txt`, `m1.txt`, `chain.txt`. S0 matches the golden metal baseline (RO100 10:1 2,125.0 g).

### Current metal mass

| Case | Total | Motor | Gearbox structure | Top 6 parts (g) | Width |
|---|---|---|---|---|---|
| RO100 10:1 (18/49/29/96, m 0.6, 3 planets) | 2,125 g | 710 | 1,415 | motor case 326, planets 195, ring housing 192, input bearings 163 (2 × 81.6), ring steel 133, sun hub 117 | 65.13 mm |
| RO80 8:1 (21/43/29/93, m 0.5, 3 planets; ratio 7.57) | 1,328 g | 352 | 976 | input bearings 298 (2 × 149), motor case 208, sun hub 117, ring housing 94, ring steel 53, secondary carrier 48 | 55.65 mm |
| RO100 6:1 (21/35/28/84, m 0.8, 3 planets) | 1,926 g | 710 | 1,216 | motor case 326, input bearings 163, ring housing 144, sun hub 117, planets 101, sun steel 78 | 63.80 mm |

Sub-volumes, RO100 10:1 (aluminium unless noted):
- Motor case 326 = wall 140 (3 mm × 44.9 mm tall) + bottom disk 98 (3 mm) + bolt bosses 29 + input-bearing bulge 60
  (solid ring from the bearing OD, 101.6 mm, out to the case wall, 7.2 mm tall).
- Ring 325 = steel ring 133 (5 mm wall) + housing 192: mounting flange 78 (4 mm lid out to the case), output-bearing
  support 58, the rest of the teeth piece out to the stator bore, middle section 19, bosses 4.
- Sun 159 = steel teeth and seat 42 + aluminium hub 117 (88.9 mm disk, 7.85 mm thick outside a 2.85 mm pocket).
- Main carrier 110 = solid disk 58 (55 mm × 9 mm, the output bearing's bore and width) + 3 posts 52.
- Bearings 254 = output 55 × 72 × 9 (81 g) + input 88.9 × 101.6 × 6.35 counted twice (163 g) + planets 6 + sun 4.

### Why it is heavy

- **Input (bottom-casing) bearing.** `bearings_discrete` picks the smallest bore ≥ the rotor bolt circle + nut +
  4 × 1.5 mm, and the mass counts it **twice** (line 1258). RO80 gets 75 × 95 × 10 (149 g each, 298 g) although
  76.2 × 88.9 × 6.35 (70 g) fits. RO100 already gets the thin 88.9 × 101.6 × 6.35 (81.6 g), still counted twice.
- **Motor case** (`Motor_case_thickness` 3 mm for wall, bottom disk and lid flange; rotor-to-case gap 3 mm hard-coded).
  It wraps the whole outrunner rotor (113.5 mm), so every 1 mm of wall is about 40 g.
- **Sun hub**: a full-thickness 88.9 mm aluminium disk (the input bearing's bore × bearing width + 1.5 mm); only a
  small pocket inside the rotor's bottom bore is removed. Not tied to any metal key.
- **Ring**: the ring housing fills the whole stator bore; the steel ring is the fixed 5 mm (`ringRadialWidthMM`).
- **Main carrier**: a solid disk as thick as the output bearing (9 mm on RO100).

### Proposed steps (in order)

Cumulative what-if results (mass g / width mm). M1 is shown with option C for RO100 and with no rim check for
RO80 8:1 (see M1).

| Step | RO100 10:1 | RO80 8:1 | RO100 6:1 |
|---|---|---|---|
| S0 metal now | 2,125.0 / 65.13 | 1,327.8 / 55.65 | 1,926.3 / 63.80 |
| M1 rim check (option C) | 2,125.0 (same gears) | **no design** (shown without M1 below) | 1,926.3 (same) |
| M2 rotor-to-case gap 3 → 2 | 2,112.4 | 1,314.3 | 1,913.7 |
| M3 sec. carrier 7 → 3, sun hub 5 → 3 | 2,073.5 / 61.80 | 1,288.1 / 53.65 | 1,880.7 / 61.80 |
| M4 case 3 → 2 (wall, base, lid) | 1,988.6 | 1,227.6 | 1,795.8 |
| M4 with base plate 2.5 instead | 2,004.2 | ~1,238 (est.) | 1,811.4 |
| M7 ring wall + ring-fits check | **1,949.3** / 61.80 | **1,216.8** / 53.65 | **1,792.9** / 61.80 |
| E1 lightest input bearing (bore ≤ +3 mm) | 1,949.3 (no lighter one) | 1,029.9 / 50.00 | 1,792.9 |
| E3 sun hub pocket to the bearing seat | −40.7 | −29.9 | −40.7 |
| E4 carrier plate 4 mm + bearing seat | −27.0 | −9.3 | −26.9 |
| E2 input bearing counted once (CAD check first) | −81.6 | −70.0 | −81.6 |

No step changed the chosen gears in these cases (except M1 options below). The narrow-width cost issue did
not show up here.

### M1 planet bearings

What the 3dp code assumes: two 8 × 12 × 3.5 mm bearings (MR128, 1 g each) per compound planet, one seated in each
lobe (12 mm seat 3.5 mm deep at each end, 10 mm through-hole round the 8 mm pin; lines 1083–1086, 1094–1109). The
width floor raises each lobe to 3.5 + 0.5 = 4 mm when the two lobes together are under 8 mm (lines 924–930). Count,
mass and holes are consistent; the bearings are already light. What is missing is a rim check: RO80 8:1's small lobe
(29 teeth, m 0.5) has a root circle of 13.25 mm round a 12 mm bearing, a rim of 0.6 mm (0.5 tooth heights).

Options (results on top of S0):

| Option | RO100 10:1 | RO80 8:1 |
|---|---|---|
| C: keep 2 × MR128, rim check 1.2 tooth heights on both lobes (as CPG) | 2,125.0, same gears | **no design** (RO80 4–7:1 keep designs; 9:1 has none anyway) |
| A1: one 688 (8 × 16 × 5, 4.02 g) across both lobes, rim check 16 mm on both | 2,191.0, new set 21/62/40/123 m 0.5, 67.25 mm | no design |
| A2: one 688 in the big lobe only (big lobe ≥ 5 mm; small lobe only has the 10 mm pin hole, rim checked on that) | 2,122.3 (−2.7) | 1,331.1 (+3.3, big lobe 4.0 → 5.0 mm) |
| D: 2 × MR105 (5 × 10 × 4, ~1.2 g), 5 mm pin, rim check 10 mm | 2,145.2 (+20, smaller pin hole = more steel) | 1,338.2 (+10) |
| none: keep today's planets | 2,125.0 | 1,327.8 |

- Keys (option C): `planet_min_rim_tooth_heights` null → 1.2 (new key, also in the 3dp block as null).
  `planet_bearing_OD` 12 is already in the block.
- Code: a `planetHoldsBearingConstraint()` on `internalcompoundPlanetaryGearbox` (copy of CPG's), added to the search
  conditions at lines 1645–1647 (and 1796–1798). For A2: bearing count and mass per planet are literals (lines
  1083–1085) and need keys; the width floor (924–930) and the seat count (`2 * vol_planet_bearing`, line 1109) need a
  per-lobe form.
- Trade-off: C is the realistic CPG rule but removes the golden RO80 8:1. A2 keeps every case but puts one bearing at
  one end of a compound planet whose two meshes are at different heights (tilting moment). D is heavier and weaker.
- Risks: 3dp identical (null = no check). Pin load is a limit, noted, not checked.

### M2 rotor-to-case gap

- Today the case bore is `Rotor_OD + standard_clearance_1_5mm * 4` (3 mm radial, line 1227). Here the case
  surrounds a **spinning** outrunner rotor, not a motor housing.
- Proposed key `clearance_rotor_and_case` (radial, mm): 3 → 2. With 3 the formula gives the same float
  (1.5 × 4 = 6.0 = 2 × 3), so 3dp is bit-identical. Not a CAD variable.
- Result: −12.6 g (RO100), −13.5 g (RO80); case 2 mm smaller in diameter.
- Risk: the lid flange (line 1195) uses `Rotor_OD + 1.5` instead, so it doesn't follow the case (see bugs).

### M3 plates

- Keys (exist): `sec_carrier_thickness` 7 → 3 (3dp is 7 here, not 5), `sun_coupler_hub_thickness` 5 → 3.
  `bearing_retainer_thickness` stays 2.
- Result: −39 g / −3.3 mm (RO100 10:1), −26 g / −2.0 mm (RO80), −33 g / −2.0 mm (RO100 6:1).
- The sun length hits the motor-height floor (`fw_s_used` ≥ `motor_height` when the output bearing doesn't fit in
  the stator bore, lines 618–632; designer question Q5). So the width saving is capped: RO100 10:1 gets 3.3 of a
  possible 6 mm. The hub only gets thinner inside the small pocket (line 1123); the hub disk beyond it stays at
  bearing width + 1.5 mm (see E3).
- Risks: none for 3dp (metal block only). CAD values not used in metal.

### M4 motor case

- Key (exists): `Motor_case_thickness` 3 → 2. It sets the wall, the bottom disk (line 1235) and the lid flange
  radius (line 1196). Result: −85 g (RO100), −60 g (RO80). No width change (the stack has no case term).
- Option: base plate 2.5 as in the other types needs a new key `base_plate_thickness` (3dp null → use
  `Motor_case_thickness`) read at line 1235: +15.6 g on RO100, about +11 g on RO80. ICPG has no separate case
  mounting surface; `ring_gear_thickness_mounting_casing` (4 mm lid) stays.

### M7 ring wall + ring-fits check

- Keys: `ringRadialWidthMM` 5 → 3, new `ring_min_rim_tooth_heights` null → 1.2. Wall = max(3, 3.95 × m_small):
  3 mm up to m 0.76, 3.16 mm at m 0.8.
- Code: `getRingWallMM()` on `internalcompoundPlanetaryGearbox` (copy of CPG's), used for the steel ring at line 1282.
  The ring's outer radius is the stator bore (line 1194), so the wall only moves steel into aluminium.
- Ring-fits check (metal only, when `ring_min_rim_tooth_heights` is set): `Nr × m_small + 2 × wall ≤ stator_ID`,
  in the search next to line 1640. The max-diameter rule only limits the big-planet envelope, so today the ring can
  stick out of the stator bore (see bugs). With the 3 mm metal wall all three cases fit (RO100 10:1 63.6 / 74 mm,
  RO80 8:1 52.5 / 55, RO100 6:1 73.5 / 74).
- Result: −39 g (RO100 10:1), −11 g (RO80), −3 g (RO100 6:1).
- Risks: 3dp identical with null. A 3dp ring-fits check would change 3dp designs (bug 1), so keep it metal-only.

### Type-specific extras (the user's call)

- **E1 input bearing choice.** Metal-only: choose the lightest catalogue bearing with bore between the request and
  +3 mm (as tried for ISSPG). RO80: 75 × 95 × 10 (149 g) → 76.2 × 88.9 × 6.35 (70 g), −187 g with both counted,
  3.65 mm narrower. RO100: no change. Key e.g. `input_bearing_lookup` "smallest_bore" (3dp) / "lightest_within_3mm"
  (metal), read at line 538; or a per-motor fixed bearing via `per_motor_value()`. Fixing the lookup for 3dp too
  would change 3dp masses and widths and the CAD value `sun_bottom_casing_bearing_*`.
- **E2 input bearing count.** The mass counts two (line 1258, "2 bottom-casing bearings"), but the axial stack (sun
  base 1122, case wall 1232, width 639) has room for one. Needs the CAD check before changing. −82 g (RO100), −70 g
  (RO80 after E1). Changes 3dp masses (not designs: it's a constant per motor).
- **E3 sun hub pocket.** New key, e.g. `sun_hub_pocket_rim` (3dp null = today's pocket inside the rotor's bottom
  bore, line 1118); metal 3 mm: the hub is the 3 mm plate out to a 3 mm bearing-seat rim. −41 g (RO100), −30 g (RO80).
  Constant per motor, so designs don't change. Needs a look at the CAD (what the full-thickness ring between the
  pocket and the bearing is for).
- **E4 main carrier plate.** New key `carrier_plate_thickness` (3dp null = output bearing width, line 1184); metal
  4 mm plate plus a 2 mm seat ring the bearing's width (≈ 4.8 mm solid). −27 g (RO100), −9 g (RO80). Like WPG's
  carrier 6 → 4.
- Not run, possible later: the input-bearing bulge in the case (line 1243) is a solid ring from the bearing OD to the
  case wall, 8–9 mm wide on RO100 (≈ −35 g if limited to a 3 mm seat sleeve).
- Not doing (as for every type): M5 print clearances, M6 walls round bolts, M8 smallest module. Note:
  `bearingIDClearanceMM` 10 → 8 (an M5-type clearance) would take RO100 10:1 to a 50 × 65 × 7 output bearing that fits
  in the stator bore, which switches off the motor-height floor and then makes the ring's middle section negative
  (bug 3); RO80 8:1 −18 g / −1 mm.

### Bugs found

1. **Ring can stick out of the stator bore** (lines 1631–1640 search only checks the big-planet envelope
   `(Ns + 2·NpBig)·m ≤ 0.99 × stator_ID`; line 1282 silently clips the steel ring at the bore). With `Nr = Ns + NpB +
   NpS` the ring's pitch circle can equal the envelope. RO80 4, 5, 6:1: ring pitch 54 mm, root 55.25–55.5 mm in a
   55 mm bore (teeth cut through the stator; steel ring 6 g). With the 3dp 5 mm wall, RO80 8:1 (56.5 / 55) and RO100
   6:1 (77.2 / 74) don't fit either. 3dp impact: yes, a check changes 3dp designs, probably including the RO80 8:1
   golden. Suggest: metal-only check now (M7), 3dp fix as its own issue after a CAD look.
2. **Input bearing counted twice** (line 1258) while the geometry has one. 3dp mass −82 / −149 g per motor, designs
   unchanged. Suggest: CAD check, then one bearing (or a key for the count).
3. **Ring middle section can go negative** (lines 1207–1209): `1.5 + 1.5 + fw_s_used − rotor_bottom − stator_height
   − 4`. It's 0.5 mm (RO100) / 0.8 mm (RO80) at the motor-height floor and −4.2 mm when the floor is off (seen with a
   50 × 65 output bearing on RO100), giving a negative volume. Latent in 3dp (small-PCD designs whose output bearing
   fits the stator bore). Suggest: clamp at 0 or fix the geometry with the CAD.
4. **Input bearing lookup picks a heavy bearing** (line 538, `bearings_discrete` smallest bore ≥ request): RO80 gets
   75 × 95 × 10 (149 g) over 76.2 × 88.9 × 6.35 (70 g). 3dp impact: yes (mass, width, CAD values). See E1.
5. **Sun bearings' mass**: `sun_sec_carrier_bearing_massKG` (7.3 g, 25 × 32 × 4) is in the params but never read;
   the sun-shaft bearings are "4 × 1 g" (line 1083) though the 8 × 16 × 5 size is a 688 (≈ 4 g). Up to +7 / +12 g,
   3dp masses change, designs don't. Needs the CAD to confirm the count.
6. **Lid flange smaller than the case** (line 1195 `Rotor_OD + 1.5 + 2·wall` vs case outer line 1227–1228
   `Rotor_OD + 6 + 2·wall`): 4.5 mm smaller diameter, ≈ 9 g in metal. Check the CAD; changes 3dp mass only.
7. **Planet width floor only when the sum is short** (line 925): if the lobes add up to ≥ 8 mm but one lobe is under
   4 mm, it still holds a 3.5 mm bearing seat. Not seen in these cases; a per-lobe floor would change 3dp designs
   where it happens.
8. Small: the 3dp planet small lobe can hold its 12 mm bearing with a 0.6 mm rim (RO80 8:1); this is why M1-C has no
   design there. `internalcompoundPlanetaryActuator.cost()` (line 411) and the gearbox `getMassKG()` (line 96) are
   unused leftovers.

### Expected result

| Case | Now | After M1–M7 | + E1, E3, E4 | + E2 (if CAD confirms one bearing) |
|---|---|---|---|---|
| RO100 10:1 | 2,125.0 g, 65.13 mm | 1,949.3 g, 61.80 mm (−176) | 1,881.6 g, 61.80 mm | 1,800.0 g |
| RO80 8:1 (M1 none) | 1,327.8 g, 55.65 mm | 1,216.8 g, 53.65 mm (−111) | 990.7 g, 50.00 mm | 920.6 g |
| RO80 8:1 (M1 A2) | 1,327.8 g | 1,220.1 g, 53.65 mm | 994.0 g, 50.00 mm | 923.9 g |
| RO100 6:1 | 1,926.3 g, 63.80 mm | 1,792.9 g, 61.80 mm (−133) | 1,725.3 g, 61.80 mm | 1,643.7 g |

Diameter: case 4 mm smaller (M2 2 mm + M4 2 mm) on both motors. Same gear sets in all cases.

Tests to update when implementing: `tests/variable_helpers.py` ICPG `counts` (fixed 48 + each new key),
`config_files/variables/icpg_variables.json` and `docs/variables/icpg.md` for the new keys, golden
`icpg__RO100__10__metal.json` re-recorded (3dp goldens and CAD files unchanged), new `tests/test_icpg_metal_*.py`
like CPG's. Each step is metal-only with null / today's values in the 3dp block.

### Questions for the user

1. M1: option C removes the golden RO80 8:1 (no design). Keep C anyway, take A2 (one 688 in the big lobe), D, or
   skip M1 for ICPG (today's bearings are already light and their holes fit)?
2. M2: 2 mm radial gap to the spinning rotor, as the "2 mm" of the other types?
3. M4: base 2 mm with the wall (no new key), or 2.5 mm as the other types (new key, +11–16 g)?
4. Input bearing: (a) do you want the CAD checked for one vs two bottom-casing bearings (E2, −70 to −82 g)? (b) lighter
   bearing in metal only (E1, RO80 −187 g), or fix the lookup for 3dp too?
5. E3 (sun hub pocket) and E4 (carrier plate 4 mm): do them as ICPG extras?
6. Bug 1 (ring outside the stator bore in 3dp): separate issue later, or fix with this work (3dp results change)?

---

## IDSPG metal: weight-reduction plan

IDSPG = `ActuatorandGearbox_IDSPG.py`, `config_files/idspg_params.json`, `gearbox_runner.GEARBOXES["idspg"]`.
Frameless outrunner (RO100, RO80): stage 1 sits in the stator bore; stage 2 sits on top of the motor.
Today `idspg_params.json` has **no** `idspg_metal_design_parameters` block. Metal only swaps the densities
(steel gears and rings, aluminium structure).

All numbers are metal optimisations. I used a patched **copy** of the module in my scratch folder: new keys
whose defaults give the current code. The copy reproduces today's metal and 3dp optima exactly (RO100 20:1
metal 2,431.4 g, 3dp 1,825.6 g; RO80 20:1 metal 1,488.4 g). The repo was not touched.
Scripts: `make_patched.py` (builds the copy), `idspg_lib.py`, `whatif.py`, `final.py`, `split.py`, `pin.py`;
outputs: `base_*.txt`, `wi_*.txt`, `wiA_*.txt`, `final_*.txt`. Each run takes 0–9 s.

### Current metal mass

| Case | Total | Motor | Structure (Al) | Steel gears | Bearings | Top 6 parts (g) | Width |
|---|---|---|---|---|---|---|---|
| RO100 20:1 (golden) | **2,431 g** | 710 | 844 | 702 | 176 | motor case 338 (base plate 182, wall 150); S1 carrier + **S2 sun** 221 (S2 sun 176 steel); S2 planets 193; S1 ring housing + top plate 164 (top plate 112); S2 ring 140; S2 carrier 92 | 79.60 mm |
| RO80 20:1 | **1,488 g** | 352 | 617 | 359 | 160 | motor case 218 (base plate 125, wall 89); S1 ring housing + top plate 118 (top plate 86); S2 ring 100; S2 ring housing 95 (flange 42, bearing seat 49); S2 planets 94; S1 carrier + S2 sun 87 | 72.45 mm |
| RO100 30:1 | **2,740 g** | 710 | 904 | 869 | 257 | motor case 338; S2 planets 328; S1 carrier + S2 sun 223; S2 ring 159; S2 carrier 158; S1 ring housing 155 | 83.25 mm |

Golden design: S1 30/45/120 m0.5, 3 planets; S2 41/41/123 m0.8, 4 planets; all planets at the 8 mm floor.
"Bearings" includes the double counts of bug 7 (22 g in the golden case).

### Why it is heavy

- **Motor case base plate, 182 g (RO100).** It is a full 5.5 mm aluminium disc of 126.5 mm. Its
  thickness is not a key: it is the bottom sun bearing's height + 1.5 (`a1_sun_bottom_casing_bearing_height`,
  line 1791). The unused key `base_plate_thickness` (4) is never read.
- **Case wall and plates.** `motor_casing_thickness` 3.5 mm sets the wall round the rotor (150 g) and the
  outer diameter of the top plate and the stage-2 flange. The plate over the motor
  (`a1_ring_gear_thickness_mounting_casing` 5 mm) is 112 g; the stage-2 flange
  (`a2_ring_gear_thickness_mounting_casing` 4 mm) is 36 g. The gap round the spinning rotor is 3 mm
  (`standard_clearance_1_5mm * 4` on the diameter, lines 1766–1767, 1788–1789, 2064).
- **The stage-2 sun is a solid steel cylinder.** 32.8 mm × 18 mm, plus a steel flange 49.6 mm × 7 mm:
  176 g (line 1839–1843). Only the 5 mm bolt hole is removed.
- **Planets at the 8 mm bearing floor** (two 8 × 12 × 3.5 bearings + 1 mm gap, line 1620–1626) with a
  10 mm hole. Steel needs less. S2 planets are 193 g.
- **5 mm steel ring walls** in both stages (`ring1RadialWidthMM` for stage 1, `ring_radial_thickness` for
  stage 2): 82 + 140 g.

### Proposed steps (cumulative; in order)

Masses after each step. "Same gears" means the optimiser kept the gear set.

| Step | RO100 20:1 | RO80 20:1 |
|---|---|---|
| now | 2,431.4 g, 79.60 mm | 1,488.4 g, 72.45 mm |
| M1 planet bearings | 2,433.6 g, 76.60 mm | 1,486.3 g, 70.45 mm |
| M2 rotor–case gap | 2,415.6 g (same gears) | 1,471.5 g (same gears) |
| M3 plates | 2,329.7 g, 73.60 mm (same gears) | 1,428.8 g, 67.45 mm (same gears) |
| M4a case wall | 2,235.6 g (new gears, see fits check) | 1,369.2 g (same gears) |
| M4b base plate | 2,150.0 g (same gears) | 1,313.1 g (same gears) |
| X1 top plate, S2 flange | 2,107.0 g, 71.60 mm (same gears) | 1,275.3 g, 65.45 mm (same gears) |
| M7 ring walls | 2,075.3 g (new gears) | 1,160.0 g, 64.45 mm (new gears) |
| X2 hollow S2 sun | **1,953.6 g, 71.60 mm** (same gears) | **1,141.3 g, 64.45 mm** (same gears) |

### M1 planet bearings (code change)

What 3dp assumes, both stages: two 8 × 12 × 3.5 mm bearings per planet (`planet_bearing_OD1/2` 12,
`planet_bearing_width1/2` 3.5), counted at 1 g each with a hard-coded count (`numPlanet * 2`, lines
1905–1906 and 2135–2136), floor `width*2 + planet_bearing_gap` = 8 mm (lines 1620–1626, hard-coded 2).
**Inconsistent:** the planet hole `planet_bore1/2` is 10 mm, smaller than the 12 mm bearings (bug B2).

Proposal: **stage 2 option A, stage 1 option C** (as INDSPG kept its stage-1 bearing).
- Stage 2 (metal): one NSK 688 per planet. `planet_bearings_per_planet2` 2 → 1, `planet_bearing_width2`
  3.5 → 5, `planet_bearing_OD2` 12 → 16, `planet_bore2` 10 → 16, `planet_bearing_mass_kg2` 0.001 → 0.00402.
  Floor 8 → 5 mm.
- Stage 1 (metal): keep two MR128; `planet_bore1` 10 → 12 (the hole really fits them).
- Rim check on both stages: `planet_min_rim_tooth_heights` null → 1.2, each stage with its own bearing OD
  (stage 1: 12 mm → at m0.5 at least 32 teeth; stage 2: 16 mm → at m0.8 at least 28 teeth).
- Code: new keys `planet_bearings_per_planet1/2` (3dp 2), `planet_bearing_mass_kg1/2` (3dp 0.001),
  `planet_min_rim_tooth_heights` (3dp null); floor `width*n + gap*(n-1)`; pass `planet_min_rim_tooth_heights`
  and `planet_bearing_OD1/2` into the two stage dicts (lines 35–47); add
  `StageN.planetHoldsBearingConstraint()` to both `stage_designs` lambdas (lines 2335–2346). The PSC
  path raises NotImplementedError; add it there too only for symmetry, as INDSPG did.
- Result: about the same mass, 2–3 mm narrower. RO100 takes a m1.3 stage 2 at 5 mm (planets 193 → 132 g,
  S1 carrier + S2 sun 221 → 270 g). RO80's old stage 1 (Np 29) fails the 12 mm rim check; it moves to 21/33/87.
- Option (rejected by numbers): 688 in stage 1 too. RO100 2,517 g (+83 g); **RO80 finds no design** (the
  stage-1 ring must fit inside the 55 mm stator bore).
- Pin load (noted, not checked): peak per planet (2 × tooth force, without the service factor), final
  designs: RO100 20:1 S1 1,212 N / S2 1,263 N; RO80 20:1 444 / 893 N; RO100 30:1 1,333 / 2,571 N. The 688
  is rated ~710 N static, two MR128 ~540 N: over in most cases.
- Risks: 3dp identical (defaults reproduce `*2`, 1 g, no check). Metal golden re-recorded. New keys:
  `idspg_variables.json`, `docs/variables/idspg.md`, `tests/variable_helpers.py` counts (idspg
  `fixed` 79, `code_only` 51), `tests/test_variable_categories_idspg.py`.

### M2 rotor-to-case gap (code change)

- The rotor spins inside the case with a 3 mm radial gap: `standard_clearance_1_5mm * 4` on the diameter,
  hard-coded at lines 1766, 1767, 1788, 1789, 2064. Proposal: new key `clearance_rotor_and_case`
  (3dp 3, metal **2**), used as `2 * clearance` there. `2*3.0` and `1.5*4` are both exactly 6.0, so 3dp
  stays bit-identical.
- **Ring-fits check for stage 2 must come with this step.** Today the stage-2 rule
  (`motorOD + 2*1.5`, gearbox_runner) only keeps the ring inside the case by coincidence:
  motorOD + 3 + 2×5 (ring wall) = Rotor_OD + 2×3.5 (case wall) + 6 (gap). Any smaller case or other ring
  wall lets the ring stick out and the flange volume (line 2068) go negative (bug B5). Add
  `ring PCD + 2 × ring wall <= case OD` to the stage-2 `stage_designs` lambda. It cannot bind in 3dp.
- Result: 15–18 g lighter, same gears.
- Risk: the gap in the 3dp CAD is drawn, not sent; no CAD value changes. Metal golden re-recorded.

### M3 plates (overrides only)

- `sec_carrier_thickness1` 5 → **3**, `sec_carrier_thickness2` 5 → **3**, `sun_coupler_hub_thickness1`
  4 → **3** (aluminium). Retainers stay 2 mm.
- Result: 43–86 g lighter and 3 mm narrower, same gears. In IDSPG the stage-2 carrier thickness also
  shortens the stage-2 sun (`fw_s2_used`) and its flange, and the hub thins the case height.
- Risks: none for 3dp (metal block only).

### M4 motor case (M4a override; M4b code change)

- **M4a** `motor_casing_thickness` 3.5 → **2** (wall, top-plate and flange OD, pattern bulge). 59–94 g
  lighter. RO100 changes gears: the case is now 121.5 mm and the M1 m1.3 stage-2 ring (121.8 mm) no longer
  fits (the fits check above).
- **M4b base plate**: new key `case_base_plate_thickness` (3dp null = today's full 5.5 mm disc; metal
  **2.5**). In metal the plate is 2.5 mm and a boss round the bottom sun bearing (OD bearing OD +
  6 × 1.5 = 36 mm) keeps the 5.5 mm height. Code: line 1796. 56–86 g lighter, same gears, same width
  (the boss keeps the height). Alternative: reuse the unused `base_plate_thickness` key, but its 3dp value
  (4) is not what 3dp uses (5.5), so it needs a null default anyway.
- Risks: 3dp identical (null). The boss size is my assumption; the user picks it.

### X1 (IDSPG extra): plate over the motor and stage-2 flange (overrides only)

- `a1_ring_gear_thickness_mounting_casing` 5 → **3** (the plate from the stator bore to the case OD that
  holds the stator and stage 1); `a2_ring_gear_thickness_mounting_casing` 4 → **3** (stage-2 ring flange).
- Result: 38–43 g lighter, **2 mm narrower** (the top plate is in `fw_s1_used`, line 447–453), same gears.
- Risks: both keys are written to the CAD (metal has none). The stator's 2 mm locating step
  (`motor_stator_extrusion_depth`) and its M3 screws go into the top plate; 3 mm is thin for that, check
  with the designer. `a1_ring_gear_relation` stays positive (RO100 13.75 mm, RO80 5.25 mm).

### M7 ring walls (code change, per stage)

- Each stage's wall from the pitch circle: max(**3 mm**, 1.25m + 1.2 × 2.25m), as SSPG/DSPG
  (`ring_min_rim_tooth_heights` 3dp null, metal 1.2). Stage 1 (m0.5–0.7): always 3 mm. Stage 2 (m0.8–1.4):
  3.16–5.53 mm.
- Keys: metal `ring1RadialWidthMM` 5 → 3 (stage 1), stage 2's 5 → 3. Today stage 2 reads
  `ring_radial_thickness` and `ring2RadialWidthMM` is read but never used (bug B6). Suggest each stage
  dict gets its own `ringRadialWidthMM` (ring1/ring2RadialWidthMM) and the code uses
  `StageN.getRingWallMM()` at: stage-1 steel OD (line 1775), `ring_OD2` (line 773), stage-2 ring mass
  (line 2056), CAD `a1_/a2_ring_radial_thickness` (lines 866, 975). 3dp values are all 5, so 3dp
  stays identical.
- Max diameter: stage 1's rule (`Stator_ID − 2 × ring1RadialWidthMM`) gains 4 mm (RO100 64 → 68 mm);
  stage-1 ring-fits check `PCD + 2 × wall1 <= Stator_ID` (cannot bind at m ≤ 0.7, keep for safety).
  Stage 2 uses the fits check from M2.
- Result: 32 g (RO100) and 115 g (RO80) lighter; both pick other gears. RO100's new stage 2 is 57/38/133
  m0.8 with 5 planets (ring 106 mm): the width term again (see below).
- Risks: `tests/test_metal_ring_mass.py` `idspg_steel_volumes_m3` uses `ring1RadialWidthMM` and
  `ring_radial_thickness` directly; it must use the per-stage walls. Metal golden re-recorded.

### X2 (IDSPG extra, optional): hollow stage-2 sun (code change)

- The stage-2 sun is solid steel (line 1839). Proposal: metal bore so the wall from the pitch circle is
  max(3 mm, 1.25m + 1.2 × 2.25m), at least the bolt hole; new key `sun2_rim_tooth_heights` (3dp null).
  The flange to the stage-1 carrier stays.
- Result: RO100 122 g lighter (S2 sun 45.6 mm: 165 → 43 g), RO80 19 g, same gears.
- Risks: a realism call: the sun becomes a 3.2 mm steel tube carrying stage 2's input torque
  (RO100: 12 N·m × stage-1 ratio). No CAD exists for it. The stage-1 sun's tip bearing
  (`sun_shaft_bearing_OD2` 16) must still fit; it does in both cases (bore 39.3 and 16.1 mm).

### Not proposed

M5 (print clearances), M6 (walls round bolts), M8 (smallest module), as for the other types. Not touched
either: the solid aluminium carrier discs (S2 carrier 88.9 mm × 6.35 mm, 106 g of 115 g in RO100) and the
steel stage-2 sun flange (47 g); both could be lighter but no earlier type changed them.

### The width term (known open issue) shows here

The cost's width is `fwPlanet1 + fwPlanet2` (lines 221, 2779), with K_Width 0.2 per mm (1 mm = 200 g).
In IDSPG the stage-1 face width does not change the actuator width at all (`fw_s1_used` is fixed by the
motor, line 554), so stage 1 is penalised for nothing. With all steps, RO100 20:1 picks 1,954 g at 71.6 mm;
with no width term it would pick **1,860 g at 81.6 mm**. RO80 picks the same design either way.

### Bugs found

| # | File:line | Effect | 3dp impact | Fix |
|---|---|---|---|---|
| B1 | `ActuatorandGearbox_IDSPG.py:2069` | Stage-2 "bearing step" goes negative when the bearing seat (bearing OD + 14) is smaller than the ring OD; it subtracts mass. Metal: RO100 20:1 −3.7 g, RO100 30:1 −6.0 g (final design still −4.7 g). | **Yes**: 3dp golden RO100 20:1 −3.3 g, RO80 −0.2 g | Clamp at 0 in both modes (as INDSPG's step-above-rotor fix); re-record 3dp and metal golden |
| B2 | lines 585/664 (read), 1885/2115 (mass) | `planet_bore1/2` 10 mm is smaller than the 12 mm bearings they hold | Yes if fixed in 3dp (planets lighter) | Metal: bore 12 (stage 1), 16 (stage 2) in M1; 3dp: user's call (CAD value) |
| B3 | lines 1952–1953, 2176–2177 | ISSUES bug 7: sun-shaft and planet bearings counted twice. With the 4.02 g 688 the error grows: final RO100 20:1 1,953.6 → 1,919.5 g (−34 g), RO80 1,141.3 → 1,111.2 g (−30 g), same gears | Yes (about −24 g golden 3dp) | Delete the duplicates; best done before M1 so the 688 is not counted twice |
| B4 | line 1912 | `2*0.006` added to stage 1 with no comment; probably the two 20 × 27 × 4 sun bearings (`a1_sun_bottom_casing_bearing_*`, `a1_sun_carrier_bearing_*`). Sun-shaft (4 g) and planet (1 g) masses are fixed numbers | No (if only commented) | Comment it, or name keys for those masses |
| B5 | `gearbox_runner.py` idspg `max_diameter`; mass line 2068 | The stage-2 limit keeps the ring inside the case only because 5 mm ring wall and 3.5 mm case wall happen to match; any change gives a negative flange volume | No today | Ring-fits check (M2 step) |
| B6 | lines 38, 45, 253, 652, 678, 866, 975 | `ring2RadialWidthMM` is read and never used; stage 2 uses `ring_radial_thickness`, which is also written to the CAD as `a1_ring_radial_thickness` although stage 1's real wall is `ring1RadialWidthMM` | No (all 5) | Per-stage walls in M7 |
| B7 | line 1764 | Stage-1 bearing step assumes the stage-1 output bearing OD < stator bore; no check (not hit: RO100 65 < 74, RO80 50 < 55) | No | Add to the stage-1 fits check if wanted |
| B8 | lines 2414–2421 | The re-built `opt_actuator` gets no `maxGearboxDiameter_Stg1` (default 140); nothing reads it afterwards | No | Pass it for tidiness |

### Expected result (all steps M1–M4b, X1, M7, X2)

| Case | Now | After all steps | + bug 7 fixed | Width now → after |
|---|---|---|---|---|
| RO100 20:1 (golden) | 2,431 g | **1,954 g** (−477) | 1,920 g | 79.60 → 71.60 mm |
| RO80 20:1 | 1,488 g | **1,141 g** (−347) | 1,111 g | 72.45 → 64.45 mm |
| RO100 30:1 | 2,740 g | **2,323 g** (−417) | not run | 83.25 → 77.64 mm |

Without X2: RO100 20:1 2,075 g, RO80 20:1 1,160 g. Case diameter: 126.5 → 121.5 mm (RO100),
105.6 → 100.6 mm (RO80). 3dp results and CAD files unchanged by every step (new keys default to today's
code); only B1, B2-in-3dp and bug 7 would change 3dp.

### Questions for the user

1. Stage-1 planet bearings: keep two MR128 with a 12 mm hole and a rim check (option C, recommended), or
   one 688 like stage 2 (option A: +83 g on RO100, no RO80 design)?
2. Rotor-to-case gap in metal: 3 → 2 mm round the spinning rotor?
3. Base plate: 2.5 mm with a 36 mm × 5.5 mm boss round the bottom bearing (new key), or other values?
4. IDSPG extras: top plate over the motor 5 → 3 mm and stage-2 flange 4 → 3 mm? (3 mm under the stator's
   2 mm locating step may be too thin.)
5. Hollow stage-2 sun (X2, −122 g on RO100): do it, and with which wall?
6. Stage-2 ring vs case: ring must fit inside the case OD (proposed), or may the ring stick out and set the
   actuator diameter?
7. Fix B1 (negative step) and bug 7 first? Both re-record the 3dp golden.

---

