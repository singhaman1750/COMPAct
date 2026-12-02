# Metal ICPG: realistic values

The ICPG part of ISSUES.md, "Metal: realistic values, one gearbox type at a time" (after SSPG, CPG,
WPG, DSPG, INDSPG and INSSPG: [metal_insspg_mass.md](metal_insspg_mass.md); CPG, the related compound
type, is in [metal_cpg_mass.md](metal_cpg_mass.md)). Every value change is metal only: the values are in
`icpg_params.json`, `icpg_metal_design_parameters` (new; before this, metal was the 3dp geometry in steel
and aluminium). Each new key is also in `cpg_3DP_design_parameters` with a value that gives today's 3dp
result; 3dp results and the CAD files are bit-identical, and metal has no CAD model.

Numbers are metal, re-optimised for RO100 at 10:1 (the golden case), RO80 at 8:1 and RO100 at 6:1. The
gear sets did not change in any step: RO100 10:1 18/49/29/96 (module 0.6), RO80 8:1 21/43/29/93 (0.5),
RO100 6:1 21/35/28/84 (0.8), 3 planets each.

## Where the metal mass was (RO100 10:1)

2,125 g (motor 710 g): the motor case 326 g (it wraps the whole 113.5 mm outer rotor: wall, bottom
plate, bolt bosses and a solid ring round the input bearing), the planets 195 g, the ring housing 192 g,
the two input (bottom-casing) bearings 163 g (2 x 81.6 g), the steel ring 133 g (5 mm wall) and the sun
hub 117 g. RO80 8:1 (1,328 g) had 298 g of input bearings: two 75 x 95 x 10 mm (149 g each), because the
lookup takes the smallest bore, not the lightest bearing.

## Steps

- **M1: planet bearings — skipped for ICPG.** Today's two 8 x 12 x 3.5 mm bearings per compound planet
  are light (1 g each) and their 12 mm seats and 10 mm hole fit them; CPG's rim check (option C) would
  remove the RO80 8:1 golden design (its small planet lobe has a 0.6 mm rim round the bearing).
- **M2: rotor-to-case gap** 3 -> **2 mm** (radial, round the spinning outer rotor). New key
  `clearance_rotor_and_case` (3dp 3 mm, which is today's `Rotor_OD + 4 x 1.5 mm` bit for bit).
  Case 2 mm smaller in diameter; 12.6 g (RO100) and 13.5 g (RO80) lighter.
- **M3: plates.** Secondary carrier (`sec_carrier_thickness`, machined aluminium) 7 -> **3 mm**; sun hub
  (`sun_coupler_hub_thickness`) 5 -> **4 mm** (the user's pick, not the plan's 3 mm: it keeps the thread
  length of the rotor screws, as INCPG and INSSPG; 3 mm would save about 3 g and 1 mm more). 1-2.3 mm
  narrower: the sun length now sits on the motor-height floor (designer question Q5), which caps the
  saving. 25-36 g lighter.
- **M4: motor case** (`Motor_case_thickness`) 3 -> **2 mm**: the wall, the bottom plate and the ring's lid
  flange, one value (no separate base-plate key, as decided). 60-85 g lighter; no width change.
- **M7: ring wall** from the pitch circle, as CPG: max(**3 mm**, 1.25 x m + 1.2 x 2.25 x m) with the small
  module, i.e. 3 mm up to module 0.76, 3.16 mm at 0.8 (`ringRadialWidthMM` 3, new `ring_min_rim_tooth_heights`
  1.2; 3dp null keeps the fixed 5 mm). `getRingWallMM` is in ICPG's gearbox class and `setVariables` takes
  the wall from it. No module is rejected.
  - The max-diameter rule limits only the big-planet envelope, so the ring can reach past the stator bore
    (ISSUES bug 25, 3dp). A metal-only ring-fits check (`ringFitsConstraint`, both search paths) keeps
    `Nr x m + 2 x wall` within the stator bore. It does not bind in any case here (RO80 4-8:1, RO100
    4-12:1 give the same designs with and without it; the closest is RO100 5:1 and 6:1, 73.5 of 74 mm).
  - The wall moves steel into the aluminium housing: 39 g (RO100 10:1), 11 g (RO80), 3 g (RO100 6:1).
- **E1: input bearing.** New key `input_bearing_bore_slack_MM`: null in 3dp (today's smallest-bore lookup),
  **3 mm** in metal: the lightest catalogue bearing whose bore is within 3 mm of the request
  (`lightest_bearing_by_id`). RO80: 75 x 95 x 10 (149 g) -> **76.2 x 88.9 x 6.35 (70 g)**, 187 g lighter with
  both counted and 3.65 mm narrower (the case ring round the smaller bearing adds 6 g). RO100 already has
  the thin 88.9 x 101.6 x 6.35 (no lighter one within 3 mm): no change, so the metal golden is unchanged.
- **E4: main carrier plate.** New key `carrier_plate_thickness` (mass only): null in 3dp keeps the solid disk
  as thick as the output bearing (9 mm on RO100); metal **4 mm** aluminium plate plus a 2 mm bearing-seat ring
  over the bearing's width (as WPG's carrier 6 -> 4 mm). 28 g (RO100) and 11 g (RO80) lighter.
- Not doing: E2 (the mass counts two input bearings, the axial stack has room for one: CAD check first,
  ISSUES bug 26; -82 g RO100, -70 g RO80), E3 (sun hub pocket to the bearing seat, about -41 / -30 g: needs a
  look at the CAD), M5, M6, M8. **ICPG metal is done.**

## Results

Metal mass (g) / actuator width (mm):

| Step | RO100 10:1 (golden) | RO80 8:1 | RO100 6:1 |
|---|---|---|---|
| dev | 2,125.0 / 65.13 | 1,327.8 / 55.65 | 1,926.3 / 63.80 |
| M2 gap 2 mm | 2,112.4 / 65.13 | 1,314.3 / 55.65 | 1,913.7 / 63.80 |
| M3 plates | 2,076.8 / 62.80 | 1,289.5 / 54.65 | 1,884.0 / 62.80 |
| M4 case 2 mm | 1,991.9 / 62.80 | 1,229.0 / 54.65 | 1,799.1 / 62.80 |
| M7 ring wall | 1,952.6 / 62.80 | 1,218.2 / 54.65 | 1,796.2 / 62.80 |
| E1 input bearing | 1,952.6 / 62.80 | 1,031.3 / 51.00 | 1,796.2 / 62.80 |
| E4 carrier plate | **1,925.0 / 62.80** | **1,020.6 / 51.00** | **1,768.6 / 62.80** |

In all, 200 g (9 %, RO100 10:1), 307 g (23 %, RO80 8:1) and 158 g (8 %, RO100 6:1) lighter, 1.0-4.7 mm
narrower, and the case 4 mm smaller in diameter on both motors. The plan's estimates (1,922 / 1,021 / 1,766 g)
used a 3 mm sun hub; the 4 mm hub adds 1.4-3.3 g. Other ratios after all steps: RO80 4-8:1 1,001-1,021 g
(9:1 has no design, as before); RO100 4-12:1 1,605-1,968 g.

## Not changed (logged)

- ISSUES bug 25: in 3dp the ring can reach past the stator bore (RO80 4-6:1; with the 5 mm wall also RO80
  8:1 and RO100 6:1). A 3dp check would change 3dp designs, probably the RO80 8:1 golden; after a CAD look.
- ISSUES bug 26 (E2): the input bearing is counted twice.
- ISSUES bug 27: in 3dp the input-bearing lookup picks the smallest bore, not the lightest bearing (RO80).
- ISSUES bug 28: the sun-shaft bearings are 4 x 1 g, though 8 x 16 x 5 mm is a 688 (about 4 g), and
  `sun_sec_carrier_bearing_massKG` (7.3 g) is never read.
- Noted in the plan, not logged separately: the ring's middle section can go negative when the motor-height
  floor is off (not in these cases), the lid flange is 4.5 mm smaller in diameter than the case (about 9 g),
  and the planet width floor applies only when the two lobes together are short.
- The variable spec still describes the input bearing as a `bearings_discrete` lookup (its reason notes the
  metal rule); the checked cases (RO100) give the same bearing either way.
