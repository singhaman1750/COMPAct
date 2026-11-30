"""INCPG metal planets (ISSUES.md, "Metal: realistic values", M1, option C as in CPG): the two
8 x 12 x 3.5 mm bearings (MR128) stay, one in each planet gear (about 1 g each, as the mass model already
counts); the planet hole is their 12 mm outer diameter (`planet_bore`), a rim check makes sure both planet
gears can hold them, and each planet gear is at least one bearing + half the gap wide (4 mm).
3D-printed mode keeps the 9.5 mm hole, no rim check and today's width floor (the golden baselines check
that bit for bit).
"""
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

import gearbox_runner  # noqa: E402

TYPES = ("incpg_dependent", "incpg_independent")
# The 3dp-era metal golden design (RI100, 10:1): Ns, Np_b, Np_s, Nr, module, planets
OLD_GOLDEN = (21, 54, 30, 105, 0.6, 3)
# The metal golden designs now (RI100, 10:1) and their masses in grams
GOLDEN = {"incpg_dependent": ((18, 54, 36, 108, 0.6, 3), 1182.5),
          "incpg_independent": ((21, 63, 42, 126, 0.6, 3), 1441.9)}


def build(gb_type, material, design=OLD_GOLDEN):
    actuator, _ = gearbox_runner.build(gb_type, "RI100", material)
    gb = actuator.inrunnerCompoundPlanetaryGearbox
    Ns, Np_b, Np_s, Nr, module, n = design
    gb.setNs(Ns), gb.setNpBig(Np_b), gb.setNpSmall(Np_s), gb.setNr(Nr)
    gb.setModuleBig(module), gb.setModuleSmall(module), gb.setNumPlanet(n)
    actuator.updateFacewidth()
    actuator.setVariables()
    actuator.getMassKG_3DP()
    return actuator


@pytest.mark.parametrize("gb_type", TYPES)
@pytest.mark.parametrize("material, planet_hole_mm", [("3dp", 9.5), ("metal", 12)])
def test_planet_hole_and_bearings(gb_type, material, planet_hole_mm):
    a = build(gb_type, material)
    assert a.planet_bore == planet_hole_mm
    assert a.planet_bearing_combined_mass == pytest.approx(3 * 2 * 0.001)   # two ~1 g bearings per planet


@pytest.mark.parametrize("gb_type", TYPES)
def test_metal_width_floor_per_gear(gb_type):
    # The stress rule gives the big planet 3.43 mm on the old golden design; it holds a 3.5 mm bearing.
    # Metal raises each gear to 3.5 + 1 / 2 = 4 mm on its own; 3dp only when the two are under 8 mm together.
    gb = build(gb_type, "metal").inrunnerCompoundPlanetaryGearbox
    assert gb.fwPlanetBigMM == pytest.approx(4.0) and gb.fwPlanetSmallMM > 4.0
    assert gb.fwRingMM == gb.fwPlanetSmallMM


@pytest.mark.parametrize("gb_type", TYPES)
def test_3dp_keeps_todays_width_floor(gb_type):
    a = build(gb_type, "3dp")
    assert a.planet_width_floor_per_gear is False
    assert a.inrunnerCompoundPlanetaryGearbox.fwPlanetBigMM > 4.0   # PLA: far above the floor anyway


@pytest.mark.parametrize("gb_type", TYPES)
def test_metal_golden_mass(gb_type):
    design, grams = GOLDEN[gb_type]
    assert build(gb_type, "metal", design).getMassKG_3DP() * 1000 == pytest.approx(grams, abs=0.5)


@pytest.mark.parametrize("gb_type", TYPES)
@pytest.mark.parametrize("Np_b, Np_s, holds", [(58, 35, True), (58, 32, True), (58, 31, False), (31, 58, False)])
def test_metal_planet_gears_must_hold_their_bearings(gb_type, Np_b, Np_s, holds):
    # root circle module x (Np - 2.5) >= 12 mm bearing + 2 x 1.2 x 2.25 x module rim: Np >= 31.9 at module 0.5
    gb = build(gb_type, "metal").inrunnerCompoundPlanetaryGearbox
    gb.setModuleBig(0.5), gb.setModuleSmall(0.5), gb.setNpBig(Np_b), gb.setNpSmall(Np_s)
    assert gb.planetHoldsBearingConstraint() is holds


@pytest.mark.parametrize("gb_type", TYPES)
def test_rim_uses_each_gears_own_module(gb_type):
    gb = build(gb_type, "metal").inrunnerCompoundPlanetaryGearbox
    gb.setModuleBig(0.5), gb.setNpBig(58), gb.setNpSmall(31), gb.setModuleSmall(0.6)   # 31 teeth: too small at 0.5, enough at 0.6
    assert gb.planetHoldsBearingConstraint()


@pytest.mark.parametrize("gb_type", TYPES)
def test_3dp_planet_rim_is_not_checked(gb_type):
    gb = build(gb_type, "3dp").inrunnerCompoundPlanetaryGearbox
    gb.setNpSmall(20)   # far too small for its bearing, but 3dp has no rim check
    assert gb.planet_min_rim_tooth_heights is None and gb.planetHoldsBearingConstraint()
