"""IDSPG metal ring walls (ISSUES.md, "Metal: realistic values", M7), as in SSPG, DSPG and INDSPG, for each
stage with its own module: from the pitch circle, max(3 mm, 1.25 x module + 1.2 x 2.25 x module), i.e. the
dedendum plus a rim of at least 1.2 tooth heights (3 mm up to module 0.76, 3.95 mm at 1.0). No module is
rejected. Each stage has its own wall key (ring1RadialWidthMM, ring2RadialWidthMM; ring2RadialWidthMM was
read and never used, plan B6). Stage 1's ring housing reaches the stator bore anyway; its wall is the steel
part. Ring-fits checks: the stage-1 ring with its wall inside the stator bore (metal), the stage-2 ring
inside the case OD (since M2). 3D-printed mode keeps the fixed 5 mm (the golden baselines check that bit
for bit)."""
import pytest

from test_idspg_metal_planet_bearing import build


def test_3dp_walls_are_the_fixed_5_mm():
    a = build("3dp")
    assert (a.ring_radial_thickness1, a.ring_radial_thickness2) == (5, 5)
    assert a.ringFitsConstraint(1) and a.ringFitsConstraint(2)


@pytest.mark.parametrize("module, wall", [(0.8, 3.16), (1.0, 3.95), (1.2, 4.74), (1.4, 5.53)])
def test_metal_wall_follows_each_stages_module(module, wall):
    a = build("metal", design=((22, 44, 110, 0.6, 3), (20, 30, 80, module, 4)))
    assert a.ring_radial_thickness1 == 3                       # stage 1 (m0.6) keeps the 3 mm floor
    assert a.ring_radial_thickness2 == pytest.approx(wall)
    assert a.ring_OD2 == pytest.approx(80 * module + 2 * wall)


def test_metal_stage1_ring_must_fit_the_stator_bore_with_its_wall():
    a = build("metal")
    s1 = a.internaldoubleStagePlanetaryGearbox.Stage1
    s1.setModule(0.5)
    s1.Nr = int((a.Stator_ID - 2 * 3) // 0.5)                      # ring PCD + 2 x 3 mm = stator bore
    assert a.ringFitsConstraint(1)
    s1.Nr += 1
    assert not a.ringFitsConstraint(1)


def test_metal_max_diameter_of_stage1_uses_the_3_mm_wall():
    m, p = build("metal"), build("3dp")
    assert m.maxGearboxDiameter_Stg1 - p.maxGearboxDiameter_Stg1 == pytest.approx(4)   # 2 x (5 - 3)
