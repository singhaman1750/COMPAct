"""ICPG metal main carrier (ISSUES.md, "Metal: realistic values", E4): a 4 mm aluminium plate plus a
2 mm bearing-seat ring over the output bearing's width, instead of a solid disk as thick as the bearing
(as WPG's carrier 6 -> 4 mm). Mass only: the actuator width and the gears do not change. 3D-printed mode
keeps the solid disk (carrier_plate_thickness null; the golden baselines check that bit for bit)."""
import math

import pytest

from test_icpg_metal_case import build


@pytest.mark.parametrize("material, plate", [("3dp", None), ("metal", 4)])
def test_carrier_plate_per_material(material, plate):
    assert build(material).carrier_plate_thickness == plate


def test_metal_carrier_is_a_plate_and_a_seat_ring():
    a = build("metal")
    solid = a.carrier_mass_kg
    r, h = a.bearing_ID / 2, a.bearing_height                       # RO100 10:1: 55 x 72 x 9 output bearing
    saved = math.pi * (h - 4) * (r - 2) ** 2 * 1e-9 * a.internalcompoundPlanetaryGearbox.densityStructure
    a.design_params["carrier_plate_thickness"] = None
    width = a.actuator_width
    a.getMassKG_3DP()
    assert a.carrier_mass_kg - solid == pytest.approx(saved, rel=1e-9)
    assert a.actuator_width == width
