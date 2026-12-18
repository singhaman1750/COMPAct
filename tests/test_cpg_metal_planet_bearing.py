"""CPG metal planets (ISSUES.md, "Metal: realistic values", M1): the two 8 x 12 x 3.5 mm bearings stay
(one in each planet gear; about 1 g each, as the mass model already counts), the planet hole is their
12 mm outer diameter, and a rim check makes sure both planet gears can hold them.
3D-printed mode keeps the 10 mm hole and no rim check (the golden baselines check that bit for bit).
"""
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

import gearbox_runner  # noqa: E402

# The CPG metal golden design (U8_Lite, 10:1): Ns, Np_b, Np_s, Nr, module, planets
DESIGN = (21, 58, 35, 114, 0.5, 3)


def build(material, design=DESIGN):
    actuator, _ = gearbox_runner.build("cpg", "U8_Lite", material)
    gb = actuator.compoundPlanetaryGearbox
    Ns, Np_b, Np_s, Nr, module, n = design
    gb.setNs(Ns), gb.setNpBig(Np_b), gb.setNpSmall(Np_s), gb.setNr(Nr)
    gb.setModuleBig(module), gb.setModuleSmall(module), gb.setNumPlanet(n)
    actuator.updateFacewidth()
    actuator.setVariables()
    actuator.getMassKG_3DP()
    return actuator


@pytest.mark.parametrize("material, planet_hole_mm", [("3dp", 10), ("metal", 12)])
def test_planet_hole_and_bearings(material, planet_hole_mm):
    a = build(material)
    assert a.planet_bore == planet_hole_mm
    assert a.planet_bearing_combined_mass == pytest.approx(3 * 2 * 0.001)   # two ~1 g bearings per planet
    assert a.fw_p_b >= 3.5 + 0.5 and a.fw_r >= 3.5 + 0.5                    # one bearing + half the gap per gear


def test_metal_golden_mass():
    # 802 g before M1 (21/54/30/105: the 30-tooth small planet can't hold a 12 mm bearing with a rim);
    # 811 g after M1, 788 g with the 2 mm motor-to-case gap (M2), 762 g with thinner plates (M3),
    # 717 g with the thinner case (M4), 701 g with the 3 mm ring wall (M7)
    assert build("metal").getMassKG_3DP() * 1000 == pytest.approx(701.2, abs=1)


@pytest.mark.parametrize("Np_b, Np_s, holds", [(58, 35, True), (58, 32, True), (58, 31, False), (31, 58, False)])
def test_metal_planet_gears_must_hold_their_bearings(Np_b, Np_s, holds):
    # root circle module x (Np - 2.5) >= 12 mm bearing + 2 x 1.2 x 2.25 x module rim: Np >= 31.9 at module 0.5
    gb = build("metal").compoundPlanetaryGearbox
    gb.setNpBig(Np_b), gb.setNpSmall(Np_s)
    assert gb.planetHoldsBearingConstraint() is holds


def test_rim_uses_each_gears_own_module():
    gb = build("metal").compoundPlanetaryGearbox
    gb.setNpBig(58), gb.setNpSmall(31), gb.setModuleSmall(0.6)   # 31 teeth: too small at 0.5, enough at 0.6
    assert gb.planetHoldsBearingConstraint()


def test_3dp_planet_rim_is_not_checked():
    gb = build("3dp").compoundPlanetaryGearbox
    gb.setNpSmall(20)   # far too small for its bearing, but 3dp has no rim check
    assert gb.planet_min_rim_tooth_heights is None and gb.planetHoldsBearingConstraint()
