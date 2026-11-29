"""DSPG metal planets (ISSUES.md, "Metal: realistic values", M1), in both stages, as in SSPG: one
8 x 16 x 5 mm bearing (NSK 688, 4.02 g) per planet instead of two 8 x 12 x 3.5 mm ones, so a planet
can be 5 mm wide instead of 8; the planet hole is the bearing's 16 mm outer diameter, and a rim check
makes sure each planet can hold it. 3D-printed mode keeps two bearings, the 10 mm hole and no rim check
(the golden baselines check that bit for bit).
"""
import pytest

from dspg_metal_design import GOLDEN_G, build


@pytest.mark.parametrize("material, hole, per_planet, bearing_g, min_width",
                         [("3dp", 10, 2, 1.0, 8.0), ("metal", 16, 1, 4.02, 5.0)])
def test_planet_hole_bearings_and_smallest_width(material, hole, per_planet, bearing_g, min_width):
    a = build(material)
    assert (a.planet_bore1, a.planet_bore2) == (hole, hole)
    assert a.planet_bearing_combined_mass_stg1 == pytest.approx(3 * per_planet * bearing_g / 1000)
    assert a.planet_bearing_combined_mass_stg2 == pytest.approx(3 * per_planet * bearing_g / 1000)
    gb = a.doubleStagePlanetaryGearbox
    for s in (gb.Stage1, gb.Stage2):
        assert s.fwPlanetMM >= min_width
    assert gb.Stage1.fwPlanetMM == min_width   # the light stage sits at the bearing minimum


def test_metal_golden_mass():
    # 1241 g before M1 (33/45/123 m0.5 + 27/30/87 m0.6, 8 mm planets; 30 teeth at m0.6 cannot hold
    # the 16 mm bearing): 1200 g after M1 with 25/32/89 + 26/31/88 at m0.7; later steps in GOLDEN_G
    assert build("metal").getMassKG_3DP() * 1000 == pytest.approx(GOLDEN_G, abs=1)


@pytest.mark.parametrize("Np, module, holds", [(40, 0.5, True), (39, 0.5, False), (31, 0.7, True), (30, 0.7, False)])
def test_metal_planets_must_hold_their_bearing(Np, module, holds):
    # root circle module x (Np - 2.5) >= 16 mm bearing + 2 x 1.2 x 2.25 x module rim
    gb = build("metal").doubleStagePlanetaryGearbox
    for s in (gb.Stage1, gb.Stage2):
        s.setNp(Np), s.setModule(module)
        assert s.planetHoldsBearingConstraint() is holds
    assert gb.planetHoldsBearingConstraint() is holds


def test_one_stage_failing_is_enough():
    gb = build("metal").doubleStagePlanetaryGearbox
    gb.Stage2.setNp(30)
    assert gb.Stage1.planetHoldsBearingConstraint() and not gb.planetHoldsBearingConstraint()


def test_3dp_planet_rim_is_not_checked():
    gb = build("3dp").doubleStagePlanetaryGearbox
    gb.Stage1.setNp(20), gb.Stage2.setNp(20)   # far too small for a bearing, but 3dp has no rim check
    assert gb.planetHoldsBearingConstraint()
