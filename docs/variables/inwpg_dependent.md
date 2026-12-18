# INWPG_DEPENDENT variables by category

Generated from `config_files/variables/inwpg_dependent_variables.json` by `python tools/variables/render.py`; edit the JSON, not this page.

Every INWPG dependent variable sorted into input / optimisation / fixed / dependent. 'cad_variables' are the 146 variables INWPG dependent writes to CADs/INWPG/inwpg_dependent_equations_onshape.txt, in that order; 'code_only' are values the code uses but does not write to the CAD file (including the small module module_s: the CAD file has one module) and every config key the CAD does not use; 'unused_config_blocks' are config blocks INWPG never reads. tests/test_variable_categories.py checks the lists against the code and re-evaluates every formula and lookup; docs/variables/inwpg_dependent.md is generated from this file (python tools/variables/render.py).

## Categories

- **Input**: chosen parts and material: the motor's dimensions and torque, the motor driver's mount dimensions, the gear material's allowable stress
- **Optimisation**: searched by the optimiser: teeth, module, number of planets
- **Fixed**: constants that don't depend on the design: clearances, wall thicknesses, fastener and bearing choices, feature sizes, the gear standard
- **Dependent**: computed from the variables above, by a formula, a catalogue lookup (bearings, bolts, nuts) or a rule the code applies (the tooth-stress rule for face widths)

Confidence:

- **high**: the code reads it directly from one source, or computes it with an explicit formula
- **medium**: the code is clear, but the category is a judgement call (see the reason)
- **low**: can't be decided from the code alone

## Count

| Category | CAD variables | Code-only |
|---|---|---|
| Input | 21 | 2 |
| Optimisation | 5 | 1 |
| Fixed | 57 | 30 |
| Dependent | 63 | 3 |
| **Total** | **146** | **36** |

CAD variables by confidence: high 146, medium 0, low 0

## Rules shared by every gearbox

From `config_files/variables/rules.json`; the test holds every gearbox's file to them.

- names matching `^(a[12]_)?Nr(_[bs]|[0-9]*)$` are **Dependent / implicit constraint**: ring-gear teeth are implicitly constrained: the coaxial geometric constraint (e.g. Nr = Ns + 2 x Np) fixes them once the sun and planet teeth are chosen, so the optimiser sets them instead of searching them
- names matching `^fw_(s_calc|p|p_b|r|r_s)$` are **Dependent / stress rule**: gear face widths follow from the tooth-stress rule: the optimisation variables, the motor torque, the gear material and the safety factors fix them, and the optimiser always takes the smallest width that passes (widths that are a formula of another width, e.g. CPG's fw_p_s = fw_r + clearance_planet, are dependent / formula) Exceptions: inwpg_dependent: `fw_p_b`; inwpg_independent: `fw_p_b`; incpg_dependent: `fw_r`; incpg_independent: `fw_r`.
- names matching `^a[12]_fw_(s_calc|r)[12]?$` are **Dependent / stress rule**: the same stress-rule face widths in a two-stage gearbox, under the stage prefixes a1_ / a2_ (the planet width a1_fw_p / a2_fw_p is a copy of the ring width, so it is dependent / formula and not in this rule)

## Input (21)

| # | Variable | Sub-type | Source / formula | Depends on | Confidence | Why |
|---|---|---|---|---|---|---|
| 1 | `motor_OD` | motor | motors.json → motors.<motor>.geometry → `stator_OD` |  | high | read from the chosen motor's geometry (the stator's outer diameter) |
| 2 | `rotor_OD` | motor | motors.json → motors.<motor>.geometry → `rotor_OD` |  | high | read from the chosen motor's geometry |
| 3 | `stator_ID` | motor | motors.json → motors.<motor>.geometry → `stator_ID` |  | high | read from the chosen motor's geometry |
| 4 | `rotor_height` | motor | motors.json → motors.<motor>.geometry → `rotor_height` |  | high | read from the chosen motor's geometry |
| 5 | `rotor_ID` | motor | motors.json → motors.<motor>.geometry → `rotor_ID` |  | high | read from the chosen motor's geometry |
| 6 | `stator_height` | motor | motors.json → motors.<motor>.geometry → `stator_height` |  | high | read from the chosen motor's geometry |
| 7 | `stator_OD` | motor | motors.json → motors.<motor>.geometry → `stator_OD` |  | high | read from the chosen motor's geometry |
| 8 | `stator_hole_dia` | motor | motors.json → motors.<motor>.geometry → `stator_hole_dia` |  | high | read from the chosen motor's geometry |
| 9 | `stator_top_height` | motor | motors.json → motors.<motor>.geometry → `stator_wire_top_height` |  | high | read from the chosen motor's geometry |
| 10 | `stator_mid_height` | motor | motors.json → motors.<motor>.geometry → `stator_mid_height` |  | high | read from the chosen motor's geometry |
| 11 | `stator_bottom_height` | motor | motors.json → motors.<motor>.geometry → `stator_wire_bottom_height` |  | high | read from the chosen motor's geometry |
| 12 | `stator_inside_OD` | motor | motors.json → motors.<motor>.geometry → `stator_wire_OD` |  | high | read from the chosen motor's geometry |
| 13 | `stator_hole_num` | motor | motors.json → motors.<motor>.geometry → `stator_hole_num` |  | high | read from the chosen motor's geometry |
| 14 | `stator_inside_ID` | motor | motors.json → motors.<motor>.geometry → `stator_wire_ID` |  | high | read from the chosen motor's geometry |
| 15 | `driver_upper_holes_dist_from_center` | driver | config.json → Motor_drivers.OdrivePro → `driver_upper_holes_dist_from_center` |  | high | read from the chosen motor driver (OdrivePro); like the motor, it changes with the chosen part |
| 16 | `driver_lower_holes_dist_from_center` | driver | config.json → Motor_drivers.OdrivePro → `driver_lower_holes_dist_from_center` |  | high | read from the chosen motor driver (OdrivePro); like the motor, it changes with the chosen part |
| 17 | `driver_side_holes_dist_from_center` | driver | config.json → Motor_drivers.OdrivePro → `driver_side_holes_dist_from_center` |  | high | read from the chosen motor driver (OdrivePro); like the motor, it changes with the chosen part |
| 18 | `driver_mount_holes_dia` | driver | config.json → Motor_drivers.OdrivePro → `driver_mount_holes_dia` |  | high | read from the chosen motor driver (OdrivePro); like the motor, it changes with the chosen part |
| 19 | `driver_mount_inserts_OD` | driver | config.json → Motor_drivers.OdrivePro → `driver_mount_inserts_OD` |  | high | read from the chosen motor driver (OdrivePro); like the motor, it changes with the chosen part |
| 20 | `driver_mount_thickness` | driver | config.json → Motor_drivers.OdrivePro → `driver_mount_thickness` |  | high | read from the chosen motor driver (OdrivePro); like the motor, it changes with the chosen part |
| 21 | `driver_mount_height` | driver | config.json → Motor_drivers.OdrivePro → `driver_mount_height` |  | high | read from the chosen motor driver (OdrivePro); like the motor, it changes with the chosen part |

## Optimisation (5)

| # | Variable | Sub-type | Source / formula | Depends on | Confidence | Why |
|---|---|---|---|---|---|---|
| 1 | `Ns` | teeth | optimiser (`optimizationInrunnerWolfromPlanetaryActuator`) |  | high | sun teeth: searched by the optimiser loop |
| 2 | `Np_b` | teeth | optimiser (`optimizationInrunnerWolfromPlanetaryActuator`) |  | high | big planet teeth: searched by the optimiser loop |
| 3 | `Np_s` | teeth | optimiser (`optimizationInrunnerWolfromPlanetaryActuator`) |  | high | small planet teeth: searched by the optimiser loop |
| 4 | `num_planet` | planets | optimiser (`optimizationInrunnerWolfromPlanetaryActuator`) |  | high | number of planets: searched by the optimiser loop |
| 5 | `module` | module | optimiser (`optimizationInrunnerWolfromPlanetaryActuator`) |  | high | the big module (sun, big planet, big ring): searched by the optimiser loop; the CAD file has this one module (code attribute module_b; the small module is module_s, code-only) |

## Fixed (57)

| # | Variable | Sub-type | Source / formula | Depends on | Confidence | Why |
|---|---|---|---|---|---|---|
| 1 | `pressure_angle_deg` | gear standard | config.json → Gear_standard_parameters → `pressureAngleDEG` |  | high | gear standard, the same for every gearbox type |
| 2 | `clearance_planet` | clearance | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `clearance_planet` |  | high | constant from the INWPG 3DP design parameters |
| 3 | `clearance_case_mount_holes_shell_thickness` | clearance | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `clearance_case_mount_holes_shell_thickness` |  | high | constant from the INWPG 3DP design parameters |
| 4 | `standard_clearance_1_5mm` | clearance | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `standard_clearance_1_5mm` |  | high | constant from the INWPG 3DP design parameters |
| 5 | `standard_clearance_2_mm` | clearance | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `standard_clearance_2_mm` |  | high | constant from the INWPG 3DP design parameters |
| 6 | `standard_fillet_1_5mm` | feature size | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `standard_fillet_1_5mm` |  | high | constant from the INWPG 3DP design parameters |
| 7 | `standard_fillet_3_mm` | feature size | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `standard_fillet_3_mm` |  | high | constant from the INWPG 3DP design parameters |
| 8 | `standard_bearing_insertion_chamfer` | feature size | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `standard_bearing_insertion_chamfer` |  | high | constant from the INWPG 3DP design parameters |
| 9 | `bearingIDClearanceMM` | constraint constant | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `bearingIDClearanceMM` |  | high | constant from the INWPG 3DP design parameters |
| 10 | `tight_clearance_3DP` | clearance | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `tight_clearance_3DP` |  | high | constant from the INWPG 3DP design parameters |
| 11 | `loose_clearance_3DP` | clearance | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `loose_clearance_3DP` |  | high | constant from the INWPG 3DP design parameters |
| 12 | `bearing_step_width` | bearing (chosen part) | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `bearing_step_width` |  | high | constant from the INWPG 3DP design parameters |
| 13 | `motor_mount_driver_hole_dia` | fastener size | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `motor_mount_driver_hole_dia` |  | high | constant from the INWPG 3DP design parameters |
| 14 | `motor_mount_driver_hole_num` | fastener size | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `motor_mount_driver_hole_num` |  | high | constant from the INWPG 3DP design parameters |
| 15 | `rotor_hub_thickness` | wall thickness | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `rotor_hub_thickness` |  | high | constant from the INWPG 3DP design parameters |
| 16 | `rotor_hub_height` | feature size | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `rotor_hub_height` |  | high | constant from the INWPG 3DP design parameters |
| 17 | `rotor_hub_sun_hole_dia` | fastener size | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `rotor_hub_sun_hole_dia` |  | high | constant from the INWPG 3DP design parameters |
| 18 | `rotor_hub_sun_hole_num` | fastener size | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `rotor_hub_sun_hole_num` |  | high | constant from the INWPG 3DP design parameters |
| 19 | `rotor_bottom_bearing_ID` | bearing (chosen part) | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `rotor_bottom_bearing_ID` |  | high | constant from the INWPG 3DP design parameters |
| 20 | `rotor_bottom_bearing_OD` | bearing (chosen part) | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `rotor_bottom_bearing_OD` |  | high | constant from the INWPG 3DP design parameters |
| 21 | `rotor_bottom_bearing_width` | bearing (chosen part) | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `rotor_bottom_bearing_width` |  | high | constant from the INWPG 3DP design parameters |
| 22 | `planet_pin_bolt_dia` | fastener size | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `planet_pin_bolt_dia` |  | high | constant from the INWPG 3DP design parameters |
| 23 | `planet_shaft_step_offset` | planet part | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `planet_shaft_step_offset` |  | high | constant from the INWPG 3DP design parameters |
| 24 | `planet_bearing_OD` | bearing (chosen part) | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `planet_bearing_OD` |  | high | constant from the INWPG 3DP design parameters |
| 25 | `planet_bearing_width` | bearing (chosen part) | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `planet_bearing_width` |  | high | constant from the INWPG 3DP design parameters |
| 26 | `planet_bearing_ID` | bearing (chosen part) | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `planet_bearing_ID` |  | high | constant from the INWPG 3DP design parameters |
| 27 | `sun_coupler_hub_thickness` | wall thickness | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `sun_coupler_hub_thickness` |  | high | constant from the INWPG 3DP design parameters |
| 28 | `sun_shaft_bearing_ID` | bearing (chosen part) | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `sun_shaft_bearing_ID` |  | high | constant from the INWPG 3DP design parameters |
| 29 | `sun_shaft_bearing_OD` | bearing (chosen part) | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `sun_shaft_bearing_OD` |  | high | constant from the INWPG 3DP design parameters |
| 30 | `sun_shaft_bearing_width` | bearing (chosen part) | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `sun_shaft_bearing_width` |  | high | constant from the INWPG 3DP design parameters |
| 31 | `sun_central_bolt_dia` | fastener size | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `sun_central_bolt_dia` |  | high | constant from the INWPG 3DP design parameters |
| 32 | `sec_carrier_thickness` | wall thickness | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `sec_carrier_thickness` |  | high | constant from the INWPG 3DP design parameters |
| 33 | `carrier_trapezoidal_support_sun_offset` | feature size | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `carrier_trapezoidal_support_sun_offset` |  | high | constant from the INWPG 3DP design parameters |
| 34 | `carrier_trapezoidal_support_hole_PCD_offset_output_bearing_ID` | bearing (chosen part) | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `carrier_trapezoidal_support_hole_PCD_offset_output_bearing_ID` |  | high | constant from the INWPG 3DP design parameters |
| 35 | `carrier_trapezoidal_support_hole_dia` | fastener size | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `carrier_trapezoidal_support_hole_dia` |  | high | constant from the INWPG 3DP design parameters |
| 36 | `case_mounting_surface_height` | wall thickness | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `case_mounting_surface_height` |  | high | constant from the INWPG 3DP design parameters |
| 37 | `case_mounting_hole_dia` | fastener size | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `case_mounting_hole_dia` |  | high | constant from the INWPG 3DP design parameters |
| 38 | `motor_case_thickness` | wall thickness | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `motor_case_thickness` |  | high | constant from the INWPG 3DP design parameters |
| 39 | `output_mount_hole_dia` | fastener size | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `output_mount_hole_dia` |  | high | constant from the INWPG 3DP design parameters |
| 40 | `actuactor_mount_hole_dia` | fastener size | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `actuactor_mount_hole_dia` |  | high | constant from the INWPG 3DP design parameters |
| 41 | `motor_case_OD_base_to_chamfer` | feature size | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `motor_case_OD_base_to_chamfer` |  | high | constant from the INWPG 3DP design parameters |
| 42 | `pattern_offset_from_motor_case_OD_base` | feature size | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `pattern_offset_from_motor_case_OD_base` |  | high | constant from the INWPG 3DP design parameters |
| 43 | `pattern_bulge_dia` | feature size | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `pattern_bulge_dia` |  | high | constant from the INWPG 3DP design parameters |
| 44 | `pattern_num_bulge` | feature size | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `pattern_num_bulge` |  | high | constant from the INWPG 3DP design parameters |
| 45 | `pattern_depth` | feature size | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `pattern_depth` |  | high | constant from the INWPG 3DP design parameters |
| 46 | `magnet_mount_hole_dia` | fastener size | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `magnet_mount_hole_dia` |  | high | constant from the INWPG 3DP design parameters |
| 47 | `magnet_thickness` | wall thickness | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `magnet_thickness` |  | high | constant from the INWPG 3DP design parameters |
| 48 | `magnet_dia` | feature size | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `magnet_dia` |  | high | constant from the INWPG 3DP design parameters |
| 49 | `magnet_mount_thickness` | wall thickness | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `magnet_mount_thickness` |  | high | constant from the INWPG 3DP design parameters |
| 50 | `magnet_pattern_bulge_dia` | feature size | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `magnet_pattern_bulge_dia` |  | high | constant from the INWPG 3DP design parameters |
| 51 | `magnet_pattern_bulge_number` | feature size | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `magnet_pattern_bulge_number` |  | high | constant from the INWPG 3DP design parameters |
| 52 | `magnet_mount_height` | feature size | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `magnet_mount_height` |  | high | constant from the INWPG 3DP design parameters |
| 53 | `ring_gearbox_casing_thickness` | wall thickness | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `ring_gearbox_casing_thickness` |  | high | constant from the INWPG 3DP design parameters |
| 54 | `carrier_thickness` | wall thickness | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `carrier_thickness` |  | high | constant from the INWPG 3DP design parameters |
| 55 | `carrier_ring_bearing_ID` | bearing (chosen part) | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `carrier_ring_bearing_ID` |  | high | constant from the INWPG 3DP design parameters |
| 56 | `carrier_ring_bearing_OD` | bearing (chosen part) | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `carrier_ring_bearing_OD` |  | high | constant from the INWPG 3DP design parameters |
| 57 | `carrier_ring_bearing_width` | bearing (chosen part) | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `carrier_ring_bearing_width` |  | high | constant from the INWPG 3DP design parameters |

## Dependent (63)

| # | Variable | Sub-type | Source / formula | Depends on | Confidence | Why |
|---|---|---|---|---|---|---|
| 1 | `Nr_b` | implicit constraint | `Ns + Np_b * 2` | Ns, Np_b | high | implicitly constrained: the geometric constraints fix the ring teeth once the sun and planet teeth are chosen (Ns + 2 x Np_b: the big ring), and the optimiser sets them instead of searching them (the code lists them among the optimisation variables) |
| 2 | `Nr_s` | implicit constraint | `Ns + Np_b + Np_s` | Np_s, Ns, Np_b | high | implicitly constrained: the geometric constraints fix the ring teeth once the sun and planet teeth are chosen (Ns + Np_b + Np_s: the small ring), and the optimiser sets them instead of searching them (the code lists them among the optimisation variables) |
| 3 | `pressure_angle` | formula | `pressure_angle_deg * pi / 180` | pressure_angle_deg | high | pressure angle in radians (the CAD file also carries it in degrees as pressure_angle_deg) |
| 4 | `motor_height` | formula | `stator_top_height + stator_mid_height + stator_bottom_height` | stator_top_height, stator_mid_height, stator_bottom_height | high | motor length of a frameless inrunner: the stator's top wire height, middle height and bottom wire height (motorLengthMM) |
| 5 | `rotor_top_bearing_ID` | lookup | `bearings_discrete(idRequiredMM=module * Ns + 2 * standard_clearance_1_5mm if module * Ns + 2 * standard_clearance_1_5mm > min_rotor_top_bearing_ID else min_rotor_top_bearing_ID)` → getBearingIDMM | min_rotor_top_bearing_ID, module, Ns, standard_clearance_1_5mm | high | catalogue bearing chosen by bearings_discrete for the bore the design needs (at least the motor's configured minimum bore, min_rotor_top_bearing_ID) (smallest one that fits); this is its bore |
| 6 | `rotor_top_bearing_OD` | lookup | `bearings_discrete(idRequiredMM=module * Ns + 2 * standard_clearance_1_5mm if module * Ns + 2 * standard_clearance_1_5mm > min_rotor_top_bearing_ID else min_rotor_top_bearing_ID)` → getBearingODMM | min_rotor_top_bearing_ID, module, Ns, standard_clearance_1_5mm | high | catalogue bearing chosen by bearings_discrete for the bore the design needs (at least the motor's configured minimum bore, min_rotor_top_bearing_ID) (smallest one that fits); this is its outer diameter |
| 7 | `rotor_top_bearing_width` | lookup | `bearings_discrete(idRequiredMM=module * Ns + 2 * standard_clearance_1_5mm if module * Ns + 2 * standard_clearance_1_5mm > min_rotor_top_bearing_ID else min_rotor_top_bearing_ID)` → getBearingWidthMM | min_rotor_top_bearing_ID, module, Ns, standard_clearance_1_5mm | high | catalogue bearing chosen by bearings_discrete for the bore the design needs (at least the motor's configured minimum bore, min_rotor_top_bearing_ID) (smallest one that fits); this is its width |
| 8 | `big_ring_radial_width` | formula | getRingWallMM - module: ringRadialWidthMMBig if ring_min_rim_tooth_heights is null (3dp: the wall beyond the addendum), else max(ringRadialWidthMMBig, 1.25 x module + ring_min_rim_tooth_heights x 2.25 x module) - module (metal: the rim-rule wall from the pitch circle, at least ringRadialWidthMMBig = 3 mm, given as the wall beyond the addendum) | ringRadialWidthMMBig, ring_min_rim_tooth_heights, module | high | big ring gear wall beyond its addendum circle; ring gear 1's outer diameter and steel mass (ring1RadialWidthMM in the mass model) |
| 9 | `small_ring_radial_width` | formula | getRingWallMM - module_s: ringRadialWidthMMSmall if ring_min_rim_tooth_heights is null (3dp: the wall beyond the addendum), else max(ringRadialWidthMMSmall, 1.25 x module_s + ring_min_rim_tooth_heights x 2.25 x module_s) - module_s (metal: the rim-rule wall from the pitch circle, at least ringRadialWidthMMSmall = 3 mm, given as the wall beyond the addendum) | ringRadialWidthMMSmall, ring_min_rim_tooth_heights, module_s | high | small ring gear wall beyond its addendum circle; ring gear 2's outer diameter and steel mass, and the output bearing's bore |
| 10 | `h_a` | formula | `1 * module` | module | high | addendum, standard proportion of the module |
| 11 | `h_b` | formula | `1.25 * module` | module | high | standard proportion of the module (same value as h_f) |
| 12 | `h_f` | formula | `1.25 * module` | module | high | dedendum, standard proportion of the module |
| 13 | `clr_tip_root` | formula | `h_f - h_a` | h_f, h_a | high | tip-root clearance from addendum and dedendum |
| 14 | `clr_tip_root_s` | formula | `h_f - h_a` | h_f, h_a | high | computed by the code: h_f - h_a |
| 15 | `dp_s` | formula | `module * Ns` | module, Ns | high | pitch diameter |
| 16 | `db_s` | formula | `dp_s * cos(pressure_angle)` | dp_s, pressure_angle | high | base-circle diameter |
| 17 | `alpha_s` | formula | `(dp_s ** 2 - db_s ** 2) ** 0.5 / db_s * 180 / pi - pressure_angle_deg` | pressure_angle_deg, db_s, dp_s | high | involute angle used to draw the tooth |
| 18 | `beta_s` | formula | `(360 / (4 * Ns) - alpha_s) * 2` | alpha_s, Ns | high | tooth angle used to draw the tooth |
| 19 | `fw_s_calc` | stress rule | b = FOS x |Ft_sp_big| x qe x qk / (gear_allowable_stress x module) on the sun - big planet mesh (mitStressAnalysisMinFacewidth); Ft_sp_big, Ft_rp_big, Ft_rp_small = serviceFactor x motor_peak_torque / (num_planet x pitch radius) with the Wolfrom force ratios (the code takes their absolute values: Ft_rp_small is negative); qe = 1 / contact ratio of the mesh, qk = curve fit in the tooth count of the mesh; then the planet stack (big ring + small ring + clearance_planet) is capped at planet_stack_stator_heights x stator_height: when it is longer, all five widths are scaled by (cap - clearance_planet) / (big ring + small ring), so the capped gears carry the same fraction of the torque; fw_s_calc = b (scaled) | module, module_s, Ns, Np_b, Np_s, Nr_b, Nr_s, num_planet, pressure_angle, motor_peak_torque, gear_allowable_stress, FOS, serviceFactor, planet_bearing_width, planet_bearing_gap, planet_stack_stator_heights, stator_height, clearance_planet | high | sun face width from the tooth-stress rule, scaled by the planet-stack cap when it applies: fixed by the optimisation variables, the motor torque, the gear material, the safety factors and the cap |
| 20 | `dp_p_b` | formula | `module * Np_b` | module, Np_b | high | big-planet pitch diameter |
| 21 | `db_p_b` | formula | `dp_p_b * cos(pressure_angle)` | dp_p_b, pressure_angle | high | base-circle diameter |
| 22 | `alpha_p_b` | formula | `(dp_p_b ** 2 - db_p_b ** 2) ** 0.5 / db_p_b * 180 / pi - pressure_angle_deg` | pressure_angle_deg, db_p_b, dp_p_b | high | involute angle used to draw the tooth |
| 23 | `beta_p_b` | formula | `(360 / (4 * Np_b) - alpha_p_b) * 2` | alpha_p_b, Np_b | high | tooth angle used to draw the tooth |
| 24 | `fw_p_b` | formula | `fw_r_b` | fw_r_b | high | computed by the code: fw_r_b |
| 25 | `dp_r_b` | formula | `module * Nr_b` | module, Nr_b | high | computed by the code: module * Nr_b |
| 26 | `db_r_b` | formula | `dp_r_b * cos(pressure_angle)` | dp_r_b, pressure_angle | high | computed by the code: dp_r_b * cos(pressure_angle) |
| 27 | `alpha_r_b` | formula | `(dp_r_b ** 2 - db_r_b ** 2) ** 0.5 / db_r_b * 180 / pi - pressure_angle_deg` | pressure_angle_deg, db_r_b, dp_r_b | high | computed by the code: (dp_r_b ** 2 - db_r_b ** 2) ** 0.5 / db_r_b * 180 / pi - pressure_angle_deg |
| 28 | `beta_r_b` | formula | `(360 / (4 * Nr_b) + alpha_r_b) * 2` | alpha_r_b, Nr_b | high | computed by the code: (360 / (4 * Nr_b) + alpha_r_b) * 2 |
| 29 | `fw_r_b` | stress rule | b1 = FOS x |Ft_sp_big| x qe x qk / (gear_allowable_stress x module) (sun - big planet), b2 = the same with |Ft_rp_big| on the big planet - big ring mesh; big-planet width = max(b1, b2); the small planet takes b3 = FOS x |Ft_rp_small| x qe x qk / (gear_allowable_stress x module_s); the big ring takes b2, unless the bearing minimum applies, when it takes the big planet's raised width; if the big and small planets together are below 2 x planet_bearing_width + planet_bearing_gap, each is raised to at least planet_bearing_width + planet_bearing_gap / 2 (the rings take the planets' widths); Ft_sp_big, Ft_rp_big, Ft_rp_small = serviceFactor x motor_peak_torque / (num_planet x pitch radius) with the Wolfrom force ratios (the code takes their absolute values: Ft_rp_small is negative); qe = 1 / contact ratio of the mesh, qk = curve fit in the tooth count of the mesh; then the planet stack (big ring + small ring + clearance_planet) is capped at planet_stack_stator_heights x stator_height: when it is longer, all five widths are scaled by (cap - clearance_planet) / (big ring + small ring), so the capped gears carry the same fraction of the torque; fw_r_b = the big-ring width (scaled) | module, module_s, Ns, Np_b, Np_s, Nr_b, Nr_s, num_planet, pressure_angle, motor_peak_torque, gear_allowable_stress, FOS, serviceFactor, planet_bearing_width, planet_bearing_gap, planet_stack_stator_heights, stator_height, clearance_planet | high | big-ring face width from the tooth-stress rule (its own planet - big ring mesh; the big planet's raised width when the bearing minimum applies), scaled by the planet-stack cap; the big planet's width fw_p_b is a copy of it (the reverse of WPG) |
| 30 | `dp_r_s` | formula | `module_s * Nr_s` | module_s, Nr_s | high | small-ring pitch diameter (small module) |
| 31 | `db_r_s` | formula | `dp_r_s * cos(pressure_angle)` | dp_r_s, pressure_angle | high | computed by the code: dp_r_s * cos(pressure_angle) |
| 32 | `alpha_r_s` | formula | `(dp_r_s ** 2 - db_r_s ** 2) ** 0.5 / db_r_s * 180 / pi - pressure_angle_deg` | pressure_angle_deg, db_r_s, dp_r_s | high | computed by the code: (dp_r_s ** 2 - db_r_s ** 2) ** 0.5 / db_r_s * 180 / pi - pressure_angle_deg |
| 33 | `beta_r_s` | formula | `(360 / (4 * Nr_s) + alpha_r_s) * 2` | alpha_r_s, Nr_s | high | computed by the code: (360 / (4 * Nr_s) + alpha_r_s) * 2 |
| 34 | `fw_r_s` | stress rule | b3 = FOS x |Ft_rp_small| x qe x qk / (gear_allowable_stress x module_s) on the small planet - small ring mesh; if the big and small planets together are below 2 x planet_bearing_width + planet_bearing_gap, each is raised to at least planet_bearing_width + planet_bearing_gap / 2 (the rings take the planets' widths); Ft_sp_big, Ft_rp_big, Ft_rp_small = serviceFactor x motor_peak_torque / (num_planet x pitch radius) with the Wolfrom force ratios (the code takes their absolute values: Ft_rp_small is negative); qe = 1 / contact ratio of the mesh, qk = curve fit in the tooth count of the mesh; then the planet stack (big ring + small ring + clearance_planet) is capped at planet_stack_stator_heights x stator_height: when it is longer, all five widths are scaled by (cap - clearance_planet) / (big ring + small ring), so the capped gears carry the same fraction of the torque; fw_r_s = the small width (scaled) | module, module_s, Ns, Np_b, Np_s, Nr_b, Nr_s, num_planet, pressure_angle, motor_peak_torque, gear_allowable_stress, FOS, serviceFactor, planet_bearing_width, planet_bearing_gap, planet_stack_stator_heights, stator_height, clearance_planet | high | small-ring face width from the tooth-stress rule, raised to hold the planet bearing and scaled by the planet-stack cap; the small planet's width fw_p_s is this plus clearance_planet; it uses the small module, which the CAD file does not carry |
| 35 | `dp_p_s` | formula | `module_s * Np_s` | module_s, Np_s | high | small-planet pitch diameter (small module) |
| 36 | `db_p_s` | formula | `dp_p_s * cos(pressure_angle)` | dp_p_s, pressure_angle | high | base-circle diameter |
| 37 | `alpha_p_s` | formula | `(dp_p_s ** 2 - db_p_s ** 2) ** 0.5 / db_p_s * 180 / pi - pressure_angle_deg` | pressure_angle_deg, db_p_s, dp_p_s | high | involute angle used to draw the tooth |
| 38 | `beta_p_s` | formula | `(360 / (4 * Np_s) - alpha_p_s) * 2` | alpha_p_s, Np_s | high | tooth angle used to draw the tooth |
| 39 | `fw_p_s` | formula | `fw_r_s + clearance_planet` | fw_r_s, clearance_planet | high | small-planet width: the ring width plus a clearance (a formula, not the stress rule) |
| 40 | `motor_mount_driver_nut_wrench_size` | lookup | `nuts_and_bolts_dimensions(bolt_dia=motor_mount_driver_hole_dia, bolt_type=socket_head)` → nut_width_across_flats | motor_mount_driver_hole_dia | high | standard socket-head fastener size for the chosen bolt diameter |
| 41 | `motor_mount_driver_nut_depth` | lookup | `nuts_and_bolts_dimensions(bolt_dia=motor_mount_driver_hole_dia, bolt_type=socket_head)` → nut_thickness | motor_mount_driver_hole_dia | high | standard socket-head fastener size for the chosen bolt diameter |
| 42 | `planet_pin_socket_head_dia` | lookup | `nuts_and_bolts_dimensions(bolt_dia=planet_pin_bolt_dia, bolt_type=socket_head)` → bolt_head_dia | planet_pin_bolt_dia | high | standard socket-head fastener size for the chosen bolt diameter |
| 43 | `planet_pin_nut_wrench_size` | lookup | `nuts_and_bolts_dimensions(bolt_dia=planet_pin_bolt_dia, bolt_type=socket_head)` → nut_width_across_flats | planet_pin_bolt_dia | high | standard socket-head fastener size for the chosen bolt diameter |
| 44 | `planet_pin_nut_depth` | lookup | `nuts_and_bolts_dimensions(bolt_dia=planet_pin_bolt_dia, bolt_type=socket_head)` → nut_thickness | planet_pin_bolt_dia | high | standard socket-head fastener size for the chosen bolt diameter |
| 45 | `sun_central_bolt_socket_head_dia` | lookup | `nuts_and_bolts_dimensions(bolt_dia=sun_central_bolt_dia, bolt_type=socket_head)` → bolt_head_dia | sun_central_bolt_dia | high | standard socket-head fastener size for the chosen bolt diameter |
| 46 | `rotor_hub_sun_hole_CSK_OD` | lookup | `nuts_and_bolts_dimensions(bolt_dia=rotor_hub_sun_hole_dia, bolt_type=CSK)` → bolt_head_dia | rotor_hub_sun_hole_dia | high | standard countersunk fastener size for the chosen bolt diameter |
| 47 | `rotor_hub_sun_hole_CSK_head_height` | lookup | `nuts_and_bolts_dimensions(bolt_dia=rotor_hub_sun_hole_dia, bolt_type=CSK)` → bolt_head_height | rotor_hub_sun_hole_dia | high | standard countersunk fastener size for the chosen bolt diameter |
| 48 | `sun_hub_dia` | formula | `rotor_ID - 2 * rotor_hub_thickness` | rotor_ID, rotor_hub_thickness | high | sun coupler hub, sized to the motor's output holes |
| 49 | `output_bearing_ID` | lookup | `lightest_bearing_by_id(idRequiredMM=module_s * Nr_s + 2 * module_s + 2 * small_ring_radial_width, slackMM=output_bearing_bore_slack_MM)` → getBearingIDMM | small_ring_radial_width, module_s, Nr_s, output_bearing_bore_slack_MM | high | catalogue bearing for the bore the design needs: the smallest bore that fits (bearings_discrete) when output_bearing_bore_slack_MM is null (3dp), else the lightest one with a bore up to that slack over it (metal, a thin-section bearing); this is its bore |
| 50 | `output_bearing_OD` | lookup | `lightest_bearing_by_id(idRequiredMM=module_s * Nr_s + 2 * module_s + 2 * small_ring_radial_width, slackMM=output_bearing_bore_slack_MM)` → getBearingODMM | small_ring_radial_width, module_s, Nr_s, output_bearing_bore_slack_MM | high | catalogue bearing for the bore the design needs: the smallest bore that fits (bearings_discrete) when output_bearing_bore_slack_MM is null (3dp), else the lightest one with a bore up to that slack over it (metal, a thin-section bearing); this is its outer diameter |
| 51 | `output_bearing_width` | lookup | `lightest_bearing_by_id(idRequiredMM=module_s * Nr_s + 2 * module_s + 2 * small_ring_radial_width, slackMM=output_bearing_bore_slack_MM)` → getBearingWidthMM | small_ring_radial_width, module_s, Nr_s, output_bearing_bore_slack_MM | high | catalogue bearing for the bore the design needs: the smallest bore that fits (bearings_discrete) when output_bearing_bore_slack_MM is null (3dp), else the lightest one with a bore up to that slack over it (metal, a thin-section bearing); this is its width |
| 52 | `carrier_trapezoidal_support_hole_socket_head_dia` | lookup | `nuts_and_bolts_dimensions(bolt_dia=carrier_trapezoidal_support_hole_dia, bolt_type=socket_head)` → bolt_head_dia | carrier_trapezoidal_support_hole_dia | high | standard socket-head fastener size for the chosen bolt diameter |
| 53 | `carrier_trapezoidal_support_hole_wrench_size` | lookup | `nuts_and_bolts_dimensions(bolt_dia=carrier_trapezoidal_support_hole_dia, bolt_type=socket_head)` → nut_width_across_flats | carrier_trapezoidal_support_hole_dia | high | standard socket-head fastener size for the chosen bolt diameter |
| 54 | `carrier_trapezoidal_support_nut_depth` | lookup | `nuts_and_bolts_dimensions(bolt_dia=carrier_trapezoidal_support_hole_dia, bolt_type=socket_head)` → nut_thickness | carrier_trapezoidal_support_hole_dia | high | standard socket-head fastener size for the chosen bolt diameter |
| 55 | `case_mounting_hole_allen_socket_dia` | lookup | `nuts_and_bolts_dimensions(bolt_dia=case_mounting_hole_dia, bolt_type=socket_head)` → bolt_head_dia | case_mounting_hole_dia | high | standard socket-head fastener size for the chosen bolt diameter |
| 56 | `case_mounting_wrench_size` | lookup | `nuts_and_bolts_dimensions(bolt_dia=case_mounting_hole_dia, bolt_type=socket_head)` → nut_width_across_flats | case_mounting_hole_dia | high | standard socket-head fastener size for the chosen bolt diameter |
| 57 | `case_mounting_nut_depth` | lookup | `nuts_and_bolts_dimensions(bolt_dia=case_mounting_hole_dia, bolt_type=socket_head)` → nut_thickness | case_mounting_hole_dia | high | standard socket-head fastener size for the chosen bolt diameter |
| 58 | `output_mount_nut_wrench_size` | lookup | `nuts_and_bolts_dimensions(bolt_dia=output_mount_hole_dia, bolt_type=socket_head)` → nut_width_across_flats | output_mount_hole_dia | high | standard socket-head fastener size for the chosen bolt diameter |
| 59 | `output_mount_hole_nut_depth` | lookup | `nuts_and_bolts_dimensions(bolt_dia=output_mount_hole_dia, bolt_type=socket_head)` → nut_thickness | output_mount_hole_dia | high | standard socket-head fastener size for the chosen bolt diameter |
| 60 | `actuactor_mount_nut_wrench_size` | lookup | `nuts_and_bolts_dimensions(bolt_dia=actuactor_mount_hole_dia, bolt_type=socket_head)` → nut_width_across_flats | actuactor_mount_hole_dia | high | standard socket-head fastener size for the chosen bolt diameter |
| 61 | `actuactor_mount_nut_depth` | lookup | `nuts_and_bolts_dimensions(bolt_dia=actuactor_mount_hole_dia, bolt_type=socket_head)` → nut_thickness | actuactor_mount_hole_dia | high | standard socket-head fastener size for the chosen bolt diameter |
| 62 | `case_mounting_hole_shift` | formula | `case_mounting_hole_dia / 2` | case_mounting_hole_dia | high | how far the case bolt circle sits outside the case wall: half the bolt hole, less the configured overlap |
| 63 | `fw_s_used` | formula | `bearing_step_width + sec_carrier_thickness + clearance_planet + fw_p_b + fw_p_s` | fw_p_s, fw_p_b, clearance_planet, bearing_step_width, sec_carrier_thickness | high | printed sun length: planet width plus the carrier and clearances |

## Used by the code, not written to the CAD file (36)

| # | Variable | Sub-type | Source / formula | Depends on | Confidence | Why |
|---|---|---|---|---|---|---|
| 1 | `module_s` | module | optimiser (`optimizationInrunnerWolfromPlanetaryActuator`) |  | high | the small module (small planet, small ring): searched by the optimiser loop, but not in the CAD file (which has one module; ISSUES bug 18) |
| 2 | `motor_peak_torque` | motor | motors.json → motors.<motor>.electrical → `peak_torque_Nm` |  | high | motor torque the gears are sized for (peak torque under the default rating setting); sets the face widths |
| 3 | `gear_allowable_stress` | material | config.json → Material_properties.<gear material> → `maxAllowableStressMPa` |  | high | allowable tooth stress of the gear material, chosen with the material mode (3dp: PLA, metal: steel); sets the face widths |
| 4 | `FOS` | safety factor | config.json → MIT_params → `FOS` |  | high | factor of safety in the tooth-stress rule |
| 5 | `serviceFactor` | safety factor | config.json → MIT_params → `serviceFactor` |  | high | service factor on the motor torque in the tooth-stress rule |
| 6 | `planet_bearing_gap` | clearance | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `planet_bearing_gap` |  | high | axial gap between the two planet bearings (one in each planet gear); with the bearing width it sets the smallest planet and ring widths |
| 7 | `maxGearboxDiameter` | formula | `MAX_GB_DIA_MULT_FACTOR * motor_OD` | MAX_GB_DIA_MULT_FACTOR, motor_OD | high | largest gearbox diameter the optimiser may use (gearbox_runner max_diameter): the stator's outer diameter times a factor |
| 8 | `actuator_width` | formula | `motor_case_thickness + motor_height + standard_clearance_1_5mm + sec_carrier_thickness + clearance_planet + fw_p_b + fw_p_s + clearance_planet + bearing_step_width + output_bearing_width` | output_bearing_width, bearing_step_width, clearance_planet, fw_p_s, fw_p_b, sec_carrier_thickness, standard_clearance_1_5mm, motor_case_thickness, motor_height | high | axial width without the driver mount, written to the results CSV |
| 9 | `planet_stack_stator_heights` | constraint constant | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `planet_stack_stator_heights` |  | high | width cap: the planet stack (big ring + small ring + clearance_planet) is limited to this many stator heights; read in mitStressAnalysisMinFacewidth, not written to the CAD file |
| 10 | `fw_limit_mm` | formula | `planet_stack_stator_heights * stator_height` | planet_stack_stator_heights, stator_height | high | the longest planet stack the stress rule allows: the cap in stator heights times the motor's stator height |
| 11 | `min_rotor_top_bearing_ID` | constraint constant | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `min_rotor_top_bearing_ID` |  | high | smallest bore of the rotor top bearing for this motor (one value per motor in the params file); the bearing request is the larger of this and the sun's size |
| 12 | `planetMinDistanceMM` | constraint constant | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `planetMinDistanceMM` |  | high | read by the code but not written to the CAD file |
| 13 | `sCarrierExtrusionDiaMM` | constraint constant | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `sCarrierExtrusionDiaMM` |  | high | read by the code but not written to the CAD file |
| 14 | `sCarrierExtrusionClearanceMM` | constraint constant | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `sCarrierExtrusionClearanceMM` |  | high | read by the code but not written to the CAD file |
| 15 | `GEAR_RATIO_MIN` | search bound | inwpg_params_dependent.json → inwpg_optimization_parameters → `GEAR_RATIO_MIN` |  | high | optimiser setting: limits of the search, not a part dimension |
| 16 | `GEAR_RATIO_MAX` | search bound | inwpg_params_dependent.json → inwpg_optimization_parameters → `GEAR_RATIO_MAX` |  | high | optimiser setting: limits of the search, not a part dimension |
| 17 | `GEAR_RATIO_STEP` | search bound | inwpg_params_dependent.json → inwpg_optimization_parameters → `GEAR_RATIO_STEP` |  | high | optimiser setting: limits of the search, not a part dimension |
| 18 | `MODULE_BIG_MIN` | search bound | inwpg_params_dependent.json → inwpg_optimization_parameters → `MODULE_BIG_MIN` |  | high | optimiser setting: limits of the search, not a part dimension |
| 19 | `MODULE_BIG_MAX` | search bound | inwpg_params_dependent.json → inwpg_optimization_parameters → `MODULE_BIG_MAX` |  | high | optimiser setting: limits of the search, not a part dimension |
| 20 | `MODULE_SMALL_MIN` | search bound | inwpg_params_dependent.json → inwpg_optimization_parameters → `MODULE_SMALL_MIN` |  | high | optimiser setting: limits of the search, not a part dimension |
| 21 | `MODULE_SMALL_MAX` | search bound | inwpg_params_dependent.json → inwpg_optimization_parameters → `MODULE_SMALL_MAX` |  | high | optimiser setting: limits of the search, not a part dimension |
| 22 | `NUM_PLANET_MIN` | search bound | inwpg_params_dependent.json → inwpg_optimization_parameters → `NUM_PLANET_MIN` |  | high | optimiser setting: limits of the search, not a part dimension |
| 23 | `NUM_PLANET_MAX` | search bound | inwpg_params_dependent.json → inwpg_optimization_parameters → `NUM_PLANET_MAX` |  | high | optimiser setting: limits of the search, not a part dimension |
| 24 | `NUM_TEETH_SUN_MIN` | search bound | inwpg_params_dependent.json → inwpg_optimization_parameters → `NUM_TEETH_SUN_MIN` |  | high | optimiser setting: limits of the search, not a part dimension |
| 25 | `NUM_TEETH_PLANET_BIG_MIN` | search bound | inwpg_params_dependent.json → inwpg_optimization_parameters → `NUM_TEETH_PLANET_BIG_MIN` |  | high | optimiser setting: limits of the search, not a part dimension |
| 26 | `NUM_TEETH_PLANET_SMALL_MIN` | search bound | inwpg_params_dependent.json → inwpg_optimization_parameters → `NUM_TEETH_PLANET_SMALL_MIN` |  | high | optimiser setting: limits of the search, not a part dimension |
| 27 | `MAX_GB_DIA_MULT_FACTOR` | search bound | inwpg_params_dependent.json → inwpg_optimization_parameters → `MAX_GB_DIA_MULT_FACTOR` |  | high | optimiser setting: limits of the search, not a part dimension |
| 28 | `planet_bore` | planet part | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `planet_bore` |  | high | planet hole in the mass model; null (3dp): planet_bearing_ID + standard_clearance_1_5mm = 9.5 mm as before, metal 10 (the MR105 bearings' outer diameter); planet mass, not written to the CAD file |
| 29 | `planet_bearing_mass_kg` | bearing (chosen part) | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `planet_bearing_mass_kg` |  | high | mass of one planet bearing, two per planet (3dp 1 g as before; metal: MR105 5 x 10 x 4 mm, 1.2 g) |
| 30 | `planet_min_rim_tooth_heights` | constraint constant | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `planet_min_rim_tooth_heights` |  | high | smallest rim round the bearing in each planet gear (big and small, each with its own module), in tooth heights (planetHoldsBearingConstraint); null: not checked (3dp), metal 1.2 (AGMA backup ratio) |
| 31 | `case_mounting_structure_min_height` | constraint constant | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `case_mounting_structure_min_height` |  | high | smallest height of the case mounting step in the mass model; null: not clamped (3dp, where it is positive), metal 0 (thin metal hub and secondary carrier would make it negative, plan bug 4) |
| 32 | `ringRadialWidthMMBig` | wall thickness | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `ringRadialWidthMMBig` |  | high | big ring wall: 3dp 5, the wall beyond the addendum; metal 3, the smallest wall from the pitch circle (floor of the rim rule, getRingWallMM) |
| 33 | `ringRadialWidthMMSmall` | wall thickness | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `ringRadialWidthMMSmall` |  | high | small ring wall: 3dp 4, the wall beyond the addendum; metal 3, the smallest wall from the pitch circle (floor of the rim rule, getRingWallMM) |
| 34 | `ring_min_rim_tooth_heights` | constraint constant | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `ring_min_rim_tooth_heights` |  | high | smallest rim behind the teeth of both ring gears, in tooth heights (getRingWallMM); null: the fixed walls (3dp), metal 1.2 (AGMA backup ratio) |
| 35 | `ring_fits_wall_MM` | wall thickness | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `ring_fits_wall_MM` |  | high | ring wall the max-diameter rule allows for (5 mm, the 3dp big ring's ringRadialWidthMMBig): in metal, ringFitsConstraint keeps the big ring OD within maxGearboxDiameter + 2 x this |
| 36 | `output_bearing_bore_slack_MM` | constraint constant | inwpg_params_dependent.json → inwpg_3DP_design_parameters → `output_bearing_bore_slack_MM` |  | high | how far over the required bore the output bearing may be (outputBearing): null, the smallest bore that fits (3dp, bearings_discrete); metal 11 mm, the lightest catalogue bearing in that range (lightest_bearing_by_id: RI100 gets the thin 76.2 x 88.9 x 6.35 mm) |

## Config blocks INWPG_DEPENDENT doesn't read

