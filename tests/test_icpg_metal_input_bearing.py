"""ICPG metal input bearing (ISSUES.md, "Metal: realistic values", E1): the bottom-casing (input)
bearing is the lightest catalogue bearing whose bore is within input_bearing_bore_slack_MM (3 mm) of the
request, not the smallest bore. On RO80 that is a thin 76.2 x 88.9 x 6.35 (70 g) instead of 75 x 95 x 10
(149 g), and the actuator is 3.65 mm narrower; RO100 keeps its 88.9 x 101.6 x 6.35. The mass still counts
two of them (ISSUES.md, ICPG E2: CAD check). 3D-printed mode keeps today's lookup (the golden baselines
check that bit for bit)."""
import pytest

from test_icpg_metal_case import build


def size(a):
    return (a.sun_bottom_casing_bearing_ID, a.sun_bottom_casing_bearing_OD,
            a.sun_bottom_casing_bearing_height, a.sun_bottom_casing_bearing_massKG)


@pytest.mark.parametrize("motor, material, bearing", [
    ("RO80", "3dp", (75, 95, 10, 0.149)),
    ("RO80", "metal", (76.2, 88.9, 6.35, 0.07)),
    ("RO100", "3dp", (88.9, 101.6, 6.35, 0.0816)),
    ("RO100", "metal", (88.9, 101.6, 6.35, 0.0816))])
def test_input_bearing_per_material(motor, material, bearing):
    assert size(build(material, motor)) == pytest.approx(bearing)


def test_thin_input_bearing_is_lighter_and_narrower():
    a = build("metal", "RO80")
    mass, width = a.getMassKG_3DP(), a.actuator_width
    a.design_params["input_bearing_bore_slack_MM"] = None
    assert a.getMassKG_3DP() > mass + 0.15 and a.actuator_width == pytest.approx(width + 3.65)
