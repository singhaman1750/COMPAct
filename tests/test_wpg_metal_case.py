"""WPG metal motor case (ISSUES.md, "Metal: realistic values", M4): case wall 2.5 -> 2 mm and base
plate 4 -> 2.5 mm (machined aluminium); the case mounting surface stays 4 mm.
3D-printed mode keeps 2.5 / 4 / 4 mm (the golden baselines check that bit for bit).
"""
import pytest

from wpg_metal_design import build


@pytest.mark.parametrize("material, wall, base_plate, mounting_surface", [("3dp", 2.5, 4, 4), ("metal", 2, 2.5, 4)])
def test_case_thicknesses_per_material(material, wall, base_plate, mounting_surface):
    a = build(material)
    assert (a.Motor_case_thickness, a.base_plate_thickness, a.case_mounting_surface_height) \
        == (wall, base_plate, mounting_surface)
    assert a.motor_case_OD_base == pytest.approx(a.Motor_case_ID + 2 * wall)


def test_metal_case_is_smaller_narrower_and_lighter():
    # before M4 (2.5 mm wall, 4 mm base plate): case 96.1 mm, 67.49 mm wide, 1132 g
    a = build("metal")
    assert a.getMassKG_3DP() * 1000 == pytest.approx(1058.6, abs=1)   # with M4b's 2 mm housing wall
    a.setVariables()
    assert a.motor_case_OD_base == pytest.approx(96.1 - 2 * 0.5)
    assert a.actuator_width == pytest.approx(67.49 - 1.5, abs=0.01)
