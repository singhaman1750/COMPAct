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


def test_metal_base_plate_is_2_5_mm_with_a_boss_round_the_bottom_bearing():
    import math
    a = build("metal")
    assert a.case_base_plate_thickness == 2.5
    full = a.motor_casing_mass_stg1
    a.case_base_plate_thickness = None                    # the 3dp full-height disc (5.5 mm)
    a.getMassKG_3DP()
    case_od, boss_od, height = a.getCaseODMM(), a.a1_sun_bottom_casing_bearing_OD + 6 * 1.5, 4 + 1.5
    assert boss_od == 36
    saved = math.pi / 4 * (case_od ** 2 - boss_od ** 2) * (height - 2.5) * 1e-9 * 2700
    assert a.motor_casing_mass_stg1 - full == pytest.approx(saved, rel=1e-9)


def test_3dp_base_plate_is_the_full_disc():
    assert build("3dp").case_base_plate_thickness is None
