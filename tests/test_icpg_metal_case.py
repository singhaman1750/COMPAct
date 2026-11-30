"""ICPG metal motor case (ISSUES.md, "Metal: realistic values"). M2: the radial gap from the spinning
outer rotor to the case wall is 2 mm instead of the 3D-printed 3 mm (a machined case bore is concentric
with the stator mount). M4: the case wall, its bottom plate and the ring's lid flange 3 -> 2 mm, one value
(machined aluminium). Only the code's case size and mass change; metal writes no CAD files. 3D-printed
mode keeps its values (the golden baselines check that bit for bit).
"""
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

import gearbox_runner  # noqa: E402

# ICPG golden designs: Ns, Np_b, Np_s, Nr, module big, module small, planets.
DESIGNS = {"RO100": (18, 49, 29, 96, 0.6, 0.6, 3),     # 10:1 (3dp and metal golden)
           "RO80": (21, 43, 29, 93, 0.5, 0.5, 3)}      # 8:1 (3dp golden)


def build(material, motor="RO100", design=None):
    actuator, _ = gearbox_runner.build("icpg", motor, material)
    gb = actuator.internalcompoundPlanetaryGearbox
    Ns, Np_b, Np_s, Nr, m_b, m_s, n = design or DESIGNS[motor]
    gb.setNs(Ns), gb.setNpBig(Np_b), gb.setNpSmall(Np_s), gb.setNr(Nr)
    gb.setModuleBig(m_b), gb.setModuleSmall(m_s), gb.setNumPlanet(n)
    actuator.updateFacewidth()
    actuator.getMassKG_3DP()
    return actuator


@pytest.mark.parametrize("material, gap_mm", [("3dp", 3), ("metal", 2)])
def test_rotor_to_case_gap_per_material(material, gap_mm):
    assert build(material).clearance_rotor_and_case == gap_mm


def test_smaller_gap_is_lighter():
    a = build("metal")
    small = a.getMassKG_3DP()
    a.design_params["clearance_rotor_and_case"] = 3
    assert a.getMassKG_3DP() > small
    assert a.actuator_width == build("metal").actuator_width          # radial only


@pytest.mark.parametrize("material, wall_mm", [("3dp", 3), ("metal", 2)])
def test_case_wall_per_material(material, wall_mm):
    assert build(material).Motor_case_thickness == wall_mm


def test_thinner_case_is_lighter_not_narrower():
    a = build("metal")
    case, width = a.motor_casing_mass_kg, a.actuator_width
    a.design_params["Motor_case_thickness"] = 3
    a.getMassKG_3DP()
    assert a.motor_casing_mass_kg > case and a.actuator_width == width
