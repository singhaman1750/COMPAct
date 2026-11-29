"""WPG metal planet carrier (ISSUES.md, "Metal: realistic values", M3b): the carrier plate is
6 -> 4 mm (machined aluminium). It sets the carrier mass, the small ring's wall round the carrier
and the actuator width. 3D-printed mode keeps 6 mm (the golden baselines check that bit for bit).
"""
import pytest

from wpg_metal_design import build


@pytest.mark.parametrize("material, carrier_mm", [("3dp", 6), ("metal", 4)])
def test_carrier_thickness_per_material(material, carrier_mm):
    a = build(material)
    a.setVariables()
    assert a.carrier_thickness == carrier_mm
    # the big ring to output bearing distance runs past the small planet and the carrier
    assert a.gear_casing_big_ring_to_bearing_dist == pytest.approx(
        a.fw_p_s + a.clearance_planet + carrier_mm + a.carrier_small_ring_inner_bearing_height - a.bearing_height)


def test_metal_actuator_is_narrower_by_the_carrier():
    # before M3b (6 mm carrier): 69.49 mm wide, 1160 g
    a = build("metal")
    assert a.getMassKG_3DP() * 1000 == pytest.approx(1058.6, abs=1)   # with M4's case and M4b's housing
    a.setVariables()
    assert a.actuator_width == pytest.approx(69.49 - 2 - 1.5, abs=0.01)   # M4's base plate takes 1.5 mm more
