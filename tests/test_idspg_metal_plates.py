"""IDSPG metal plates (ISSUES.md, "Metal: realistic values", M3): both secondary carriers and the
stage-1 sun hub are 3 mm (machined aluminium) instead of 5 / 5 / 4 mm; the bearing retainers stay 2 mm.
The stage-1 hub sets the case height and the stage-1 width; the stage-2 secondary carrier also shortens
the stage-2 sun (fw_s2_used) and the stage-2 width. 3dp keeps 5 / 5 / 4 mm.
"""
import pytest

from test_idspg_metal_planet_bearing import build


@pytest.mark.parametrize("material, sec1, sec2, hub", [("3dp", 5, 5, 4), ("metal", 3, 3, 3)])
def test_plate_thicknesses(material, sec1, sec2, hub):
    a = build(material)
    assert (a.sec_carrier_thickness1, a.sec_carrier_thickness2, a.sun_coupler_hub_thickness1) == (sec1, sec2, hub)
    assert a.bearing_retainer_thickness == 2


def test_metal_plates_make_the_actuator_narrower_by_3_mm():
    a = build("metal")
    width = a.actuator_width
    a.design_params = {**a.design_params, "sec_carrier_thickness1": 5, "sec_carrier_thickness2": 5,
                       "sun_coupler_hub_thickness1": 4}
    a.setVariables()
    assert a.actuator_width == pytest.approx(width + 3)      # hub +1 (stage 1), sec. carrier 2 +2 (stage 2)


@pytest.mark.parametrize("material, top, flange", [("3dp", 5, 4), ("metal", 3, 4)])
def test_plate_over_the_motor_and_stage2_flange(material, top, flange):
    """X1: the plate over the motor (stator bore to case OD; holds the stator and stage 1) is 3 mm in metal.
    The stage-2 ring flange stays 4 mm (the stator's 2 mm locating step sits under it: 3 mm is too thin)."""
    a = build(material)
    assert (a.a1_ring_gear_thickness_mounting_casing, a.a2_ring_gear_thickness_mounting_casing) == (top, flange)
    if material == "metal":
        assert a.a1_ring_gear_relation > 0                 # stage 1 still sits below the plate


def test_metal_top_plate_makes_the_actuator_narrower_by_2_mm():
    a = build("metal")
    width = a.actuator_width
    a.design_params = {**a.design_params, "a1_ring_gear_thickness_mounting_casing": 5}
    a.setVariables()
    assert a.actuator_width == pytest.approx(width + 2)
