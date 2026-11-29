"""DSPG metal motor-to-case gap (ISSUES.md, "Metal: realistic values", M2), as in SSPG: 5 -> 2 mm. A
machined case bore is concentric with the motor mount; the motor's wires leave from its base. 3D-printed
mode keeps 5 mm (the golden baselines check that bit for bit)."""
import pytest

from dspg_metal_design import build


@pytest.mark.parametrize("material, gap", [("3dp", 5), ("metal", 2)])
def test_gap(material, gap):
    a = build(material)
    assert a.clearance_motor_and_case_min == gap
    assert a.Motor_case_ID == pytest.approx(a.motorDiaMM + 2 * gap)   # the ring sits inside the motor


def test_metal_case_is_6_mm_smaller_than_with_the_old_gap():
    a = build("metal")
    old = build("metal")
    old.design_params["clearance_motor_and_case_min"] = 5
    old.setVariables(), old.updateFacewidth(), old.getMassKG_3DP()
    assert old.Motor_case_OD_max - a.Motor_case_OD_max == pytest.approx(6)
    assert old.getMassKG_3DP() > a.getMassKG_3DP()
