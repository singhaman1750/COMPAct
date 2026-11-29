"""CPG metal plates (ISSUES.md, "Metal: realistic values", M3): secondary carrier 5 -> 3 mm
(aluminium) and sun hub 4 -> 3 mm (steel, part of the sun); the output bearing retainer stays 2 mm.
3D-printed mode keeps 5 / 4 / 2 mm (the golden baselines check that bit for bit).
"""
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

import gearbox_runner  # noqa: E402

# The CPG metal golden design (U8_Lite, 10:1): Ns, Np_b, Np_s, Nr, module, planets.
DESIGN = (21, 58, 35, 114, 0.5, 3)


def build(material):
    actuator, _ = gearbox_runner.build("cpg", "U8_Lite", material)
    gb = actuator.compoundPlanetaryGearbox
    Ns, Np_b, Np_s, Nr, module, n = DESIGN
    gb.setNs(Ns), gb.setNpBig(Np_b), gb.setNpSmall(Np_s), gb.setNr(Nr)
    gb.setModuleBig(module), gb.setModuleSmall(module), gb.setNumPlanet(n)
    actuator.updateFacewidth()
    actuator.setVariables()
    actuator.getMassKG_3DP()
    return actuator


@pytest.mark.parametrize("material, sec_carrier, sun_hub, retainer", [("3dp", 5, 4, 2), ("metal", 3, 3, 2)])
def test_plate_thicknesses_per_material(material, sec_carrier, sun_hub, retainer):
    a = build(material)
    assert (a.sec_carrier_thickness, a.sun_coupler_hub_thickness, a.bearing_retainer_thickness) \
        == (sec_carrier, sun_hub, retainer)
    # the housing step: secondary carrier + 2 x clearance_planet + sun hub + big planet - mounting surface
    assert a.case_dist == pytest.approx(sec_carrier + 2 * a.clearance_planet + sun_hub + a.fw_p_b
                                        - a.case_mounting_surface_height)
    # the sun runs past both planet gears and through the secondary carrier
    assert a.fw_s_used == pytest.approx(a.fw_p_s + a.fw_p_b + a.clearance_planet + sec_carrier
                                        + a.standard_clearance_1_5mm)


def test_metal_actuator_is_narrower_by_the_plates():
    # before M3 (5 mm carrier, 4 mm hub): 64.55 mm, 788 g
    a = build("metal")
    assert a.case_dist == pytest.approx(9.0)
    assert a.actuator_width == pytest.approx(64.55 - (5 - 3) - (4 - 3) - 1.5)   # M4's 2.5 mm base plate takes 1.5 mm more
    assert a.getMassKG_3DP() * 1000 == pytest.approx(701.2, abs=1)              # after M4 and M7
