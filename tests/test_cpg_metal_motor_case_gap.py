"""CPG metal motor-to-case gap (ISSUES.md, "Metal: realistic values", M2): 2 mm instead of the 3D
printed 5 mm, since a machined case bore is concentric with the motor mount. Only the code's case
sizes and masses change; metal writes no CAD files.
"""
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

import gearbox_runner  # noqa: E402

# The CPG metal golden design (U8_Lite, 10:1): Ns, Np_b, Np_s, Nr, module, planets. Its big planets
# reach 68.5 mm across, less than the motor (87.1 mm), so the gap is the minimum.
DESIGN = (21, 58, 35, 114, 0.5, 3)


def build(material):
    actuator, _ = gearbox_runner.build("cpg", "U8_Lite", material)
    gb = actuator.compoundPlanetaryGearbox
    Ns, Np_b, Np_s, Nr, module, n = DESIGN
    gb.setNs(Ns), gb.setNpBig(Np_b), gb.setNpSmall(Np_s), gb.setNr(Nr)
    gb.setModuleBig(module), gb.setModuleSmall(module), gb.setNumPlanet(n)
    actuator.updateFacewidth()
    actuator.setVariables()
    actuator.getMassKG_3DP()
    return actuator


@pytest.mark.parametrize("material, gap_mm", [("3dp", 5), ("metal", 2)])
def test_motor_case_gap_per_material(material, gap_mm):
    a = build(material)
    assert a.clearance_motor_and_case_min == gap_mm
    assert a.clearance_motor_and_case == gap_mm   # big planets smaller than the motor
    assert a.Motor_case_ID == pytest.approx(a.motor_OD + 2 * gap_mm)


def test_metal_case_is_smaller_by_twice_the_gap_change():
    # 5 mm before M2: case 102.1 mm, mounting ears 111.6 mm (the case wall is 0.5 mm thinner since M4)
    a = build("metal")
    assert a.motor_case_OD_base == pytest.approx(102.1 - 2 * 3 - 2 * 0.5)
    assert a.Motor_case_OD_max == pytest.approx(111.6 - 2 * 3 - 2 * 0.5)
