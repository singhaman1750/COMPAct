"""WPG metal planets (ISSUES.md, "Metal: realistic values", M1): the two 8 x 12 x 3.5 mm bearings stay
(one in each planet gear; about 1 g each, as the mass model already counts), the planet hole is their
12 mm outer diameter, and a rim check makes sure both planet gears can hold them (as in CPG).
3D-printed mode keeps the 10 mm hole and no rim check (the golden baselines check that bit for bit).
"""
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

import gearbox_runner  # noqa: E402

# The WPG metal golden design (U8_Lite, 20:1): Ns, Np_b, Np_s, module_b, module_s, planets
DESIGN = (56, 48, 36, 0.5, 0.5, 4)


def build(material, design=DESIGN):
    actuator, _ = gearbox_runner.build("wpg", "U8_Lite", material)
    gb = actuator.wolfromPlanetaryGearbox
    Ns, Np_b, Np_s, m_b, m_s, n = design
    gb.setNs(Ns), gb.setNpBig(Np_b), gb.setNpSmall(Np_s)
    gb.setNrBig(Ns + 2 * Np_b), gb.setNrSmall(Ns + Np_b + Np_s)
    gb.setModuleBig(m_b), gb.setModuleSmall(m_s), gb.setNumPlanet(n)
    actuator.setVariables()        # as the optimiser's fresh actuator: CAD values before the widths
    actuator.updateFacewidth()
    actuator.getMassKG_3DP()
    return actuator


@pytest.mark.parametrize("material, planet_hole_mm", [("3dp", 10), ("metal", 12)])
def test_planet_hole_and_bearings(material, planet_hole_mm):
    a = build(material)
    assert a.planet_bore == planet_hole_mm
    assert a.planet_bearing_combined_mass == pytest.approx(4 * 2 * 0.001)   # two ~1 g bearings per planet
    gb = a.wolfromPlanetaryGearbox
    # the two planet gears hold both bearings and the 1 mm gap; each at least one bearing
    assert gb.fwPlanetBigMM + gb.fwPlanetSmallMM >= 2 * 3.5 + 1 and min(gb.fwPlanetBigMM, gb.fwPlanetSmallMM) >= 3.5


def test_metal_golden_mass():
    # 1238 g before M1 (the same gear set: 48 and 36 teeth hold the bearing; the 12 mm holes take 9 g)
    assert build("metal").getMassKG_3DP() * 1000 == pytest.approx(1228.6, abs=1)


@pytest.mark.parametrize("Np_b, Np_s, holds", [(48, 36, True), (48, 32, True), (48, 31, False), (31, 48, False)])
def test_metal_planet_gears_must_hold_their_bearings(Np_b, Np_s, holds):
    # root circle module x (Np - 2.5) >= 12 mm bearing + 2 x 1.2 x 2.25 x module rim: Np >= 31.9 at module 0.5
    gb = build("metal").wolfromPlanetaryGearbox
    gb.setNpBig(Np_b), gb.setNpSmall(Np_s)
    assert gb.planetHoldsBearingConstraint() is holds


def test_rim_uses_each_gears_own_module():
    gb = build("metal").wolfromPlanetaryGearbox
    gb.setNpBig(48), gb.setNpSmall(31), gb.setModuleSmall(0.6)   # 31 teeth: too small at 0.5, enough at 0.6
    assert gb.planetHoldsBearingConstraint()


def test_3dp_planet_rim_is_not_checked():
    gb = build("3dp").wolfromPlanetaryGearbox
    gb.setNpSmall(20)   # far too small for its bearing, but 3dp has no rim check
    assert gb.planet_min_rim_tooth_heights is None and gb.planetHoldsBearingConstraint()
