"""INSSPG metal ring walls (ISSUES.md, "Metal: realistic values", M7), both types, as in SSPG: from the
pitch circle, max(3 mm, 1.25 x module + 1.2 x 2.25 x module), i.e. the dedendum plus a rim of at least
1.2 tooth heights (3 mm up to module 0.76, 4.74 mm at 1.2). No module is rejected. The max-diameter rule
limits only the ring's pitch circle (stator OD - 8.9 mm), so a ring-fits check keeps the ring OD, with
its real wall, within today's largest ring (that pitch circle + 2 x ring_fits_wall_MM, 4 mm).
3D-printed mode keeps the fixed 4 mm (the golden baselines check that bit for bit)."""
import pytest

from test_insspg_metal_planet_bearing import TYPES, build


@pytest.mark.parametrize("gb", TYPES)
def test_3dp_wall_is_the_fixed_4_mm(gb):
    a = build(gb, "3dp")
    assert a.ringRadialWidthMM == 4
    a.planetaryGearbox.setModule(1.2)
    assert a.planetaryGearbox.getRingWallMM() == 4 and a.ringFitsConstraint()


@pytest.mark.parametrize("gb", TYPES)
@pytest.mark.parametrize("module, wall", [(0.5, 3), (0.7, 3), (0.9, 1.25 * 0.9 + 1.2 * 2.25 * 0.9), (1.2, 4.74)])
def test_metal_wall_follows_the_module(gb, module, wall):
    a = build(gb, "metal", design=(24, 54, 132, module, 3))
    assert a.ringRadialWidthMM == pytest.approx(wall)


@pytest.mark.parametrize("gb", TYPES)
def test_metal_ring_must_fit_with_its_real_wall(gb):
    a = build(gb, "metal")
    g = a.planetaryGearbox
    limit = a.maxGearboxDiameter + 2 * 4                       # today's largest ring OD
    g.setModule(1.2), g.setNr(int((limit - 2 * 4.74) // 1.2))
    assert a.ringFitsConstraint()
    g.setNr(g.Nr + 1)
    assert not a.ringFitsConstraint()
