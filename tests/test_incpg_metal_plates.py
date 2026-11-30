"""INCPG metal plates and case (ISSUES.md, "Metal: realistic values"), both variants. M3: the secondary
carrier (machined aluminium) 6 -> 3 mm; the aluminium sun hub 5 -> 4 mm (the rotor hub's M4 screws thread
into it). M4: the motor case wall (motor_case_thickness) 4 / 3.5 -> 2 mm and the base plate (new key
base_plate_thickness) -> 2.5 mm; the case-mounting plate (new key case_mounting_plate_thickness) keeps its
3dp 4 / 3.5 mm. X2: the gearbox casing round the big planets 5 -> 2 mm. 3D-printed mode keeps its values (the golden baselines check that bit for bit)."""
import pytest

from test_incpg_metal_planet_bearing import TYPES, build


@pytest.mark.parametrize("gb", TYPES)
@pytest.mark.parametrize("material, sec_carrier, hub", [("3dp", 6, 5), ("metal", 3, 4)])
def test_secondary_carrier_and_sun_hub(gb, material, sec_carrier, hub):
    a = build(gb, material)
    assert (a.sec_carrier_thickness, a.sun_coupler_hub_thickness) == (sec_carrier, hub)


@pytest.mark.parametrize("gb", TYPES)
def test_thinner_secondary_carrier_is_lighter_and_narrower(gb):
    a = build(gb, "metal")
    thin, width = a.getMassKG_3DP(), a.actuator_width
    a.design_params["sec_carrier_thickness"] = 6.0
    a.setVariables()
    a.updateFacewidth()
    assert a.getMassKG_3DP() > thin and a.actuator_width == pytest.approx(width + 3)


@pytest.mark.parametrize("gb, plate_3dp", [("incpg_dependent", 4.0), ("incpg_independent", 3.5)])
@pytest.mark.parametrize("material", ["3dp", "metal"])
def test_case_wall_base_plate_and_mounting_plate(gb, plate_3dp, material):
    # M4: the case wall 2 mm and the base plate 2.5 mm in metal; the case-mounting plate keeps its 3dp value
    a = build(gb, material)
    wall, base = (plate_3dp, plate_3dp) if material == "3dp" else (2.0, 2.5)
    assert (a.motor_case_thickness, a.base_plate_thickness, a.case_mounting_plate_thickness) == (wall, base, plate_3dp)


@pytest.mark.parametrize("gb", TYPES)
def test_thinner_case_and_base_plate_are_lighter_and_narrower(gb):
    a = build(gb, "metal")
    thin, width = a.getMassKG_3DP(), a.actuator_width
    a.design_params["motor_case_thickness"] = a.design_params["base_plate_thickness"] = 4.0
    a.setVariables()
    a.updateFacewidth()
    assert a.getMassKG_3DP() - thin > 0.05 and a.actuator_width == pytest.approx(width + 1.5)


@pytest.mark.parametrize("gb", TYPES)
@pytest.mark.parametrize("material, casing", [("3dp", 5), ("metal", 2)])
def test_gearbox_casing_wall(gb, material, casing):
    # X2: the casing round the big planets (ring_gearbox_casing_thickness) 5 -> 2 mm in metal, as WPG's 4 -> 2
    assert build(gb, material).ring_gearbox_casing_thickness == casing
