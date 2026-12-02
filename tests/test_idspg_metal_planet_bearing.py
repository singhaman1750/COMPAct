"""IDSPG metal planets (ISSUES.md, "Metal: realistic values", M1). Stage 2, option A as in SSPG, DSPG and
INDSPG: one 8 x 16 x 5 mm bearing (NSK 688, 4.02 g) per planet instead of two 12 mm ones counted at 1 g
each, so a stage-2 planet can be 5 mm wide instead of 8; the hole is the bearing's 16 mm outer diameter.
Stage 1, option C: it keeps two 8 x 12 x 3.5 mm bearings (MR128) per planet with a 12 mm hole that really
holds them (the 688 leaves no RO80 design: the stage-1 ring must fit the stator bore). A rim check makes
sure each planet of both stages can hold its bearing(s). 3D-printed mode keeps two bearings, the 10 mm
hole (smaller than the bearings, plan B2, not changed) and no rim check (the golden baselines check that
bit for bit).
"""
import os
import tempfile

import pytest

import gearbox_runner
from test_fresh_design_state import set_design

# RO100 20:1 metal golden optimum, per stage: Ns, Np, Nr, module, planets. After M1-M3 it was
# 29/46/121 m0.5 x 3 + 30/28/86 m1.3 x 4 (2,408.2 g after M1, 2,390.2 g after M2, 2,304.3 g after M3);
# from M4 (2 mm case wall: that stage-2 ring no longer fits the case) 18/36/90 m0.7 x 3 + 57/38/133 m0.8 x 5
# (2,224.9 g after M4a, 2,139.2 g after M4b, 2,098.2 g after X1); from M7 (ring walls) the set below.
GOLDEN_DESIGN = ((22, 44, 110, 0.6, 3), (57, 38, 133, 0.8, 5))
GOLDEN_G = 1923.9   # 2,045.5 g after M7; hollow stage-2 sun (X2)


def build(material, design=GOLDEN_DESIGN):
    os.environ.setdefault("COMPACT_CAD_DIR", tempfile.mkdtemp())
    actuator, _ = gearbox_runner.build("idspg", "RO100", material)
    set_design(actuator, "idspg", design)
    actuator.setVariables()
    actuator.updateFacewidth()
    actuator.getMassKG_3DP()
    return actuator


@pytest.mark.parametrize("material, hole1, hole2, per_planet2, bearing2_g, min_width2",
                         [("3dp", 10, 10, 2, 1.0, 8.0), ("metal", 12, 16, 1, 4.02, 5.0)])
def test_planet_holes_bearings_and_smallest_width(material, hole1, hole2, per_planet2, bearing2_g, min_width2):
    a = build(material)
    gb = a.internaldoubleStagePlanetaryGearbox
    assert (a.planet_bore1, a.planet_bore2) == (hole1, hole2)
    n1, n2 = gb.Stage1.numPlanet, gb.Stage2.numPlanet
    assert a.planet_bearing_combined_mass_stg1 == pytest.approx(n1 * 2 * 0.001)       # two MR128 at 1 g, both modes
    assert a.planet_bearing_combined_mass_stg2 == pytest.approx(n2 * per_planet2 * bearing2_g / 1000)
    assert gb.Stage1.fwPlanetMM >= 8.0                                                  # 2 x 3.5 + 1 gap
    assert gb.Stage2.fwPlanetMM >= min_width2


def test_metal_golden_sits_at_the_bearing_widths_and_mass():
    a = build("metal")
    gb = a.internaldoubleStagePlanetaryGearbox
    assert (gb.Stage1.fwPlanetMM, gb.Stage2.fwPlanetMM) == (8.0, 5.0)
    assert a.getMassKG_3DP() * 1000 == pytest.approx(GOLDEN_G, abs=1)


@pytest.mark.parametrize("stage, Np, module, holds", [
    # root circle module x (Np - 2.5) >= bearing OD + 2 x 1.2 x 2.25 x module rim
    (1, 32, 0.5, True), (1, 31, 0.5, False),          # 12 mm MR128
    (2, 28, 0.8, True), (2, 27, 0.8, False),          # 16 mm 688
    (2, 21, 1.3, True), (2, 20, 1.3, False)])
def test_metal_planets_must_hold_their_bearings(stage, Np, module, holds):
    s = getattr(build("metal").internaldoubleStagePlanetaryGearbox, f"Stage{stage}")
    s.setNp(Np), s.setModule(module)
    assert s.planetHoldsBearingConstraint() is holds


@pytest.mark.parametrize("stage", [1, 2])
def test_3dp_planet_rims_are_not_checked(stage):
    s = getattr(build("3dp").internaldoubleStagePlanetaryGearbox, f"Stage{stage}")
    s.setNp(10)
    assert s.planetHoldsBearingConstraint()
