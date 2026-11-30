"""IDSPG stage-2 ring housing: the step from the ring out to the output bearing's seat
(ring_bearing_step_volume) is never negative. When the seat (bearing OD + 2 x (nut wrench + 1.5)) is
smaller than the ring's outer diameter there is no step; before the fix its volume went negative and
subtracted mass (3dp golden RO100 20:1: -3.3 g; the metal golden design: -3.7 g). Both material modes.
"""
import math

import pytest

from test_metal_ring_mass import build_idspg


def housing_without_step_m3(a):
    """Stage-2 ring housing (aluminium in metal) when there is no step: the flange to the case and the
    output bearing's seat."""
    s2 = a.internaldoubleStagePlanetaryGearbox.Stage2
    ring_od = s2.Nr * s2.module + 2 * a.ring_radial_thickness
    case_od = a.Rotor_OD + 2 * a.motor_casing_thickness + 4 * a.standard_clearance_1_5mm
    seat_od = a.bearing2_OD + 2 * (a.a2_bearing_retainer_nut_wrench_size + a.standard_clearance_1_5mm)
    assert seat_od < ring_od                        # the golden design's seat is inside the ring
    flange = math.pi / 4 * (case_od ** 2 - ring_od ** 2) * a.a2_ring_gear_thickness_mounting_casing
    seat = math.pi / 4 * (seat_od ** 2 - a.bearing2_OD ** 2) * (a.bearing2_height + a.standard_clearance_1_5mm)
    return (flange + seat) * 1e-9


@pytest.mark.parametrize("material", ["3dp", "metal"])
def test_a_bearing_seat_inside_the_ring_has_no_negative_step(material):
    a = build_idspg(material)
    density = a.internaldoubleStagePlanetaryGearbox.densityStructure
    assert a.ring_housing_mass_stg2 == pytest.approx(housing_without_step_m3(a) * density, rel=1e-12)


def test_a_bearing_seat_outside_the_ring_still_has_its_step():
    a = build_idspg("3dp")
    a.a2_bearing_retainer_nut_wrench_size = 30      # seat outside the ring: positive step, grows with the seat
    big = a.getMassKG_3DP_stg2()
    a.a2_bearing_retainer_nut_wrench_size = 31
    assert a.getMassKG_3DP_stg2() > big
