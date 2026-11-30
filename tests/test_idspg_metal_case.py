"""IDSPG metal motor case (ISSUES.md, "Metal: realistic values", M4a): the case wall round the rotor
(motor_casing_thickness) is 2 mm instead of 3.5 (machined aluminium). It also sets the OD of the plate
over the motor and of the stage-2 flange. 3dp keeps 3.5 mm.
"""
import pytest

from test_idspg_metal_planet_bearing import build


@pytest.mark.parametrize("material, wall, case_od", [("3dp", 3.5, 126.5), ("metal", 2, 121.5)])
def test_case_wall_and_od(material, wall, case_od):
    a = build(material)
    assert a.motor_casing_thickness == wall
    assert a.getCaseODMM() == case_od
