"""DSPG metal ring walls (ISSUES.md, "Metal: realistic values", M7), as in SSPG, for each stage with its
own module: from the pitch circle, max(3 mm, 1.25 x module + 1.2 x 2.25 x module), i.e. the dedendum
plus a rim of at least 1.2 tooth heights (3 mm up to module 0.76, 3.95 mm at 1.0). No module is rejected;
a ring-fits check keeps each ring, with its real wall, inside the max-diameter rule (which now uses
3 mm). 3D-printed mode keeps the fixed 5 mm for both (the golden baselines check that bit for bit)."""
import pytest

from dspg_metal_design import build


def test_3dp_walls_are_the_fixed_5_mm():
    a = build("3dp")
    assert (a.ring_radial_thickness1, a.ring_radial_thickness2) == (5, 5)
    assert a.ringFitsConstraint(1) and a.ringFitsConstraint(2)


@pytest.mark.parametrize("module, wall", [(0.5, 3), (0.7, 3), (0.8, 1.25 * 0.8 + 1.2 * 2.25 * 0.8), (1.0, 3.95), (1.2, 4.74)])
def test_metal_wall_follows_each_stages_module(module, wall):
    a = build("metal", design=((25, 32, 89, 0.7, 3), (20, 34, 88, module, 3)))
    assert a.ring_radial_thickness1 == 3                       # stage 1 keeps its own (m0.7) wall
    assert a.ring_radial_thickness2 == pytest.approx(wall)
    assert a.ring_OD2 == pytest.approx(88 * module + 2 * wall)


def test_metal_ring_must_fit_with_its_real_wall():
    a = build("metal")
    s2 = a.doubleStagePlanetaryGearbox.Stage2
    limit = a.maxGearboxDiameter + 2 * 3                       # the ring's outer limit
    s2.setModule(1.0), s2.setNr(int((limit - 2 * 3.95) // 1.0))
    assert a.ringFitsConstraint(2)
    s2.setNr(s2.Nr + 1)
    assert not a.ringFitsConstraint(2)


def test_metal_max_diameter_uses_the_3_mm_wall():
    m, p = build("metal"), build("3dp")
    assert m.maxGearboxDiameter - p.maxGearboxDiameter == pytest.approx(4)   # 2 x (5 - 3)
