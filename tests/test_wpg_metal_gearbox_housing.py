"""WPG metal gearbox housing (ISSUES.md, "Metal: realistic values", M4b): the housing wall round the
big ring (gearbox_casing_thickness) is 4 -> 2 mm (machined aluminium, as the motor case wall). It is
the spacer wall's thickness and half of it is in the output bearing holder's height; the mass model
uses it, the CAD file doesn't. 3D-printed mode keeps 4 mm (the golden baselines check that bit for bit).
"""
import math

import pytest

from wpg_metal_design import build


@pytest.mark.parametrize("material, wall_mm", [("3dp", 4), ("metal", 2)])
def test_housing_wall_per_material(material, wall_mm):
    assert build(material).gearbox_casing_thickness == wall_mm


def test_metal_housing_is_lighter_by_the_wall():
    # the spacer wall round the big ring is an aluminium tube 2 mm thinner, and the bearing holder 1 mm lower
    a = build("metal")
    thin_housing = a.gearbox_housing_mass
    a.gearbox_casing_thickness = 4
    a.getMassKG_3DP()
    ring1_OD = a.bearing_ID + 4 * a.standard_clearance_1_5mm
    height = a.gear_casing_big_ring_to_bearing_dist + a.wolfromPlanetaryGearbox.fwRingBigMM + a.clearance_planet
    spacer = math.pi / 4 * ((ring1_OD + 8) ** 2 - (ring1_OD + 4) ** 2) * height
    holder_OD = a.bearing_OD + 2 * a.bearing_mount_thickness   # 2 output-bolt diameters here, as the mass model's
    holder = math.pi / 4 * (holder_OD ** 2 - a.bearing_OD ** 2) * 1
    assert a.gearbox_housing_mass - thin_housing == pytest.approx((spacer + holder) * 1e-9 * 2700, rel=1e-9)


def test_metal_golden_is_lighter():
    # 1088 g before M4b, 1059 g after; 902 g with M7's ring walls
    assert build("metal").getMassKG_3DP() * 1000 == pytest.approx(901.6, abs=1)
