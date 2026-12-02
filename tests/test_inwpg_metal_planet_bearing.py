"""INWPG metal planets (docs/metal_inwpg_mass.md, M1 option C10), both variants: two 5 x 10 x 4 mm bearings
(MR105, 1.2 g) per planet on the 5 mm pin, one in each planet gear, instead of two 8 x 12 x 3.5 mm ones counted
at 1 g; the planet hole is the bearing's 10 mm outer diameter (it was 9.5 mm, smaller than the MR128), and a rim
check makes sure both planet gears can hold their bearing. 3D-printed mode keeps the MR128 values, the 9.5 mm
hole and no rim check (the golden baselines check that bit for bit).
"""
import os
import sys
import tempfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gearbox_runner  # noqa: E402
from test_fresh_design_state import set_design  # noqa: E402

TYPES = ("inwpg_dependent", "inwpg_independent")
# RI100 20:1 metal golden optimum (Ns, Np big, Nr big, Np small, Nr small, module big, module small, planets)
GOLDEN_DESIGN = {"inwpg_dependent": (18, 36, 90, 21, 75, 0.8, 0.8, 3),
                 "inwpg_independent": (63, 35, 133, 28, 126, 0.5, 0.5, 7)}


def build(gb, material, design=None):
    os.environ.setdefault("COMPACT_CAD_DIR", tempfile.mkdtemp())
    actuator, _ = gearbox_runner.build(gb, "RI100", material)
    set_design(actuator, gb, design or GOLDEN_DESIGN[gb])
    actuator.setVariables()
    actuator.updateFacewidth()
    actuator.getMassKG_3DP()
    return actuator


@pytest.mark.parametrize("gb", TYPES)
@pytest.mark.parametrize("material, hole, bearing_g, min_planets_mm",
                         [("3dp", 9.5, 1.0, 8.0), ("metal", 10, 1.2, 9.0)])
def test_planet_hole_bearings_and_smallest_width(gb, material, hole, bearing_g, min_planets_mm):
    a = build(gb, material)
    g = a.inrunnerWolfromPlanetaryGearbox
    assert a.planet_bore == hole
    assert a.planet_bearing_combined_mass == pytest.approx(g.numPlanet * 2 * bearing_g / 1000)
    assert g.fwPlanetBigMM + g.fwPlanetSmallMM >= min_planets_mm      # two bearings and the 1 mm gap


@pytest.mark.parametrize("gb", TYPES)
@pytest.mark.parametrize("Np, module, holds", [(25, 0.6, True), (24, 0.6, False), (21, 0.8, True), (20, 0.8, False)])
def test_metal_planets_must_hold_their_bearings(gb, Np, module, holds):
    # root circle module x (Np - 2.5) >= 10 mm bearing + 2 x 1.2 x 2.25 x module rim, on both planet gears
    g = build(gb, "metal").inrunnerWolfromPlanetaryGearbox
    g.setModuleBig(module), g.setModuleSmall(module)
    g.setNpBig(40), g.setNpSmall(Np)                     # the small planet decides
    assert g.planetHoldsBearingConstraint() is holds
    g.setNpBig(Np), g.setNpSmall(40)                     # the big planet decides
    assert g.planetHoldsBearingConstraint() is holds


@pytest.mark.parametrize("gb", TYPES)
def test_3dp_planet_rims_are_not_checked(gb):
    g = build(gb, "3dp").inrunnerWolfromPlanetaryGearbox
    g.setNpSmall(10)
    assert g.planetHoldsBearingConstraint()
