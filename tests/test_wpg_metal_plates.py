"""WPG metal plates (ISSUES.md, "Metal: realistic values", M3): secondary carrier 5 -> 3 mm
(aluminium) and sun hub 4 -> 3 mm (steel, part of the sun); the output bearing retainer stays 2 mm.
3D-printed mode keeps 5 / 4 / 2 mm (the golden baselines check that bit for bit).
"""
import pytest

from wpg_metal_design import build


@pytest.mark.parametrize("material, sec_carrier, sun_hub, retainer", [("3dp", 5, 4, 2), ("metal", 3, 3, 2)])
def test_plate_thicknesses_per_material(material, sec_carrier, sun_hub, retainer):
    a = build(material)
    a.setVariables()
    assert (a.sec_carrier_thickness, a.sun_coupler_hub_thickness, a.bearing_retainer_thickness) \
        == (sec_carrier, sun_hub, retainer)
    # the housing step: secondary carrier + clearance_planet + sun hub - mounting surface
    assert a.case_dist == pytest.approx(sec_carrier + a.clearance_planet + sun_hub - a.case_mounting_surface_height)
    # the sun runs past both planet gears and through the secondary carrier
    assert a.fw_s_used == pytest.approx(a.fw_p_s + a.fw_p_b + a.clearance_planet + sec_carrier
                                        + a.standard_clearance_1_5mm)


def test_metal_actuator_is_narrower_by_the_plates():
    # before M3 (5 mm carrier, 4 mm hub): case_dist 6.5 mm, 72.49 mm wide, 1211 g
    a = build("metal")
    assert a.getMassKG_3DP() * 1000 == pytest.approx(1087.7, abs=1)   # with M3b's 4 mm carrier and M4's case
    a.setVariables()
    assert a.case_dist == pytest.approx(3.5)
    assert a.actuator_width == pytest.approx(72.49 - (5 - 3) - (4 - 3) - 2 - 1.5, abs=0.01)   # M3b's carrier 2 mm, M4's base plate 1.5 mm
