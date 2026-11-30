"""INCPG metal plates and case (ISSUES.md, "Metal: realistic values"), both variants. M3: the secondary
carrier (machined aluminium) 6 -> 3 mm; the aluminium sun hub 5 -> 4 mm (the rotor hub's M4 screws thread
into it). 3D-printed mode keeps its values (the golden baselines check that bit for bit)."""
import pytest

from test_incpg_metal_planet_bearing import TYPES, build


@pytest.mark.parametrize("gb", TYPES)
@pytest.mark.parametrize("material, sec_carrier, hub", [("3dp", 6, 5), ("metal", 3, 4)])
def test_secondary_carrier_and_sun_hub(gb, material, sec_carrier, hub):
    a = build(gb, material)
    assert (a.sec_carrier_thickness, a.sun_coupler_hub_thickness) == (sec_carrier, hub)


@pytest.mark.parametrize("gb", TYPES)
def test_thinner_secondary_carrier_is_lighter_and_narrower(gb):
    a = build(gb, "metal")
    thin, width = a.getMassKG_3DP(), a.actuator_width
    a.design_params["sec_carrier_thickness"] = 6.0
    a.setVariables()
    a.updateFacewidth()
    assert a.getMassKG_3DP() > thin and a.actuator_width == pytest.approx(width + 3)
