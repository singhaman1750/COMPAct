"""CPG metal motor case (ISSUES.md, "Metal: realistic values", M4): case wall 2.5 -> 2 mm and base
plate 4 -> 2.5 mm (machined aluminium); the case mounting surface stays 4 mm.
3D-printed mode keeps 2.5 / 4 / 4 mm (the golden baselines check that bit for bit).
"""
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

import gearbox_runner  # noqa: E402

# The CPG metal golden design (U8_Lite, 10:1): Ns, Np_b, Np_s, Nr, module, planets.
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


@pytest.mark.parametrize("material, wall, base_plate, mounting_surface", [("3dp", 2.5, 4, 4), ("metal", 2, 2.5, 4)])
def test_case_thicknesses_per_material(material, wall, base_plate, mounting_surface):
    a = build(material)
    assert (a.Motor_case_thickness, a.base_plate_thickness, a.case_mounting_surface_height) \
        == (wall, base_plate, mounting_surface)
    assert a.motor_case_OD_base == pytest.approx(a.Motor_case_ID + 2 * wall)


def test_metal_case_is_smaller_narrower_and_lighter():
    # before M4 (2.5 mm wall, 4 mm base plate): case 96.1 mm, 61.55 mm wide, 762 g
    a = build("metal")
    assert a.motor_case_OD_base == pytest.approx(96.1 - 2 * 0.5)
    assert a.actuator_width == pytest.approx(61.55 - 1.5)
    assert a.getMassKG_3DP() * 1000 == pytest.approx(716.7 - 15.5, abs=1)   # M7: 3 mm ring wall
