"""DSPG metal motor case (ISSUES.md, "Metal: realistic values", M4), as in SSPG: wall 2.5 -> 2 mm and
base plate 4 -> 2.5 mm, machined aluminium; the case mounting surface stays 4 mm. 3D-printed mode keeps
2.5 / 4 mm (the golden baselines check that bit for bit)."""
import pytest

from dspg_metal_design import build


@pytest.mark.parametrize("material, wall, base", [("3dp", 2.5, 4), ("metal", 2, 2.5)])
def test_case(material, wall, base):
    a = build(material)
    assert (a.Motor_case_thickness, a.base_plate_thickness, a.case_mounting_surface_height) == (wall, base, 4)
    assert a.motor_case_OD_base == pytest.approx(a.Motor_case_ID + 2 * wall)


def test_metal_case_is_smaller_and_narrower_than_with_the_old_walls():
    a = build("metal")
    old = build("metal")
    old.design_params.update(Motor_case_thickness=2.5, base_plate_thickness=4)
    old.setVariables(), old.updateFacewidth(), old.getMassKG_3DP()
    assert old.Motor_case_OD_max - a.Motor_case_OD_max == pytest.approx(1)
    assert old.actuator_width - a.actuator_width == pytest.approx(1.5)
    assert old.getMassKG_3DP() > a.getMassKG_3DP()
