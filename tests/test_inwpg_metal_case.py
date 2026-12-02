"""INWPG metal case (docs/metal_inwpg_mass.md, M4), both variants: one key, motor_case_thickness, is the motor
case wall, its full base plate and the case mounting plate (and part of the actuator width); metal makes it
2 mm of machined aluminium (3dp: dependent 4, independent 3.5 mm). M4b: the gearbox housing wall round ring
gear 1 (ring_gearbox_casing_thickness, also the casing top, the case mounting step and half the output-bearing
holder's height) 5 -> 2 mm, as WPG's gearbox_casing_thickness.
"""
import pytest

from test_inwpg_metal_planet_bearing import TYPES, build


@pytest.mark.parametrize("gb, printed", [("inwpg_dependent", 4), ("inwpg_independent", 3.5)])
@pytest.mark.parametrize("material", ["3dp", "metal"])
def test_case_wall_and_plates(gb, printed, material):
    a = build(gb, material)
    assert a.motor_case_thickness == (printed if material == "3dp" else 2)


@pytest.mark.parametrize("gb", TYPES)
@pytest.mark.parametrize("material, wall", [("3dp", 5), ("metal", 2)])
def test_gearbox_housing_wall(gb, material, wall):
    assert build(gb, material).ring_gearbox_casing_thickness == wall
