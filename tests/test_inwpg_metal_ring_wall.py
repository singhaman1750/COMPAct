"""INWPG metal ring walls (docs/metal_inwpg_mass.md, M7), both variants: each ring's wall from the pitch circle
is the dedendum plus a rim of 1.2 tooth heights, at least 3 mm (getRingWallMM, as WPG); 3dp keeps module + 5 mm
(big ring) and module + 4 mm (small ring). The small ring's wall sets the output bearing's bore. In metal,
ringFitsConstraint keeps the big ring's outer diameter within maxGearboxDiameter + 2 x ring_fits_wall_MM.
"""
import pytest

from test_inwpg_metal_planet_bearing import TYPES, build


@pytest.mark.parametrize("gb", TYPES)
@pytest.mark.parametrize("module, wall", [(0.5, 3.0), (0.8, 3.16), (1.2, 4.74)])
def test_metal_ring_wall_rule(gb, module, wall):
    g = build(gb, "metal").inrunnerWolfromPlanetaryGearbox
    assert g.getRingWallMM(module, 3) == pytest.approx(wall)


@pytest.mark.parametrize("gb", TYPES)
def test_3dp_ring_walls_are_unchanged(gb):
    a = build(gb, "3dp")
    assert (a.big_ring_radial_width, a.small_ring_radial_width, a.ring1RadialWidthMM) == (5, 4, 5)
    assert a.ringFitsConstraint()


@pytest.mark.parametrize("gb", TYPES)
def test_metal_small_ring_wall_sets_the_output_bearing(gb):
    a = build(gb, "metal")
    g = a.inrunnerWolfromPlanetaryGearbox
    wall = g.getRingWallMM(g.moduleSmall, 3)
    assert a.small_ring_radial_width == pytest.approx(wall - g.moduleSmall)
    assert a.output_bearing_ID >= g.NrSmall * g.moduleSmall + 2 * wall


@pytest.mark.parametrize("gb", TYPES)
def test_metal_ring_must_fit(gb):
    a = build(gb, "metal")
    g = a.inrunnerWolfromPlanetaryGearbox
    assert a.ringFitsConstraint()
    a.maxGearboxDiameter = g.NrBig * g.moduleBig + 2 * g.getRingWallMM(g.moduleBig, 3) - 2 * 5 - 0.01
    assert not a.ringFitsConstraint()
