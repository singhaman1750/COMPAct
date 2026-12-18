"""DSPG metal plates (ISSUES.md, "Metal: realistic values", M3), as in SSPG: both secondary carriers
(aluminium) 5 -> 3 mm and the sun hub (steel) 4 -> 3 mm; the output bearing retainers stay 2 mm.
3D-printed mode keeps 5 / 5 / 4 mm (the golden baselines check that bit for bit)."""
import pytest

from dspg_metal_design import build


@pytest.mark.parametrize("material, sec1, sec2, hub", [("3dp", 5, 5, 4), ("metal", 3, 3, 3)])
def test_plates(material, sec1, sec2, hub):
    a = build(material)
    assert (a.sec_carrier_thickness1, a.sec_carrier_thickness2, a.sun_coupler_hub_thickness1) == (sec1, sec2, hub)
    assert (a.bearing_retainer_thickness1, a.bearing_retainer_thickness2) == (2, 2)


def test_metal_actuator_is_5_mm_narrower_than_with_the_old_plates():
    a = build("metal")
    old = build("metal")
    old.design_params.update(sec_carrier_thickness1=5, sec_carrier_thickness2=5, sun_coupler_hub_thickness1=4)
    old.setVariables(), old.updateFacewidth(), old.getMassKG_3DP()
    # stage 1: secondary carrier 2 + sun hub 1; stage 2: secondary carrier 2
    assert old.actuator_width - a.actuator_width == pytest.approx(5)
    assert old.getMassKG_3DP() > a.getMassKG_3DP()
