"""IDSPG metal stage-2 sun (ISSUES.md, "Metal: realistic values", X2): a hollow steel sun instead of a solid
one. Its wall from the pitch circle is max(3 mm, 1.25 x module + 1.2 x 2.25 x module) (as the ring walls), at
least the 5 mm central bolt hole; sun2_rim_tooth_heights (3dp null: the solid sun with only the bolt hole).
The flange to the stage-1 carrier stays. A modelling assumption: there is no CAD for it. The stage-1
sun's tip bearing (sun_shaft_bearing_OD2, 16 mm) still fits the bore on the golden design.
"""
import math

import pytest

from test_idspg_metal_planet_bearing import build


def test_3dp_stage2_sun_is_solid_but_for_the_bolt_hole():
    a = build("3dp")
    assert a.sun2_rim_tooth_heights is None
    assert a.sun2_bore == a.sun_central_bolt_dia2 == 5


def test_metal_stage2_sun_wall_from_the_pitch_circle():
    a = build("metal")
    s2 = a.internaldoubleStagePlanetaryGearbox.Stage2
    wall = max(3.0, 1.25 * s2.module + 1.2 * 2.25 * s2.module)          # m0.8: 3.16 mm
    assert a.sun2_bore == pytest.approx(s2.Ns * s2.module - 2 * wall)    # 45.6 - 6.32 = 39.28 mm
    assert a.sun2_bore >= a.sun_shaft_bearing_OD2                         # the stage-1 sun's tip bearing fits


def test_metal_hollow_sun_saves_its_core():
    a = build("metal")
    s2 = a.internaldoubleStagePlanetaryGearbox.Stage2
    bore = a.sun2_bore
    hollow = a.getMassKG_3DP()
    a.sun2_rim_tooth_heights = None                                      # the solid (3dp) sun
    solid = a.getMassKG_3DP()
    assert a.sun2_bore == 5
    assert solid - hollow == pytest.approx(math.pi / 4 * (bore ** 2 - 5 ** 2) * a.fw_s2_used * 1e-9 * 7850, rel=1e-9)


@pytest.mark.parametrize("Ns, module, bore", [
    (20, 1.4, 28 - 2 * (1.25 * 1.4 + 1.2 * 2.25 * 1.4)),               # 5.53 mm wall
    (18, 0.8, 14.4 - 2 * 3.16),                                          # 3.16 mm wall
    (10, 0.8, 5)])                                                       # a tiny sun keeps the bolt hole
def test_bore_follows_the_module_and_keeps_at_least_the_bolt_hole(Ns, module, bore):
    a = build("metal")
    s2 = a.internaldoubleStagePlanetaryGearbox.Stage2
    s2.setNs(Ns), s2.setModule(module)
    assert a.getSun2BoreMM() == pytest.approx(bore)
