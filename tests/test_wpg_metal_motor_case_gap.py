"""WPG metal motor-to-case gap (ISSUES.md, "Metal: realistic values", M2): 2 mm instead of the 3D
printed 5 mm, since a machined case bore is concentric with the motor mount. Only the code's case
sizes and masses change; metal writes no CAD files.
"""
import pytest

from wpg_metal_design import build


@pytest.mark.parametrize("material, gap_mm", [("3dp", 5), ("metal", 2)])
def test_motor_case_gap_per_material(material, gap_mm):
    a = build(material)
    assert a.clearance_motor_and_case_min == a.clearance_motor_and_case == gap_mm
    # the case is sized from the largest gearbox allowed: motor diameter + 2 x gap
    assert a.Motor_case_ID == pytest.approx(a.motorDiaMM + 2 * gap_mm)


def test_metal_case_is_smaller_by_twice_the_gap_change():
    # 5 mm before M2: case 102.1 mm, mounting ears 111.6 mm
    a = build("metal")
    # (the case wall is 0.5 mm thinner since M4)
    assert a.motor_case_OD_base == pytest.approx(102.1 - 2 * 3 - 2 * 0.5)
    assert a.Motor_case_OD_max == pytest.approx(111.6 - 2 * 3 - 2 * 0.5)
    assert a.getMassKG_3DP() * 1000 == pytest.approx(1058.6, abs=1)   # 1229 g before M2; 1059 g after M4b
