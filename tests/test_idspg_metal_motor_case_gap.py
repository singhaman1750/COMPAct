"""IDSPG metal motor case (ISSUES.md, "Metal: realistic values", M2): the radial gap between the spinning
rotor and the case wall is 2 mm instead of 3 (clearance_rotor_and_case; 3dp keeps 3 = the old 4 x 1.5 on the
diameter). It sets the case bore and the OD of the case, the plate over the motor and the stage-2 flange.
With it comes a check that the stage-2 ring with its wall stays inside the case OD (plan B5): the
max-diameter rule only keeps it inside because 5 mm ring wall and 3.5 mm case wall + 3 mm gap match.
"""
import pytest

from test_idspg_metal_planet_bearing import build


@pytest.mark.parametrize("material, gap, case_od", [("3dp", 3, 126.5), ("metal", 2, None)])
def test_case_bore_and_od_follow_the_gap(material, gap, case_od):
    a = build(material)
    assert a.clearance_rotor_and_case == gap
    assert a.getCaseODMM() == a.Rotor_OD + 2 * a.motor_casing_thickness + 2 * gap
    if case_od is not None:
        assert a.getCaseODMM() == case_od


def test_a_smaller_gap_makes_the_case_lighter():
    a = build("metal")
    before = a.motor_casing_mass_stg1
    a.clearance_rotor_and_case = 3
    a.getMassKG_3DP()
    assert a.motor_casing_mass_stg1 > before


@pytest.mark.parametrize("material", ["3dp", "metal"])
def test_stage2_ring_must_fit_inside_the_case(material):
    a = build(material)
    s2 = a.internaldoubleStagePlanetaryGearbox.Stage2
    assert a.ringFitsConstraint(2)
    wall = 5 if material == "3dp" else 3.95                        # the stage-2 wall at module 1.0 (M7)
    s2.setModule(1.0)
    s2.setNs(20), s2.setNp(int((a.getCaseODMM() - 2 * wall - 20) // 2) + 1)    # ring PCD just past the limit
    s2.Nr = s2.Ns + 2 * s2.Np
    assert s2.Nr * s2.module + 2 * wall > a.getCaseODMM()
    assert not a.ringFitsConstraint(2)
