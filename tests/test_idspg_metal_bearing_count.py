"""IDSPG (ISSUES bug 7): each stage's bearings are counted once. bearing_mass_stg1/2 already hold the
sun-shaft and planet bearings; the stage totals used to add them a second time (3dp golden -24 g).
Both material modes."""
import pytest

from test_metal_ring_mass import build_idspg


@pytest.mark.parametrize("material", ["3dp", "metal"])
def test_each_stage_counts_its_bearings_once(material):
    a = build_idspg(material)
    n1 = a.internaldoubleStagePlanetaryGearbox.Stage1.numPlanet
    n2 = a.internaldoubleStagePlanetaryGearbox.Stage2.numPlanet
    stage1 = (a.motorMassKG + a.ring_gear_mass_stg1 + a.motor_casing_mass_stg1 + a.carrier_mass_stg1
              + a.sun_mass_stg1 + a.sec_carrier_mass_stg1 + a.planet_mass_stg1 * n1
              + a.bearing_mass_stg1 + a.bearing_retainer_mass_stg1)
    stage2 = (a.ring_gear_mass_stg2 + a.carrier_mass_stg2 + a.sec_carrier_mass_stg2 + a.planet_mass_stg2 * n2
              + a.bearing_mass_stg2 + a.bearing_retainer_mass_stg2)
    assert a.getMassKG_3DP_stg1() == pytest.approx(stage1, rel=1e-12)
    assert a.getMassKG_3DP_stg2() == pytest.approx(stage2, rel=1e-12)
    # bearing_mass holds the output bearing, the sun-shaft bearing and the planet bearings
    assert a.bearing_mass_stg2 > a.sun_shaft_bearing_mass_stg2 + a.planet_bearing_combined_mass_stg2
