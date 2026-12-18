"""INDSPG stage-1 ring housing: the part that sticks up above the rotor (step_above_rotor) is never
negative. A narrow stage-1 ring fits inside the rotor and has no step; before the fix its height went
negative and subtracted mass (the metal golden design: -0.4 mm, -1.9 g). Both material modes.
"""
import pytest

from test_metal_ring_mass import build_indspg


@pytest.mark.parametrize("material", ["3dp", "metal"])
def test_a_ring_inside_the_rotor_has_no_negative_step(material):
    a = build_indspg(material)
    a.rotor_height = 100          # far taller than any ring: the step formula is negative
    tall = a.getMassKG_3DP_stg1()
    a.rotor_height = 200          # more negative still: nothing changes if it is clamped at 0
    assert a.getMassKG_3DP_stg1() == tall


def test_a_ring_above_the_rotor_still_has_its_step():
    a = build_indspg("3dp")
    a.rotor_height = 0            # step formula positive: a taller rotor makes the step smaller
    low = a.getMassKG_3DP_stg1()
    a.rotor_height = 1
    assert a.getMassKG_3DP_stg1() < low
