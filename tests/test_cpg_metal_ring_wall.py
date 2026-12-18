"""CPG metal ring wall (ISSUES.md, "Metal: realistic values", M7): from the pitch circle, at least
3 mm and at least the dedendum (1.25 x module) plus a rim of 1.2 tooth heights (2.25 x module)
behind the teeth, as in SSPG. No module is rejected; a large module gets a thicker ring. 3D-printed
mode keeps the fixed 5 mm wall (the golden baselines check that bit for bit).
"""
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

import gearbox_runner  # noqa: E402

# The CPG metal golden design (U8_Lite, 10:1): Ns, Np_b, Np_s, Nr, module, planets.
DESIGN = (21, 58, 35, 114, 0.5, 3)


def build(material, module_s=None):
    actuator, _ = gearbox_runner.build("cpg", "U8_Lite", material)
    gb = actuator.compoundPlanetaryGearbox
    Ns, Np_b, Np_s, Nr, module, n = DESIGN
    gb.setNs(Ns), gb.setNpBig(Np_b), gb.setNpSmall(Np_s), gb.setNr(Nr)
    gb.setModuleBig(module), gb.setModuleSmall(module_s or module), gb.setNumPlanet(n)
    actuator.updateFacewidth()
    actuator.setVariables()
    actuator.getMassKG_3DP()
    return actuator


@pytest.mark.parametrize("module_s, wall_mm", [(0.5, 3), (0.7, 3), (0.8, 3.16), (1.0, 3.95), (1.2, 4.74)])
def test_metal_ring_wall_follows_the_small_module(module_s, wall_mm):
    gb = build("metal").compoundPlanetaryGearbox
    gb.setModuleSmall(module_s)
    assert gb.getRingWallMM() == pytest.approx(wall_mm)
    assert gb.getOuterRadiusRingM() * 1000 == pytest.approx(gb.Nr * module_s / 2 + wall_mm)


@pytest.mark.parametrize("module_s", [0.5, 1.2])
def test_3dp_ring_wall_stays_5mm(module_s):
    gb = build("3dp").compoundPlanetaryGearbox
    gb.setModuleSmall(module_s)
    assert gb.ring_min_rim_tooth_heights is None and gb.getRingWallMM() == 5


def test_cad_ring_still_reaches_the_output_bearing():
    # ring 57 mm + 2 x 3 mm < the 65 mm output bearing: the CAD grows the ring to the bearing
    # (bearing OD + 2 x 1.5 mm), the mass model keeps the 3 mm wall (ISSUES.md bug 17)
    a = build("metal")
    assert a.ring_radial_thickness == pytest.approx((65 + 2 * 1.5 - 57) / 2)


def test_metal_ring_is_lighter():
    # 717 g with the 5 mm ring (before M7)
    assert build("metal").getMassKG_3DP() * 1000 == pytest.approx(701.2, abs=1)
