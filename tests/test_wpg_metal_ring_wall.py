"""WPG metal ring walls (ISSUES.md, "Metal: realistic values", M7): both ring gears' walls from the
pitch circle are max(3 mm, dedendum 1.25 x module + a rim of 1.2 tooth heights (2.25 x module)), as
in SSPG and CPG, each with its own module. No module is rejected; a large module gets a thicker ring.
- The small ring (the output) carries the output bearing on its outside, so its wall sets the
  bearing's bore: the golden design gets the 76.2 x 88.9 x 6.35 mm bearing instead of 80 x 100 x 10.
- The mass model's big ring reaches the output bearing's bore + 6 mm; metal also keeps it at least
  the rim-rule wall (it could be thinner, or negative, where the bearing is small).
- ringRadialWidthMMBig 5 -> 3 also widens the max-diameter rule by 4 mm; the motor case stays
  motor + 2 x gap.
3D-printed mode keeps the fixed 5 mm walls and module + 4 mm for the small ring (bit for bit).
"""
import pytest

from wpg_metal_design import build


@pytest.mark.parametrize("module, wall_mm", [(0.5, 3), (0.7, 3), (0.8, 3.16), (1.0, 3.95), (1.2, 4.74)])
def test_metal_ring_walls_follow_their_modules(module, wall_mm):
    gb = build("metal").wolfromPlanetaryGearbox
    gb.setModuleBig(module), gb.setModuleSmall(module)
    assert gb.getRingWallBigMM() == pytest.approx(wall_mm)
    assert gb.getRingWallSmallMM() == pytest.approx(wall_mm)


def test_3dp_ring_walls_stay_5mm():
    gb = build("3dp").wolfromPlanetaryGearbox
    gb.setModuleBig(1.2), gb.setModuleSmall(1.2)
    assert gb.ring_min_rim_tooth_heights is None and gb.getRingWallBigMM() == gb.getRingWallSmallMM() == 5


@pytest.mark.parametrize("material, bearing_ID, bearing_mass_g", [("3dp", 80, 151), ("metal", 76.2, 70)])
def test_small_ring_sets_the_output_bearing(material, bearing_ID, bearing_mass_g):
    # small ring 140 x 0.5 = 70 mm pitch: 3dp + 2 x (0.5 + 4) = 79 mm, metal + 2 x 3 = 76 mm
    a = build(material)
    assert a.bearing_ID == bearing_ID
    assert a.bearing_mass * 1000 == pytest.approx(bearing_mass_g)


def test_metal_big_ring_keeps_its_wall():
    # 40/56/32 at module 0.5: big ring 152 x 0.5 = 76 mm pitch, small ring 64 + 6 = 70 mm, so a 70 mm
    # bearing and 76 mm from the bearing rule: the rim rule keeps the ring at 76 + 2 x 3 = 82 mm
    a = build("metal", (40, 56, 32, 0.5, 0.5, 4))
    gb = a.wolfromPlanetaryGearbox
    assert a.bearing_ID == 70
    ring1 = 3.141592653589793 / 4 * (82 ** 2 - 76 ** 2) * gb.fwRingBigMM * 1e-9 * gb.densityGears
    assert a.ring_gear1_mass == pytest.approx(ring1, rel=1e-12)


@pytest.mark.parametrize("material, max_dia_mm", [("3dp", 87.1 - 10), ("metal", 87.1 - 6)])
def test_max_diameter_rule_uses_the_big_ring_floor(material, max_dia_mm):
    a = build(material)
    assert a.maxGearboxDiameter == pytest.approx(max_dia_mm)
    assert a.ring_radial_thickness == a.design_params["ringRadialWidthMMBig"]
    assert a.Motor_case_ID == pytest.approx(a.motorDiaMM + 2 * a.clearance_motor_and_case_min)


def test_metal_golden_is_lighter():
    # 1059 g before M7 (80 mm output bearing, 151 g)
    assert build("metal").getMassKG_3DP() * 1000 == pytest.approx(901.6, abs=1)
