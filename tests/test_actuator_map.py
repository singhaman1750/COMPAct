"""Actuator map (tools/actuator_map): its sweep must give exactly what the plain optimiser gives,
and its width / diameter formulas must keep matching the Onshape measurements.

Both use the golden baselines (tests/golden/baselines), which hold the plain optimiser's output:
the CAD files and results CSV of each golden case.
"""
import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tests" / "golden"))

from golden import BASELINE_DIR, named_values, values_match  # noqa: E402
from tools.actuator_map.case import parse_cad_vars, run_case  # noqa: E402
from tools.actuator_map.geometry import geometry  # noqa: E402
from tools.actuator_map.sweep import parse_ratios, types_for  # noqa: E402


def baseline(case_name):
    return json.loads((BASELINE_DIR / f"{case_name}.json").read_text(encoding="utf-8"))


def baseline_cad_vars(b):
    (text,) = [t for p, t in b["cad_files"].items() if p.endswith(f"{b['gb_type']}_equations_onshape.txt")]
    return parse_cad_vars(text)


def baseline_csv_values(b):
    (text,) = [t for p, t in b["results_files"].items() if "_Motor_Params" not in p]
    return named_values(text)


# ---- the sweep reproduces the plain optimiser ---------------------------------------------------
# Fast cases: a framed type, two capped ones (ISSPG, ICPG) and INSSPG (two CSV files). All 58
# golden cases matched when the tool was written (2026-10-29).
SWEEP_CASES = ["sspg__U8_Lite__6.5", "isspg_inside__RO100__6.5", "insspg_type_2__RI100__6.5", "icpg__RO100__10"]


@pytest.mark.parametrize("case_name", SWEEP_CASES)
def test_sweep_case_equals_the_plain_optimiser(case_name):
    b = baseline(case_name)
    r = run_case(b["gb_type"], b["motor"], b["gear_ratio"], b.get("material", "3dp"))
    assert r["feasible"] and r["same_cad_file"]
    # Baselines were recorded on Windows; other platforms (CI runs Linux) can differ in the last
    # floating-point digit, so values are compared with the golden check's tolerance (values_match).
    assert values_match(b["opt_parameters"], r["opt_parameters"])
    expected_vars = baseline_cad_vars(b)
    assert expected_vars.keys() == r["cad_vars"].keys()
    assert values_match(expected_vars, r["cad_vars"]),         [k for k in expected_vars if not values_match(expected_vars[k], r["cad_vars"][k])]
    csv = baseline_csv_values(b)
    assert values_match(float(csv["gearRatio"]), r["gear_ratio"])
    # the CSV keeps 3 decimals; allow a last-digit rounding difference
    assert float(csv["mass"]) == pytest.approx(r["mass_kg"], abs=1e-3)
    assert float(csv["eff"]) == pytest.approx(r["efficiency"], abs=1e-3)
    if "Torque_carried_fraction" in csv:
        assert values_match(float(csv["Torque_carried_fraction"]), r["torque_carried_fraction"])


def test_sweep_records_the_planet_bearing_load():
    # SSPG metal (one MR128, C0r 270 N): the U8_Lite 6.5:1 design's pin load is about 300 N, so it is
    # recorded as overloaded (no warning is printed in a sweep); 3dp is not checked
    metal = run_case("sspg", "U8_Lite", 6.5, "metal")
    assert 280 < metal["planet_pin_load_N"] < 320 and metal["planet_bearing_C0r_N"] == 270
    assert metal["planet_bearing_overloaded"] is True
    pla = run_case("sspg", "U8_Lite", 6.5, "3dp")
    assert (pla["planet_pin_load_N"], pla["planet_bearing_C0r_N"], pla["planet_bearing_overloaded"]) == (None, None, None)


def test_no_design_is_reported_not_raised():
    # ISSPG finds no design with RO60 (golden baseline has none either)
    r = run_case("isspg_inside", "RO60", 6.5)
    assert r["feasible"] is False and r["error"] is None


# ---- width and diameter match Onshape -----------------------------------------------------------
# Measured in Onshape "Assembly 1" (2026-10-29) on exactly the golden designs:
# (width_body, width_with_driver, dia_body, dia_widest) in mm; None = not measured.
# Framed types: diameters from the Onshape sketch rules, SSPG width measured.
ONSHAPE_MM = {
    "isspg_inside__RO100__6.5":       (63.90, 72.90, 126.5, 139.11),
    "isspg_compact__RO100__6.5":      (67.40, 71.90, 126.5, 139.11),
    "icpg__RO100__10":                (66.80, 75.80, 125.5, 138.59),
    "idspg__RO100__20":               (103.64, 110.00, 126.5, 146.5),
    "insspg_type_1__RI100__6.5":      (69.56, 77.56, 111.0, 123.0),
    "insspg_type_2__RI100__6.5":      (63.59, 72.59, 111.0, 123.0),
    "incpg_dependent__RI100__10":     (96.27, 105.27, 112.0, 124.0),
    "incpg_independent__RI100__10":   (96.42, 105.42, 111.0, 123.0),
    "inwpg_dependent__RI100__20":     (100.25, None, None, None),
    "inwpg_independent__RI100__20":   (110.25, None, None, None),
    "indspg__RI100__20":              (74.64, 81.01, 111.0, 123.0),
    "sspg__U8_Lite__6.5":             (None, 75.62, 102.1, 113.6),
    "cpg__U8_Lite__10":               (None, None, 102.1, 113.6),
    "wpg__U8_Lite__20":               (None, None, 111.0, 113.6),
    "dspg__U8_Lite__20":              (None, None, 106.0, 113.6),
}


@pytest.mark.parametrize("case_name", sorted(ONSHAPE_MM))
def test_geometry_matches_onshape(case_name):
    # the designs measured in Onshape, frozen in tests/pinned_designs/ (golden baselines can move on)
    b = json.loads((Path(__file__).resolve().parent / "pinned_designs" / f"{case_name}.json").read_text(encoding="utf-8"))
    code_width = baseline_csv_values(b).get("Actuator_width")
    g = geometry(b["gb_type"], baseline_cad_vars(b), code_width and float(code_width))
    keys = ("width_body_mm", "width_with_driver_mm", "dia_body_mm", "dia_widest_mm")
    for key, measured in zip(keys, ONSHAPE_MM[case_name]):
        if measured is not None:
            assert g[key] == pytest.approx(measured, abs=0.02), key
    assert g["geometry_notes"] == []


# ---- small helpers --------------------------------------------------------------------------------

def test_ratio_grid():
    assert parse_ratios("4:6:0.5") == [4, 4.5, 5, 5.5, 6]
    assert parse_ratios("6.5 10") == [6.5, 10]


def test_each_motor_type_gets_its_gearbox_types():
    assert types_for("framed_outrunner") == ["sspg", "cpg", "wpg", "dspg"]
    assert set(types_for("frameless_outrunner")) == {"isspg_inside", "isspg_compact", "icpg", "idspg"}
    assert len(types_for("frameless_inrunner")) == 7


# ---- the map table (tools/actuator_map/table.py) ----------------------------------------------

from tools.actuator_map.table import GEAR_VARS, build_rows, summary  # noqa: E402

MOTOR = {"type": "frameless_outrunner",
         "electrical": {"kv_rpm_per_V": 50, "peak_torque_Nm": 12.0, "peak_current_A": 62.0, "rated_torque_Nm": 4.0,
                        "no_load_speed_rpm": 2400.0, "rated_speed_rpm": 2000.0, "resistance_ohm": 0.143},
         "mass_kg": 0.71, "geometry": {"motor_OD": 113.5, "motor_height": 36.2},
         "mechanical": {"rotor_inertia_kgm2": 1e-3, "rotor_inertia_basis": "datasheet"}}
GAINS_FOR_TABLE = {"K_Mass": 1, "K_Eff": -2, "K_Width": 0.2, "K_torque_shortfall": 10, "K_Width_real": 0.05}


def fake_case(gb_type, ratio, cost, fraction=1.0, width_drv=80.0, mass=1.0, eff=0.9, notes=()):
    return {"gb_type": gb_type, "motor": "M", "material": "3dp", "ratio_requested": ratio, "feasible": True,
            "error": None, "gear_ratio": ratio, "cost": cost, "mass_kg": mass, "efficiency": eff,
            "torque_carried_fraction": fraction, "width_body_mm": width_drv - 9, "width_with_driver_mm": width_drv,
            "dia_body_mm": 120.0, "dia_widest_mm": 130.0, "geometry_notes": list(notes), "commit": "abc",
            "cad_vars": {"Ns": 20, "Np": 40, "Nr": 100, "module": 0.5, "num_planet": 3,
                         "Np_b": 40, "Np_s": 30, "a1_Ns": 20, "a1_Np": 30, "a1_Nr": 80, "a1_module": 0.5,
                         "a1_num_planet": 3, "a2_Ns": 25, "a2_Np": 35, "a2_Nr": 95, "a2_module": 0.8,
                         "a2_num_planet": 4}}


def test_table_formulas_and_capped_derating():
    capped = fake_case("isspg_inside", 6.0, cost=5.0, fraction=0.5, width_drv=70.0)
    (row,) = build_rows([capped], motors={"M": MOTOR}, gains=GAINS_FOR_TABLE)
    assert row["peak_torque_out_Nm"] == pytest.approx(12.0 * 6 * 0.9 * 0.5)
    # gears carry 0.5 x 12 = 6 N m >= rated 4, so the rated torque is not reduced
    assert row["rated_torque_out_Nm"] == pytest.approx(4.0 * 6 * 0.9)
    assert row["no_load_speed_out_rpm"] == pytest.approx(400.0)
    assert row["rated_speed_out_rad_s"] == pytest.approx(2000 * 2 * 3.141592653589793 / 60 / 6)
    assert row["reflected_inertia_kgm2"] == pytest.approx(36e-3)
    assert row["width_with_driver_m"] == pytest.approx(0.070)
    assert row["real_width_score"] == pytest.approx(1.0 - 2 * 0.9 + 0.05 * 70 + 0 + 10 * 0.5)
    assert row["torque_capped"] and row["best_by_compact_cost"] and row["best_by_real_width"]
    # capped below the rated torque: 0.25 x 12 = 3 N m < 4
    (low,) = build_rows([fake_case("isspg_inside", 6.0, cost=5.0, fraction=0.25)], {"M": MOTOR}, GAINS_FOR_TABLE)
    assert low["rated_torque_out_Nm"] == pytest.approx(3.0 * 6 * 0.9)


def test_table_best_rows_cad_flags_and_gear_columns():
    cases = [fake_case("idspg", 10.0, cost=3.0, width_drv=120.0),   # lowest compact cost, long
             fake_case("icpg", 10.0, cost=4.0, width_drv=70.0, notes=["approx"]),  # shorter: wins real width
             {**fake_case("isspg_inside", 10.0, cost=9.0), "feasible": False, "error": None}]
    rows = {r["gb_type"]: r for r in build_rows(cases, {"M": MOTOR}, GAINS_FOR_TABLE)}
    assert set(rows) == {"idspg", "icpg"}  # no-design cases are not rows
    assert rows["idspg"]["best_by_compact_cost"] and not rows["icpg"]["best_by_compact_cost"]
    assert rows["icpg"]["best_by_real_width"] and not rows["idspg"]["best_by_real_width"]
    assert rows["idspg"]["cad_issues"] == "CAD6" and rows["icpg"]["cad_issues"] == ""
    assert rows["icpg"]["geometry_approx"] and not rows["idspg"]["geometry_approx"]
    assert (rows["idspg"]["ns"], rows["idspg"]["ns_2"], rows["idspg"]["n_planets_2"], rows["idspg"]["module_2"]) == (20, 25, 4, 0.8)
    assert (rows["icpg"]["np"], rows["icpg"]["np_small"], rows["icpg"]["ns_2"]) == (40, 30, None)
    text = summary(cases, list(rows.values()))
    assert "10 idspg" in text and "10 icpg" in text and "| isspg_inside | 3dp | 1 | 0 |" in text


def test_every_gearbox_type_has_gear_columns():
    import gearbox_runner
    assert set(GEAR_VARS) == set(gearbox_runner.GEARBOXES)


def test_best_needs_80_percent_torque_unless_nothing_has_it():
    # capped 70 % design scores best but can't win while an 85 % one exists
    cases = [fake_case("isspg_inside", 5.0, cost=1.0, fraction=0.70, width_drv=60.0),
             fake_case("icpg", 5.0, cost=2.0, fraction=0.85, width_drv=75.0),
             # ratio 6: nothing reaches 80 %, so the best of all is given and the group is flagged
             fake_case("isspg_inside", 6.0, cost=1.0, fraction=0.55),
             fake_case("icpg", 6.0, cost=2.0, fraction=0.50)]
    rows = build_rows(cases, {"M": MOTOR}, GAINS_FOR_TABLE)
    best5 = [r["gb_type"] for r in rows if r["ratio_requested"] == 5.0 and r["best_by_real_width"]]
    best6 = [r for r in rows if r["ratio_requested"] == 6.0 and r["best_by_compact_cost"]]
    assert best5 == ["icpg"]
    assert [r["gb_type"] for r in best6] == ["isspg_inside"]
    assert all(r["no_full_torque_design"] for r in rows if r["ratio_requested"] == 6.0)
    assert not any(r["no_full_torque_design"] for r in rows if r["ratio_requested"] == 5.0)


def test_near_best_lists_types_within_2_percent():
    cases = [fake_case("dspg", 20.0, cost=3.00), fake_case("wpg", 20.0, cost=3.05),   # 1.7 % worse: near
             fake_case("cpg", 20.0, cost=3.20)]                                         # 6.7 % worse: not
    rows = build_rows(cases, {"M": MOTOR}, GAINS_FOR_TABLE)
    assert {r["near_best_compact"] for r in rows} == {"dspg wpg"}


# ---- fits over the gear ratio (tools/actuator_map/fit.py) -------------------------------------

import numpy as np  # noqa: E402

from tools.actuator_map.fit import best_type, evaluate, fit_quantity, switch_points, valid_intervals  # noqa: E402


def test_fit_picks_the_lowest_degree_that_fits():
    x = np.arange(4, 31, 1.0)
    quad = fit_quantity(x, 1 + 0.5 * x + 0.02 * x ** 2)
    (piece,) = quad["pieces"]
    assert piece["degree"] == 2 and np.allclose(piece["coef"], [1, 0.5, 0.02]) and quad["breaks"] == []
    assert fit_quantity(x, np.full_like(x, 0.1))["pieces"][0]["degree"] == 0
    # 4 points allow at most a straight line (no bending through every point)
    assert fit_quantity([4, 5, 6, 7], [0.49, 0.55, 0.60, 0.58])["pieces"][0]["degree"] <= 1


def test_fit_splits_at_a_real_jump_but_not_at_a_lone_outlier():
    x = np.arange(10, 31, 1.0)
    y = np.where(x < 26, 66.5 + 0.74 * x, 10.6 + 3.6 * x)   # INDSPG-like length: jumps between 25 and 26
    f = fit_quantity(x, y)
    assert f["breaks"] == [25.5] and len(f["pieces"]) == 2 and f["max_rel"] < 1e-9
    assert evaluate(f, 25.0) == pytest.approx(66.5 + 0.74 * 25)
    assert evaluate(f, 27.0) == pytest.approx(10.6 + 3.6 * 27)
    spike = np.full_like(x, 1.0)
    spike[8] = 1.3                                            # one odd design: scatter, no split
    assert fit_quantity(x, spike)["breaks"] == []


def test_valid_intervals_follow_gaps_and_requested_ratios():
    # designs at requested 4-6 and 9-10 (none at 7, 8); real ratio 9.9 for request 10
    pts = [(4, 4.0), (5, 5.0), (6, 6.1), (9, 9.0), (10, 9.9)]
    assert valid_intervals(pts, 1.0) == [[4.0, 6.1], [9.0, 10.0]]


def _type(mass, width_mm=80.0, fraction=1.0, lo=4.0, hi=30.0):
    def q(coef):
        return {"pieces": [{"from": lo, "coef": coef, "degree": len(coef) - 1}], "breaks": []}
    return {"valid_intervals": [[lo, hi]],
            "quantities": {"mass_kg": q(mass), "efficiency": q([0.9]), "width_with_driver_m": q([width_mm / 1000]),
                           "torque_carried_fraction": q([fraction]), "compact_cost": q(mass)}}


def test_switch_where_fitted_scores_cross():
    # same efficiency and width: the score difference is the mass difference, equal at ratio 10
    types = {"cpg": _type([1.0, 0.1]), "dspg": _type([2.0])}
    intervals, switches = switch_points(types, GAINS_FOR_TABLE, 4.0, 30.0)
    assert [iv[2] for iv in intervals] == ["cpg", "dspg"]
    assert switches[0]["ratio"] == pytest.approx(10.0, abs=1e-3)


def test_best_between_grid_points_uses_the_80_percent_rule():
    types = {"isspg_inside": _type([0.5], fraction=0.6), "icpg": _type([1.5], fraction=0.9)}
    assert best_type(types, 6.3, GAINS_FOR_TABLE) == "icpg"          # 60 % can't win while 90 % exists
    only_capped = {"isspg_inside": _type([0.5], fraction=0.6), "icpg": _type([1.5], fraction=0.5)}
    assert best_type(only_capped, 6.3, GAINS_FOR_TABLE) == "isspg_inside"
    assert best_type(types, 31.0, GAINS_FOR_TABLE) is None             # outside every valid range


# ---- the interface (tools/actuator_map/map.py) ------------------------------------------------

import ast  # noqa: E402

from tools.actuator_map.fit import build_fits, make_meta  # noqa: E402
from tools.actuator_map.map import ActuatorMap  # noqa: E402


@pytest.fixture()
def small_map(tmp_path):
    """A map from hand-made designs: a light short type at low ratios, a heavier one that wins later,
    and a capped type that scores best but carries only 50 %."""
    cases = []
    for r in range(4, 13):
        cases.append(fake_case("icpg", float(r), cost=1.0, mass=0.6 + 0.08 * r, width_drv=60 + 4 * r, eff=0.95 - 0.002 * r))
        cases.append(fake_case("idspg", float(r), cost=1.5, mass=1.0 + 0.02 * r, width_drv=85 + 1 * r, eff=0.92))
    for r in range(4, 8):
        cases.append(fake_case("isspg_inside", float(r), cost=0.5, fraction=0.5, mass=0.4, width_drv=50, eff=0.96))
    rows = build_rows(cases, {"M": MOTOR}, GAINS_FOR_TABLE)
    fits = build_fits(rows, 1.0, GAINS_FOR_TABLE)
    meta = make_meta("test", "abc", GAINS_FOR_TABLE, 1.0, ["M"], motors={"M": MOTOR})
    (tmp_path / "fits.json").write_text(json.dumps({"meta": meta, "motors": fits}))
    return ActuatorMap(tmp_path), rows


def test_interface_interp_reproduces_the_table_at_a_design(small_map):
    amap, rows = small_map
    row = next(r for r in rows if r["gb_type"] == "idspg" and r["ratio_requested"] == 9.0)
    a = amap.actuator("M", 9.0, "3dp", gb_type="idspg", method="interp")
    for attr, col in (("mass", "mass_kg"), ("width", "width_with_driver_m"), ("efficiency", "efficiency"),
                      ("peak_torque", "peak_torque_out_Nm"), ("rated_torque", "rated_torque_out_Nm"),
                      ("no_load_speed", "no_load_speed_out_rad_s"), ("reflected_inertia", "reflected_inertia_kgm2")):
        assert getattr(a, attr) == pytest.approx(row[col]), attr


def test_interface_best_type_80_percent_rule_and_limits(small_map):
    amap, _ = small_map
    # the 50 % ISSPG has the lowest score at 5 but can't win while full-torque types exist
    a = amap.actuator("M", 5.0, "3dp")
    assert a.gb_type != "isspg_inside" and not a.flags["no_full_torque_design"]
    assert amap.actuator("M", 5.0, "3dp", types=["isspg_inside"]).flags["no_full_torque_design"]
    assert amap.actuator("M", 5.0, "3dp").gb_type == "icpg"     # short and light at low ratios
    assert amap.actuator("M", 12.0, "3dp").gb_type == "idspg"   # icpg grows long and heavy
    forced = amap.actuator("M", 12.0, "3dp", gb_type="icpg")
    assert forced.gb_type == "icpg" and not forced.flags["best"]
    with pytest.raises(ValueError):
        amap.actuator("M", 13.5, "3dp")                          # outside the swept range
    with pytest.raises(ValueError):
        amap.actuator("M", 10.0, "3dp", gb_type="isspg_inside")  # that type stops at 7


def test_planet_bearing_overload_reaches_the_table_and_the_map_flags(tmp_path):
    cases = [{**fake_case("icpg", float(r), cost=1.0), "planet_pin_load_N": 100.0 * r, "planet_bearing_C0r_N": 500,
              "planet_bearing_overloaded": 100.0 * r > 500} for r in range(4, 11)]
    cases.append(fake_case("idspg", 8.0, cost=2.0))                  # old case files have no such keys
    rows = build_rows(cases, {"M": MOTOR}, GAINS_FOR_TABLE)
    by = {(r["gb_type"], r["ratio_requested"]): r for r in rows}
    assert by[("icpg", 6.0)]["planet_pin_load_N"] == 600 and by[("icpg", 6.0)]["planet_bearing_overloaded"]
    assert by[("icpg", 5.0)]["planet_bearing_overloaded"] is False
    assert by[("idspg", 8.0)]["planet_pin_load_N"] is None and by[("idspg", 8.0)]["planet_bearing_overloaded"] is None
    fits = build_fits(rows, 1.0, GAINS_FOR_TABLE)
    assert fits["M"]["3dp"]["types"]["icpg"]["planet_bearing_overloaded_ratios"] == [6.0, 7.0, 8.0, 9.0, 10.0]
    meta = make_meta("test", "abc", GAINS_FOR_TABLE, 1.0, ["M"], motors={"M": MOTOR})
    (tmp_path / "fits.json").write_text(json.dumps({"meta": meta, "motors": fits}))
    amap = ActuatorMap(tmp_path)
    assert amap.actuator("M", 7.5, "3dp", gb_type="icpg").flags["planet_bearing_overloaded"]
    assert not amap.actuator("M", 4.2, "3dp", gb_type="icpg").flags["planet_bearing_overloaded"]


def test_interface_derivatives_match_finite_differences(small_map):
    amap, _ = small_map
    x, h = 8.3, 1e-5
    a = amap.actuator("M", x, "3dp", gb_type="idspg", derivative=True)
    lo, hi = (amap.actuator("M", x + s, "3dp", gb_type="idspg") for s in (-h, h))
    for name, deriv in a.derivatives.items():
        if deriv is not None:
            assert deriv == pytest.approx((getattr(hi, name) - getattr(lo, name)) / (2 * h), rel=1e-4, abs=1e-6), name


def test_map_py_is_standalone():
    tree = ast.parse((REPO / "tools" / "actuator_map" / "map.py").read_text(encoding="utf-8"))
    imported = {(n.module if isinstance(n, ast.ImportFrom) else a.name).split(".")[0]
                for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom))
                for a in (n.names if isinstance(n, ast.Import) else [n])}
    assert imported <= {"json", "math", "dataclasses", "pathlib", "numpy"}, imported


# ---- slivers and fit-error flags (release v1) ---------------------------------------------------

from tools.actuator_map.fit import best_in, merge_slivers  # noqa: E402


def const_type(lo, hi, mass, fraction=1.0, width=0.05, eff=0.9):
    """A type with constant fitted values, valid on [lo, hi]."""
    const = lambda v: {"pieces": [{"from": lo, "coef": [v], "degree": 0}], "breaks": []}  # noqa: E731
    return {"valid_intervals": [[lo, hi]], "quantities": {
        "mass_kg": const(mass), "width_with_driver_m": const(width), "efficiency": const(eff),
        "torque_carried_fraction": const(fraction), "compact_cost": const(mass)}}


def test_sliver_between_near_ties_is_merged():
    types = {"a": const_type(4, 10, 1.00), "b": const_type(4, 10, 0.99)}   # b 1 % better on its sliver
    ivs, switches = merge_slivers(types, [[4, 6, "a"], [6, 6.3, "b"], [6.3, 10, "a"]], GAINS_FOR_TABLE)
    assert ivs == [[4, 10, "a"]] and switches == []
    assert best_in(ivs, 6.1) == "a" and best_in(ivs, 10) == "a" and best_in(ivs, 10.5) is None


def test_sliver_is_kept_when_it_really_wins_or_the_80_percent_rule_decides():
    clear_win = {"a": const_type(4, 10, 1.00), "b": const_type(4, 10, 0.80)}  # b 20 % better: not a near-tie
    raw = [[4, 6, "a"], [6, 6.3, "b"], [6.3, 10, "a"]]
    assert merge_slivers(clear_win, raw, GAINS_FOR_TABLE)[0] == raw
    capped = {"a": const_type(4, 10, 0.99, fraction=0.5), "b": const_type(4, 10, 1.00)}  # a is capped
    assert merge_slivers(capped, [[4, 6, "a"], [6, 6.3, "b"], [6.3, 10, "a"]], GAINS_FOR_TABLE)[0][1] == [6, 6.3, "b"]
    not_valid = {"a": const_type(4, 6, 1.00), "b": const_type(6, 10, 0.99), "c": const_type(6.3, 10, 1.0)}
    assert merge_slivers(not_valid, [[4, 6, "a"], [6, 6.3, "b"], [6.3, 10, "c"]], GAINS_FOR_TABLE)[0][1] == [6, 6.3, "b"]


def test_interface_follows_the_merged_best_types_and_flags_big_fit_errors(small_map, tmp_path):
    amap, _ = small_map
    for lo, hi, gb in amap.best_types("M", "3dp")[0]:
        assert amap.actuator("M", (lo + hi) / 2, "3dp").gb_type == gb
    data = json.loads((amap_path := tmp_path / "fits.json").read_text())
    tf = data["motors"]["M"]["3dp"]["types"]["idspg"]["quantities"]
    tf["mass_kg"]["max_rel"], tf["width_with_driver_m"]["max_rel"] = 0.12, 0.01
    amap_path.write_text(json.dumps(data))
    flagged = ActuatorMap(tmp_path).actuator("M", 9.0, "3dp", gb_type="idspg")
    assert "mass_kg" in flagged.flags["fit_error_high"] and "width_with_driver_m" not in flagged.flags["fit_error_high"]
    assert ActuatorMap(tmp_path).actuator("M", 9.0, "3dp", gb_type="idspg", method="interp").flags["fit_error_high"] == []


# ---- select(): a motor, type and ratio for an output torque and speed ---------------------------

W0 = 2400.0 * 2 * 3.141592653589793 / 60   # the test motor's no-load speed, rad/s


def _brute(amap, gb, torque, speed, lo, hi):
    """Ratios on a fine grid where the type meets the ask, from actuator() one ratio at a time."""
    xs = [round(lo + 0.001 * i, 3) for i in range(int(round((hi - lo) / 0.001)) + 1)]
    return [x for x in xs if amap.actuator("M", x, "3dp", gb_type=gb).peak_torque >= torque and W0 / x >= speed]


def test_select_window_and_lowest_score_ratio(small_map):
    amap, _ = small_map
    torque, speed = 60.0, 25.0
    (c,) = amap.select(torque, speed, types=["icpg"])
    ok = _brute(amap, "icpg", torque, speed, 4.0, 12.0)
    assert c.meets and c.shortfall == 0 and len(c.window) == 1
    assert c.window[0][0] == pytest.approx(ok[0], abs=0.011) and c.window[0][1] == pytest.approx(ok[-1], abs=0.011)
    # icpg's score grows with the ratio, so the lowest ratio of the window wins
    assert c.ratio == c.window[0][0]
    assert c.actuator.peak_torque >= torque and c.actuator.no_load_speed >= speed
    assert c.torque_margin == pytest.approx(c.actuator.peak_torque / torque - 1)
    assert c.score == pytest.approx(amap.actuator("M", c.ratio, "3dp", gb_type="icpg").score)


def test_select_counts_the_capped_torque_and_ranks_misses_last(small_map):
    amap, _ = small_map
    cands = amap.select(60.0, 25.0)
    by_type = {c.gb_type: c for c in cands}
    capped = by_type["isspg_inside"]       # 50 % of 12 N m x 7 x 0.96 = 40 N m at most
    assert not capped.meets and capped.window == [] and capped.shortfall > 0
    assert [c.meets for c in cands] == sorted((c.meets for c in cands), reverse=True)
    meeting = [c for c in cands if c.meets]
    assert [c.score for c in meeting] == sorted(c.score for c in meeting)


def test_select_closest_miss_has_the_smallest_shortfall(small_map):
    amap, _ = small_map
    torque, speed = 200.0, 25.0            # out of reach of every type
    cands = amap.select(torque, speed)
    assert not any(c.meets for c in cands)
    assert [c.shortfall for c in cands] == sorted(c.shortfall for c in cands)
    c = next(c for c in cands if c.gb_type == "idspg")
    xs = [4.0 + 0.01 * i for i in range(801)]
    a = [amap.actuator("M", x, "3dp", gb_type="idspg") for x in xs]
    best = min(max(0, 1 - y.peak_torque / torque) + max(0, 1 - y.no_load_speed / speed) for y in a)
    assert c.shortfall == pytest.approx(best, abs=1e-6)


def test_select_flags_a_window_beyond_the_map(small_map):
    amap, _ = small_map
    # with efficiency 1 the ask needs ratios 12.5-25: past this map's 12, so --no-map may find a design
    (c,) = amap.select(150.0, 10.0, types=["icpg"])
    assert not c.meets and c.flags["window_beyond_map"]
    (c,) = amap.select(60.0, 25.0, types=["icpg"])
    assert not c.flags["window_beyond_map"]


def test_select_options(small_map):
    amap, _ = small_map
    assert len(amap.select(60.0, 25.0, top=2)) == 2
    assert {c.gb_type for c in amap.select(60.0, 25.0, rule="compact_cost")} == {"icpg", "idspg", "isspg_inside"}
    assert amap.select(60.0, 25.0, material="metal") == []
    for bad in ((0.0, 25.0), (60.0, -1.0)):
        with pytest.raises(ValueError):
            amap.select(*bad)
    with pytest.raises(ValueError):
        amap.select(60.0, 25.0, rule="other")
    assert amap.motor("M")["peak_torque_Nm"] == 12.0


def test_select_takes_a_swept_design_the_fit_averages_away(small_map, tmp_path):
    amap, _ = small_map
    (fitted,) = amap.select(60.0, 25.0, types=["icpg"])
    assert not fitted.flags["swept_design"]
    data = json.loads((path := tmp_path / "fits.json").read_text())
    mass = data["motors"]["M"]["3dp"]["types"]["icpg"]["quantities"]["mass_kg"]
    mass["y"][mass["x"].index(7.0)] = 0.2            # one much lighter design; the fit doesn't change
    path.write_text(json.dumps(data))
    (c,) = ActuatorMap(tmp_path).select(60.0, 25.0, types=["icpg"])
    assert c.ratio == 7.0 and c.flags["swept_design"] and c.meets
    assert c.actuator.mass == pytest.approx(0.2) and c.actuator.flags["method"] == "interp"
    assert c.window == fitted.window                 # the window still comes from the fits


def test_interface_heat_coefficient_and_motor_values(small_map):
    amap, rows = small_map
    m = amap.motor("M")
    assert m["kt_kv_Nm_per_A"] == pytest.approx(8.27 / 50, rel=1e-3) and m["resistance_ohm"] == 0.143
    assert m["kt_peak_Nm_per_A"] == pytest.approx(12.0 / 62.0) and m["kt_datasheet_Nm_per_A"] is None
    assert (m["mass_kg"], m["diameter_m"], m["length_m"]) == (0.71, 0.1135, 0.0362)
    # copper loss for one motor torque is the same at every ratio: heat x (ratio x efficiency)^2
    per_motor_torque = set()
    for ratio in (5.0, 8.0, 11.0):
        a = amap.actuator("M", ratio, "3dp", derivative=True)
        per_motor_torque.add(round(a.heat_coefficient * (ratio * a.efficiency) ** 2, 12))
        assert a.motor_constant == pytest.approx(m["kt_kv_Nm_per_A"] / (0.75 * 0.143) ** 0.5)
        assert (a.motor_mass, a.motor_dia, a.motor_length) == (0.71, 0.1135, 0.0362)
        assert a.gearbox_mass == pytest.approx(a.mass - 0.71)
        h = 1e-5   # the derivative matches a finite difference
        up, down = (amap.actuator("M", ratio + s, "3dp", gb_type=a.gb_type).heat_coefficient for s in (h, -h))
        assert a.derivatives["heat_coefficient"] == pytest.approx((up - down) / (2 * h), rel=1e-4)
    assert len(per_motor_torque) == 1
    row = next(r for r in rows if r["gb_type"] == "idspg" and r["ratio_requested"] == 9.0)
    a = amap.actuator("M", 9.0, "3dp", gb_type="idspg", method="interp")
    assert a.heat_coefficient == pytest.approx(row["heat_coefficient_W_per_Nm2"])


def test_interface_fit_error(small_map):
    amap, _ = small_map
    err = amap.fit_error("M", "3dp", "icpg", "mass_kg")
    assert set(err) == {"rms", "rms_rel", "max_abs", "max_rel"} and all(v >= 0 for v in err.values())
    assert amap.fit_error("M", "3dp", "icpg")["mass_kg"] == err
    with pytest.raises(KeyError, match="no fit of"):
        amap.fit_error("M", "3dp", "icpg", "mass")


def test_interface_reads_a_map_without_electrical_data(small_map, tmp_path):
    amap, _ = small_map
    path = tmp_path / "fits.json"   # as maps before v3
    data = json.loads(path.read_text())
    for key in ("kv_rpm_per_V", "resistance_ohm", "mass_kg", "diameter_m", "length_m"):
        del data["meta"]["motors"]["M"][key]
    path.write_text(json.dumps(data))
    a = ActuatorMap(path).actuator("M", 8.0, "3dp")
    assert a.heat_coefficient is None and a.motor_constant is None and a.gearbox_mass is None
