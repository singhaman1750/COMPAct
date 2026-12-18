"""INSSPG metal planets (ISSUES.md, "Metal: realistic values", M1), option A as in SSPG, DSPG and INDSPG,
for both types: one 8 x 16 x 5 mm bearing (NSK 688, 4.02 g) per planet instead of two 12 x 3.5 mm ones
counted at 1 g each, so a planet can be 5 mm wide instead of 8; the planet hole is the bearing's 16 mm
outer diameter (it was 10 mm, smaller than the bearings), and a rim check makes sure each planet can hold
it. 3D-printed mode keeps two bearings, the 10 mm hole and no rim check (the golden baselines check that
bit for bit).
"""
import os
import tempfile

import pytest

import gearbox_runner

TYPES = ("insspg_type_1", "insspg_type_2")
# RI100 6.5:1 metal golden optimum: Ns, Np, Nr, module, planets. M1-M7 kept the gear sets (type 1 24/54/132
# m0.6, type 2 25/56/137 m0.5); the clearance-rounding fix (ISSUES bug 24) lets 24/54/132 m0.5 in for both.
GOLDEN_DESIGN = {"insspg_type_1": (24, 54, 132, 0.5, 3), "insspg_type_2": (24, 54, 132, 0.5, 3)}
# M1 1403.6 / 1198.6 g; M3 (3 mm secondary carrier) 1373.9 / 1171.5 g
# M4 (2 mm case wall and plates) 1262.3 / 1064.8 g
# M7 (ring walls from the rim rule, at least 3 mm) 1254.2 / 1055.4 g; bug 24 fix (m0.5 set) 1094.7 / 979.8 g
GOLDEN_G = {"insspg_type_1": 1094.7, "insspg_type_2": 979.8}


def build(gb, material, design=None):
    os.environ.setdefault("COMPACT_CAD_DIR", tempfile.mkdtemp())
    actuator, _ = gearbox_runner.build(gb, "RI100", material)
    Ns, Np, Nr, module, n = design or GOLDEN_DESIGN[gb]
    g = actuator.planetaryGearbox
    g.setNs(Ns), g.setNp(Np), g.setNr(Nr), g.setModule(module), g.setNumPlanet(n)
    actuator.setVariables()
    actuator.updateFacewidth()
    actuator.getMassKG_3DP()
    return actuator


@pytest.mark.parametrize("gb", TYPES)
@pytest.mark.parametrize("material, hole, per_planet, bearing_g, min_width",
                         [("3dp", 10, 2, 1.0, 8.0), ("metal", 16, 1, 4.02, 5.0)])
def test_planet_hole_bearings_and_smallest_width(gb, material, hole, per_planet, bearing_g, min_width):
    a = build(gb, material)
    assert a.planet_bore == hole
    assert a.planet_bearing_combined_mass == pytest.approx(3 * per_planet * bearing_g / 1000)
    assert a.planetaryGearbox.fwPlanetMM >= min_width


@pytest.mark.parametrize("gb", TYPES)
def test_metal_golden_sits_at_the_one_bearing_width_and_mass(gb):
    a = build(gb, "metal")
    assert a.planetaryGearbox.fwPlanetMM == a.planetaryGearbox.fwRingMM == 5.0
    assert a.getMassKG_3DP() * 1000 == pytest.approx(GOLDEN_G[gb], abs=1)


@pytest.mark.parametrize("gb", TYPES)
@pytest.mark.parametrize("Np, module, holds", [(35, 0.6, True), (34, 0.6, False), (31, 0.7, True), (30, 0.7, False)])
def test_metal_planets_must_hold_their_bearing(gb, Np, module, holds):
    # root circle module x (Np - 2.5) >= 16 mm bearing + 2 x 1.2 x 2.25 x module rim
    g = build(gb, "metal").planetaryGearbox
    g.setNp(Np), g.setModule(module)
    assert g.planetHoldsBearingConstraint() is holds


@pytest.mark.parametrize("gb", TYPES)
def test_3dp_planet_rims_are_not_checked(gb):
    g = build(gb, "3dp").planetaryGearbox
    g.setNp(10)
    assert g.planetHoldsBearingConstraint()
