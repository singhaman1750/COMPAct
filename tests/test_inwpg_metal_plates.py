"""INWPG metal plates (docs/metal_inwpg_mass.md, M3 and M3b), both variants: secondary carrier 6 -> 3 mm,
sun hub 5 -> 3 mm, carrier 7 -> 4 mm. With the thinner plates the dependent variant's case mounting step
(the mass model's case_mounting_structure_height) would go negative (-2.25 mm on RI100), so metal clamps it at
case_mounting_structure_min_height (0). 3D-printed mode keeps its plates and the unclamped (positive) step.
"""
import pytest

from test_inwpg_metal_planet_bearing import TYPES, build


@pytest.mark.parametrize("gb", TYPES)
@pytest.mark.parametrize("material, sec, hub, carrier", [("3dp", 6, 5, 7), ("metal", 3, 3, 4)])
def test_plate_thicknesses(gb, material, sec, hub, carrier):
    a = build(gb, material)
    assert (a.sec_carrier_thickness, a.sun_coupler_hub_thickness, a.carrier_thickness) == (sec, hub, carrier)


@pytest.mark.parametrize("material, height", [("3dp", 2.75), ("metal", 0.0)])
def test_dependent_case_mounting_step_is_never_negative(material, height):
    import sys
    a = build("inwpg_dependent", material)
    code, seen = type(a).getMassKG_3DP.__code__, {}

    def prof(frame, event, arg):
        if event == "return" and frame.f_code is code:
            seen.update(frame.f_locals)
    sys.setprofile(prof)
    try:
        a.getMassKG_3DP()
    finally:
        sys.setprofile(None)
    assert seen["case_mounting_structure_height"] == pytest.approx(height)
