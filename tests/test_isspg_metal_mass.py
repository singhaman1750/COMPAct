"""ISSPG metal weight reduction (docs/metal_isspg_mass.md), both variants. Shapes with no CAD (metal writes
none) are modelling assumptions on the mass only; 3D-printed mode keeps today's values (the golden baselines
check that bit for bit).
"""
import math
import os
import tempfile

import pytest

import gearbox_runner

TYPES = ("isspg_inside", "isspg_compact")
DESIGN = (24, 54, 132, 0.5, 3)          # RO100 6.5:1 golden set: Ns, Np, Nr, module, planets


def build(gb, material, motor="RO100", design=DESIGN):
    os.environ.setdefault("COMPACT_CAD_DIR", tempfile.mkdtemp())
    a, _ = gearbox_runner.build(gb, motor, material)
    Ns, Np, Nr, module, n = design
    g = a.planetaryGearbox
    g.setNs(Ns), g.setNp(Np), g.setNr(Nr), g.setModule(module), g.setNumPlanet(n)
    a.updateFacewidth()
    a.getMassKG_3DP()
    return a


# ---- X5: carrier fill as a tube ------------------------------------------------------------------
@pytest.mark.parametrize("gb", TYPES)
def test_metal_carrier_fill_is_a_tube(gb):
    a = build(gb, "metal")
    assert a.carrier_fill_wall_mm == 3.0
    assert a.carrier_thickness_mid > a.carrier_thickness_mid_min      # RO100: the ring hub is at its minimum
    solid = a.carrier_mass
    a.design_params = {**a.design_params, "carrier_fill_wall_mm": None}   # setVariables() re-reads it
    a.getMassKG_3DP()
    g = a.planetaryGearbox
    od = g.module * (g.Ns + g.Np) + a.planet_pin_socket_head_dia + 2 * a.standard_clearance_1_5mm
    fill = a.carrier_thickness_mid - a.carrier_thickness_mid_min
    cut = math.pi / 4 * ((od - 6) ** 2 - a.sun1_bearing_OD ** 2) * fill * 1e-9 * g.densityStructure
    assert solid == pytest.approx(a.carrier_mass - cut, rel=1e-9)


@pytest.mark.parametrize("gb", TYPES)
def test_3dp_carrier_fill_stays_solid(gb):
    assert build(gb, "3dp").carrier_fill_wall_mm is None


# ---- X2 (inside): lightest input bearing within 3 mm of the bore; B5: masses of the chosen bearings ----
@pytest.mark.parametrize("material, bearing, grams", [("3dp", (75, 95, 10), 149), ("metal", (76.2, 88.9, 6.35), 70)])
def test_inside_input_bearing_ro80(material, bearing, grams):
    a = build("isspg_inside", material, motor="RO80", design=(23, 34, 91, 0.5, 3))   # needs a 75 mm bore
    assert (a.input_bearing_ID, a.input_bearing_OD, a.input_bearing_width) == bearing
    assert a.input_bearing_mass * 1000 == pytest.approx(grams)
    assert a.sun_hub_dia == bearing[0]


@pytest.mark.parametrize("gb", TYPES)
@pytest.mark.parametrize("material", ["3dp", "metal"])
def test_bearing_masses_are_the_chosen_bearings(gb, material):
    a = build(gb, material)
    assert a.output_bearing_mass == a.output_bearing_mass_selected
    assert a.sun2_bearing_mass == a.sun2_bearing_mass_selected
    if gb == "isspg_inside":
        assert a.input_bearing_mass == a.input_bearing_mass_selected


# ---- M1 option C1: one MR128 (8 x 12 x 3.5 mm) per planet, rim check -------------------------------
@pytest.mark.parametrize("gb", TYPES)
@pytest.mark.parametrize("material, per_planet, min_width", [("3dp", 2, 8.0), ("metal", 1, 3.5)])
def test_planet_bearings_and_smallest_width(gb, material, per_planet, min_width):
    a = build(gb, material, motor="RO80", design=(23, 34, 91, 0.5, 3))
    assert a.planet_bearings_per_planet == per_planet
    assert a.planet_bearing_combined_mass == pytest.approx(3 * per_planet * 0.001)
    assert a.planetaryGearbox.fwPlanetMM >= min_width
    if material == "metal":
        assert a.planetaryGearbox.fwPlanetMM < 8.0          # RO80: the 3.6 mm stress width, below the two-bearing floor


@pytest.mark.parametrize("gb", TYPES)
@pytest.mark.parametrize("Np, holds", [(32, True), (31, False)])
def test_metal_planets_must_hold_their_bearing(gb, Np, holds):
    # root circle 0.5 x (Np - 2.5) >= 12 mm bearing + 2 x 1.2 x 2.25 x 0.5 mm rim (14.7 mm)
    g = build(gb, "metal").planetaryGearbox
    g.setNp(Np)
    assert g.planetHoldsBearingConstraint() is holds


@pytest.mark.parametrize("gb", TYPES)
def test_3dp_planet_rims_are_not_checked(gb):
    g = build(gb, "3dp").planetaryGearbox
    g.setNp(28)
    assert g.planetHoldsBearingConstraint()


# ---- M7: ring wall from the rim rule, ring-fits check --------------------------------------------
@pytest.mark.parametrize("gb", TYPES)
@pytest.mark.parametrize("material, module, wall", [("3dp", 0.5, 3.5), ("3dp", 1.0, 4.0),
                                                     ("metal", 0.5, 3.0), ("metal", 1.0, 3.95)])
def test_ring_wall(gb, material, module, wall):
    g = build(gb, material).planetaryGearbox
    g.setModule(module)
    assert g.getRingWallMM() == pytest.approx(wall)


@pytest.mark.parametrize("gb", TYPES)
@pytest.mark.parametrize("Nr, fits", [(136, True), (138, False)])
def test_metal_ring_fits_the_stator_bore(gb, Nr, fits):
    a = build(gb, "metal")                           # RO100: 74 mm stator bore; m0.5: 0.5 x Nr + 2 x 3 mm
    a.planetaryGearbox.setNr(Nr)
    assert a.maxRingGearOD() is fits


# ---- X3: sun hub as a 3 mm web + rim -------------------------------------------------------------
def hub_g(a, web):
    """The aluminium hub (grams) with the web on or off (sun_hub_mass also holds the inside magnet holder)."""
    a.design_params = {**a.design_params, "sun_hub_web_thickness": web}
    a.getMassKG_3DP()
    return a.sun_hub_mass * 1000


@pytest.mark.parametrize("gb, saved_g", [("isspg_inside", 63.0), ("isspg_compact", 43.8)])
def test_metal_sun_hub_web_and_rim(gb, saved_g):
    a = build(gb, "metal")
    assert a.sun_hub_web_thickness == 3.0
    D, T, w = a.sun_hub_dia, a.sun_coupler_hub_thickness, 3.0
    web_rim = math.pi / 4 * (D ** 2 * w + (D ** 2 - (D - 2 * w) ** 2) * (T - w))
    with_web, solid = hub_g(a, 3.0), hub_g(a, None)
    assert solid - with_web == pytest.approx(saved_g, abs=0.5)
    if gb == "isspg_inside":           # web + rim, and the bolt hole over the rest given back
        recess = math.pi / 4 * ((a.sun2_bearing_OD + 15) ** 2 - a.sun2_bearing_ID ** 2) * (T - 3)
        bolt = math.pi / 4 * a.sun_central_bolt_dia ** 2 * (T - w)
        cut = math.pi / 4 * D ** 2 * T - recess - web_rim - bolt
        assert solid - with_web == pytest.approx(cut * 1e-9 * 2700 * 1000, rel=1e-9)


@pytest.mark.parametrize("gb", TYPES)
def test_3dp_sun_hub_stays_solid(gb):
    assert build(gb, "3dp").sun_hub_web_thickness is None


# ---- X4 (inside): input-bearing seat as a 3 mm ring ----------------------------------------------
def test_inside_metal_input_bearing_seat_ring():
    a = build("isspg_inside", "metal")
    assert a.input_bearing_seat_wall_mm == 3.0
    ring = a.Motor_case_mass
    a.design_params = {**a.design_params, "input_bearing_seat_wall_mm": None}
    a.getMassKG_3DP()
    case_ID = a.motor_OD + 2 * a.clearance_motor_and_case
    od = a.input_bearing_OD + 6
    cut = math.pi / 4 * (case_ID ** 2 - od ** 2) * (a.input_bearing_width + a.bearing_step_width) * 1e-9 * 2700
    assert a.Motor_case_mass - ring == pytest.approx(cut, rel=1e-9)


def test_inside_3dp_input_bearing_seat_is_solid():
    assert build("isspg_inside", "3dp").input_bearing_seat_wall_mm is None


# ---- B1 (both modes): the output-bearing holder's volume is never negative ------------------------
@pytest.mark.parametrize("gb", TYPES)
@pytest.mark.parametrize("material", ["3dp", "metal"])
def test_output_bearing_holder_is_not_negative_ro80(gb, material):
    # RO80: a 40 x 50 mm output bearing in a 49 mm holder bore; the holder counts nothing (it was negative), so the
    # ring piece is the ring out to the stator bore + the stator tube + the ring hub
    a = build(gb, material, motor="RO80", design=(23, 34, 91, 0.5, 3))
    assert a.stator_ID - 2 * a.ring_stator_case_thickness < a.output_bearing_OD
    g = a.planetaryGearbox
    pcd = g.Nr * g.module
    ring_fw = g.fwRingMM + (a.clearance_planet if gb == "isspg_compact" else 0)
    ring_and_tube = (math.pi / 4 * (a.stator_ID ** 2 - pcd ** 2) * ring_fw
                     + math.pi / 4 * (a.stator_ID ** 2 - (a.stator_ID - 2 * a.ring_stator_case_thickness) ** 2)
                     * (a.motor_height - a.fw_s_used if gb == "isspg_inside" else
                        a.motor_height - (g.fwPlanetMM + a.sec_carrier_thickness + a.clearance_planet))
                     + math.pi / 4 * ((a.stator_hole_PCD + 2 * a.ring_hub_offset_stator_hole_PCD) ** 2
                                      - (a.stator_ID - 2 * a.ring_stator_case_thickness) ** 2) * a.ring_hub_thickness)
    housing = a.ring_mass - a.ring_gear_steel_mass
    steel_vol = a.ring_gear_steel_mass / g.densityGears
    assert housing == pytest.approx((ring_and_tube * 1e-9 - steel_vol) * g.densityStructure, rel=1e-9)
