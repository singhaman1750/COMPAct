"""INSSPG metal plates and case (ISSUES.md, "Metal: realistic values"), both types. M3: the secondary
carrier (machined aluminium) 5 -> 3 mm; the sun hub stays 4 mm (a thinner hub makes the INSSPG sun
longer, and its countersunk M4 heads are 3 mm deep). 3D-printed mode keeps its values (the golden
baselines check that bit for bit)."""
import pytest

from test_insspg_metal_planet_bearing import TYPES, build


@pytest.mark.parametrize("gb", TYPES)
@pytest.mark.parametrize("material, sec_carrier, hub", [("3dp", 5, 4), ("metal", 3, 4)])
def test_secondary_carrier_and_sun_hub(gb, material, sec_carrier, hub):
    a = build(gb, material)
    assert (a.sec_carrier_thickness, a.sun_coupler_hub_thickness) == (sec_carrier, hub)


@pytest.mark.parametrize("gb", TYPES)
def test_thinner_secondary_carrier_is_lighter(gb):
    a = build(gb, "metal")
    thin = a.getMassKG_3DP()
    a.design_params["sec_carrier_thickness"] = 5.0
    a.setVariables()
    a.updateFacewidth()
    assert a.getMassKG_3DP() > thin
