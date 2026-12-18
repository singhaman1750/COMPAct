"""ICPG metal ring wall (ISSUES.md, "Metal: realistic values", M7): from the pitch circle, at least 3 mm
and at least the dedendum (1.25 x small module) plus a rim of 1.2 tooth heights (2.25 x small module),
as in CPG (3 mm up to module 0.76, 3.16 mm at 0.8). No module is rejected. The max-diameter rule limits
only the big-planet envelope, so a ring-fits check keeps the ring, with its real wall, inside the stator
bore (metal only: in 3dp the ring can reach past the bore, ISSUES.md ICPG bug 1). 3D-printed mode keeps
the fixed 5 mm wall (the golden baselines check that bit for bit).
"""
import pytest

from test_icpg_metal_case import build


@pytest.mark.parametrize("module_s, wall_mm", [(0.5, 3), (0.7, 3), (0.8, 3.16), (1.0, 3.95), (1.2, 4.74)])
def test_metal_ring_wall_follows_the_small_module(module_s, wall_mm):
    gb = build("metal").internalcompoundPlanetaryGearbox
    gb.setModuleSmall(module_s)
    assert gb.getRingWallMM() == pytest.approx(wall_mm)
    assert gb.getOuterRadiusRingM() * 1000 == pytest.approx(gb.Nr * module_s / 2 + wall_mm)


@pytest.mark.parametrize("module_s", [0.5, 1.2])
def test_3dp_ring_wall_stays_5mm(module_s):
    a = build("3dp")
    gb = a.internalcompoundPlanetaryGearbox
    gb.setModuleSmall(module_s)
    assert gb.ring_min_rim_tooth_heights is None and gb.getRingWallMM() == 5 and a.ringFitsConstraint()


def test_mass_uses_the_wall():
    a = build("metal", design=(21, 35, 28, 84, 0.8, 0.8, 3))          # RO100 6:1 metal optimum
    assert a.ringRadialWidthMM == pytest.approx(3.16)


@pytest.mark.parametrize("motor", ["RO100", "RO80"])
def test_metal_ring_must_fit_in_the_stator_bore(motor):
    a = build("metal", motor)
    gb = a.internalcompoundPlanetaryGearbox
    assert a.ringFitsConstraint()                                        # the golden sets fit (63.6 / 74, 52.5 / 55 mm)
    gb.setModuleSmall(1.2), gb.setNr(int((a.stator_ID - 2 * 4.74) // 1.2))
    assert a.ringFitsConstraint()
    gb.setNr(gb.Nr + 1)
    assert not a.ringFitsConstraint()
