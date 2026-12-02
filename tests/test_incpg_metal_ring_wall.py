"""INCPG metal ring wall (ISSUES.md, "Metal: realistic values", M7), both variants, as in CPG: from the
pitch circle, max(3 mm, 1.25 x module + 1.2 x 2.25 x module) with the ring's (small) module, i.e. the
dedendum plus a rim of at least 1.2 tooth heights (3 mm up to module 0.76, 4.74 mm at 1.2). No module is
rejected. Ring fits: the aluminium housing round the ring reaches at least the steel ring's outside.
3D-printed mode keeps today's ring, pitch + module + 2 x 3 mm across (the golden baselines check that
bit for bit)."""
import math

import pytest

from test_incpg_metal_planet_bearing import TYPES, build


@pytest.mark.parametrize("gb", TYPES)
def test_3dp_keeps_todays_ring(gb):
    a = build(gb, "3dp")
    g = a.inrunnerCompoundPlanetaryGearbox
    assert g.ring_min_rim_tooth_heights is None and g.getRingWallMM() == a.ringRadialWidthMM == 3
    pcd = g.Nr * g.moduleSmall
    ring = math.pi / 4 * ((pcd + g.moduleSmall + 6) ** 2 - pcd ** 2) * (g.fwRingMM + 1.5) * 1e-9
    assert a.ring_gear_mass == pytest.approx(ring * g.densityGears, rel=1e-12)


@pytest.mark.parametrize("gb", TYPES)
@pytest.mark.parametrize("module, wall", [(0.5, 3), (0.7, 3), (0.9, 1.25 * 0.9 + 1.2 * 2.25 * 0.9), (1.2, 4.74)])
def test_metal_wall_follows_the_ring_module(gb, module, wall):
    g = build(gb, "metal").inrunnerCompoundPlanetaryGearbox
    g.setModuleSmall(module)
    assert g.getRingWallMM() == pytest.approx(wall)
    assert g.getOuterRadiusRingM() * 1000 == pytest.approx(g.Nr * module / 2 + wall)


@pytest.mark.parametrize("gb", TYPES)
def test_metal_housing_holds_the_ring(gb):
    # A thick ring (module 1.2, wall 4.74 mm) with planets of about the same size: the steel ring would be
    # wider than the 2-5 mm casing round the big planets; the housing grows to it, the ring is not clipped.
    a = build(gb, "metal", design=(18, 30, 30, 78, 1.2, 3))
    g = a.inrunnerCompoundPlanetaryGearbox
    pcd = g.Nr * g.moduleSmall
    ring = math.pi / 4 * ((pcd + 2 * 4.74) ** 2 - pcd ** 2) * (g.fwRingMM + 1.5) * 1e-9
    assert a.ring_gear_mass == pytest.approx(ring * 7850, rel=1e-9)
    assert a.gearbox_housing_mass > 0
