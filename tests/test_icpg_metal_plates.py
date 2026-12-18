"""ICPG metal plates (ISSUES.md, "Metal: realistic values"). M3: the secondary carrier (machined
aluminium) 7 -> 3 mm; the sun hub 5 -> 4 mm (not 3: it keeps the thread length of the rotor screws, as
INCPG and INSSPG). Both shorten the sun and the actuator. 3D-printed mode keeps its values (the golden
baselines check that bit for bit)."""
import pytest

from test_icpg_metal_case import build


@pytest.mark.parametrize("material, sec_carrier, hub", [("3dp", 7, 5), ("metal", 3, 4)])
def test_secondary_carrier_and_sun_hub(material, sec_carrier, hub):
    a = build(material)
    assert (a.sec_carrier_thickness, a.sun_coupler_hub_thickness) == (sec_carrier, hub)


def test_thinner_plates_are_lighter_and_narrower():
    a = build("metal")
    mass, width = a.getMassKG_3DP(), a.actuator_width
    a.design_params.update(sec_carrier_thickness=7, sun_coupler_hub_thickness=5)
    assert a.getMassKG_3DP() > mass and a.actuator_width > width
