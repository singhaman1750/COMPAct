"""INWPG metal output bearing (docs/metal_inwpg_mass.md, option T), both variants: the bearing round the small
ring is the lightest catalogue bearing whose bore is at most output_bearing_bore_slack_MM (11 mm) over the
required bore (lightest_bearing_by_id). On RI100 that is the thin 76.2 x 88.9 x 6.35 mm (70 g) instead of
70 x 90 x 10 (134 g); the sleeve between the ring and the bearing grows with it. 3dp keeps the smallest bore.
"""
import pytest

from test_inwpg_metal_planet_bearing import TYPES, build


@pytest.mark.parametrize("gb", TYPES)
@pytest.mark.parametrize("material, bearing, grams", [("3dp", (70, 90, 10), 134), ("metal", (76.2, 88.9, 6.35), 70)])
def test_output_bearing(gb, material, bearing, grams):
    a = build(gb, material)
    if material == "3dp" and gb == "inwpg_independent":
        bearing, grams = (75, 95, 10), 149        # 3dp walls on the 63/35/28 m0.5 set
    assert (a.output_bearing_ID, a.output_bearing_OD, a.output_bearing_width) == bearing
    assert a.output_bearing_mass == pytest.approx(grams / 1000)
