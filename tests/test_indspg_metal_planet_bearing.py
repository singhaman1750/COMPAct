"""INDSPG metal stage-2 planets (ISSUES.md, "Metal: realistic values", M1), option A as in SSPG and
DSPG: one 8 x 16 x 5 mm bearing (NSK 688, 4.02 g) per planet instead of two 15 mm ones counted at
1 g each, so a planet can be 5 mm wide instead of 11; the planet hole is the bearing's 16 mm outer
diameter (it was 10 mm, smaller than the bearings), and a rim check makes sure each planet can hold
it. Stage 1 keeps its needle bearing (one per planet) and has no rim check. 3D-printed mode keeps
two bearings, the 10 mm hole and no rim check (the golden baselines check that bit for bit).
"""
import os
import tempfile

import pytest

import gearbox_runner
from test_fresh_design_state import set_design

# RI100 20:1 metal golden optimum after M1, per stage: Ns, Np, Nr, module, planets
GOLDEN_DESIGN = ((20, 28, 76, 0.5, 3), (24, 26, 76, 0.9, 4))
# M1 1437.1 g; M4 (2 mm case wall and plates) 1312.1 g
# M3 (3 mm secondary carriers and sun hub) 1280.6 g
# M7 (ring walls from the rim rule, at least 3 mm) 1276.5 g
GOLDEN_G = 1276.5


def build(material, design=GOLDEN_DESIGN):
    os.environ.setdefault("COMPACT_CAD_DIR", tempfile.mkdtemp())
    actuator, _ = gearbox_runner.build("indspg", "RI100", material)
    set_design(actuator, "indspg", design)
    actuator.setVariables()
    actuator.updateFacewidth()
    actuator.getMassKG_3DP()
    return actuator


@pytest.mark.parametrize("material, hole, per_planet, bearing_g, min_width",
                         [("3dp", 10, 2, 1.0, 11.0), ("metal", 16, 1, 4.02, 5.0)])
def test_stage2_planet_hole_bearings_and_smallest_width(material, hole, per_planet, bearing_g, min_width):
    a = build(material)
    assert a.planet_bore2 == hole
    assert a.planet_bearing_combined_mass_stg2 == pytest.approx(4 * per_planet * bearing_g / 1000)
    assert a.inrunnerdoubleStagePlanetaryGearbox.Stage2.fwPlanetMM >= min_width


def test_metal_golden_sits_at_the_one_bearing_width_and_mass():
    a = build("metal")
    assert a.inrunnerdoubleStagePlanetaryGearbox.Stage2.fwPlanetMM == 5.0
    assert a.getMassKG_3DP() * 1000 == pytest.approx(GOLDEN_G, abs=1)


def test_stage1_keeps_its_needle_bearing():
    for material in ("3dp", "metal"):
        a = build(material)
        assert a.planet_bore1 == 9                                        # the 6 x 9 x 9 needle bearing
        assert a.planet_bearing_combined_mass_stg1 == pytest.approx(3 * 0.003)


@pytest.mark.parametrize("Np, module, holds", [(35, 0.6, True), (34, 0.6, False), (26, 0.9, True), (25, 0.9, False)])
def test_metal_stage2_planets_must_hold_their_bearing(Np, module, holds):
    # root circle module x (Np - 2.5) >= 16 mm bearing + 2 x 1.2 x 2.25 x module rim
    s = build("metal").inrunnerdoubleStagePlanetaryGearbox.Stage2
    s.setNp(Np), s.setModule(module)
    assert s.planetHoldsBearingConstraint() is holds


def test_stage1_and_3dp_planet_rims_are_not_checked():
    s1 = build("metal").inrunnerdoubleStagePlanetaryGearbox.Stage1
    s1.setNp(10)
    assert s1.planetHoldsBearingConstraint()
    s2 = build("3dp").inrunnerdoubleStagePlanetaryGearbox.Stage2
    s2.setNp(10)
    assert s2.planetHoldsBearingConstraint()
