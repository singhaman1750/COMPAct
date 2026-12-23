"""Re-run the simulation results of the COMPAct paper (ICRA 2026) and compare them.

1. Paper version (commit 1ef7605): full gear-ratio sweep of the MAD M6C12 motor for the four
   gearbox types (Fig. 6) and of the MN8014 motor for SSPG (Table I, first row).
2. Checks C1-C5 against the paper; the result line depends on these only.
3. For information: stored results and CAD equation files of the repository, the mass-model
   error of Fig. 5, and Table I with the current version of the code (actOpt.py).

Environment: OUTPUT_DIR (default: a new temporary folder), WORKERS (default 2),
PAPER_DIR, REPO_DIR, SKIP_CURRENT=1 to leave out the runs of the current version.
"""

import csv
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ.get("REPO_DIR", "/opt/compact")
PAPER = os.environ.get("PAPER_DIR", "/opt/paper")
KINDS = ("SSPG", "CPG", "DSPG", "WPG")
MAD = "MAD_M6C12"

# Table I: motor, ratio, then the values of the listed result columns
TABLE_1 = {
    "SSPG": ("MN8014", 7.2, {"Ns": 25, "Np": 65, "Nr": 155, "module": 0.5, "numPlanet": 3}),
    "CPG": (MAD, 14.0, {"Ns": 18, "NpBig": 66, "NpSmall": 33, "Nr": 117, "moduleBig": 0.6,
                        "moduleSmall": 0.6, "numPlanet": 3}),
    "DSPG": (MAD, 22.05, {"Ns1": 35, "Np1": 52, "Nr1": 139, "module1": 0.5, "numPlanet1": 3,
                          "Ns2": 23, "Np2": 28, "Nr2": 79, "module2": 1.0, "numPlanet2": 3}),
    "WPG": (MAD, 16.36, {"Ns": 66, "NpBig": 45, "NrBig": 156, "NpSmall": 33, "NrSmall": 144,
                         "moduleBig": 0.5, "moduleSmall": 0.5, "numPlanet": 6}),
}
# Highest feasible ratio read from the paper (text of Sec. V-A.2 and last points of Fig. 6)
MAX_RATIO = {"SSPG": (7.1, 7.3), "CPG": (17, 18), "DSPG": (32, 33), "WPG": (60, 61)}
EFFICIENCY = {"SSPG": 96.0, "CPG": 93.8}      # Sec. V-B.1
RMS_PAPER = {"SSPG": 0.01, "CPG": 0.005, "DSPG": 0.024, "WPG": 0.028}      # Fig. 5
TOLERANCES = {"mass": 0.005, "eff": 0.002, "Actuator_width": 0.5}


def read_table(path):
    """Rows of a results file: the lines after the header that starts with 'iter'."""
    rows, header = [], None
    with open(path) as lines:
        for line in lines:
            cells = [cell.strip() for cell in line.split(",")]
            if cells[0] == "iter":
                header = cells
            elif header and len(cells) == len(header):
                rows.append(dict(zip(header, map(float, cells))))
    return rows


def results_file(root, kind, motor):
    return os.path.join(root, "results", f"results_BruteForce_{motor}",
                        f"{kind}_BRUTEFORCE_MIT_{motor}.csv")


def same_equations(one, two):
    """Same variable names and values; numbers may differ by rounding (1e-9)."""
    def variables(path):
        with open(path) as lines:
            return [[part.strip() for part in line.split("=", 1)] for line in lines if "=" in line]
    old, new = variables(one), variables(two)
    if [pair[0] for pair in old] != [pair[0] for pair in new]:
        return False
    for (_, first), (_, second) in zip(old, new):
        try:
            if not math.isclose(float(first), float(second), rel_tol=1e-9, abs_tol=1e-9):
                return False
        except ValueError:
            if first != second:
                return False
    return True


def cost(row):
    """Cost as plotted in Fig. 6: with the width of the whole actuator."""
    return row["mass"] - 2 * row["eff"] + 0.2 * row["Actuator_width"]


def nearest(rows, ratio):
    return min(rows, key=lambda row: abs(row["gearRatio"] - ratio))


def sweep(paper, kind, motors):
    command = [sys.executable, os.path.join(HERE, "paper_sweep.py"), kind, *motors,
               "--paper", paper, "--search", REPO]
    done = subprocess.run(command, check=True, capture_output=True, text=True)
    print(done.stdout.strip(), flush=True)


def check_table_1(ours):
    good = 0
    for kind, (motor, ratio, wanted) in TABLE_1.items():
        rows = [r for r in ours[kind, motor] if abs(r["gearRatio"] - ratio) < 0.006]
        match = [r for r in rows if all(abs(r[k] - v) < 1e-6 for k, v in wanted.items())]
        good += bool(match)
        row = match[0] if match else nearest(ours[kind, motor], ratio)
        print(f"  {kind:5s}{motor:10s} paper {ratio}: {list(wanted.values())}")
        print(f"  {'':15s} ours  {row['gearRatio']:.3f}: {[row[k] for k in wanted]} "
              f"-> {'same' if match else 'DIFFERENT'}")
    return good == len(TABLE_1), f"{good}/{len(TABLE_1)} designs of Table I identical"


def check_range(ours):
    texts, good = [], True
    for kind, (low, high) in MAX_RATIO.items():
        ratios = [row["gearRatio"] for row in ours[kind, MAD]]
        good = good and low <= max(ratios) <= high
        texts.append(f"{kind} {min(ratios):.2f}-{max(ratios):.2f} (paper max {low}-{high})")
    return good, "; ".join(texts)


def check_cheapest(ours):
    """Lowest cost by ratio bin of width 1 (SSPG was swept with step 0.1: best of the bin)."""
    winners = {}
    for low in range(4, 61):
        best = {}
        for kind in KINDS:
            costs = [cost(r) for r in ours[kind, MAD] if low <= r["gearRatio"] < low + 1]
            if costs:
                best[kind] = min(costs)
        if best:
            winners[low] = min(best, key=best.get)
    print("  lowest cost per bin:", " ".join(f"{low}:{kind}" for low, kind in winners.items()))
    bad = [low for low in range(4, 8) if winners.get(low) != "SSPG"]
    bad += [low for low in range(8, 15) if winners.get(low) != "CPG"]
    bad += [low for low in winners if low > 33 and winners[low] != "WPG"]
    return not bad, "SSPG 4-7, CPG 8-14, WPG above 33" + (f"; bins that differ: {bad}" if bad else "")


def check_efficiency(ours):
    values = {"SSPG": nearest(ours["SSPG", "MN8014"], 7.2)["eff"] * 100,
              "CPG": nearest(ours["CPG", MAD], 14)["eff"] * 100}
    good = all(abs(values[kind] - EFFICIENCY[kind]) <= 0.1 + 1e-9 for kind in values)
    return good, "; ".join(f"{k} {v:.1f} % (paper {EFFICIENCY[k]} %)" for k, v in values.items())


def check_curves(ours):
    folder = os.path.join(REPO, "plots", "simulation", "gearbox_performance_comparison")
    good, texts = True, []
    for kind in KINDS:
        with open(os.path.join(folder, f"{kind}_MAD.csv")) as handle:
            figure = [{k.strip(): float(v) for k, v in row.items()} for row in csv.DictReader(handle)]
        worst, found = dict.fromkeys(TOLERANCES, 0.0), 0
        for point in figure:
            row = nearest(ours[kind, MAD], point["gearRatio"])
            if abs(row["gearRatio"] - point["gearRatio"]) > 1e-3:
                continue
            found += 1
            for key in worst:
                worst[key] = max(worst[key], abs(row[key] - point[key]))
        good = good and found > 0 and all(worst[key] <= TOLERANCES[key] for key in worst)
        texts.append(f"{kind} {found}/{len(figure)} points, largest difference mass "
                     f"{worst['mass']:.3f} kg, efficiency {worst['eff']:.3f}, "
                     f"width {worst['Actuator_width']:.2f} mm")
    return good, "\n      ".join(texts)


def report_stored(ours, paper):
    print("\n[info] Our results against the files stored in the repository at commit 1ef7605")
    for (kind, motor), rows in ours.items():
        stored = read_table(results_file(PAPER, kind, motor))
        same = sum(any(all(math.isclose(row[k], old[k], rel_tol=1e-9, abs_tol=1e-9) for k in row)
                       for old in stored if old.keys() == row.keys()) for row in rows)
        print(f"  {kind} {motor}: {same} of {len(rows)} rows identical in all columns "
              f"(stored: {len(stored)} rows)")
        new_dir = os.path.join(paper, "CADs", kind, "Equation_Files", motor)
        old_dir = os.path.join(REPO, "CADs", kind, "Equation_Files", motor)
        counts = {"same": 0, "different": 0, "not stored": 0}
        for name in sorted(os.listdir(new_dir)):
            old = os.path.join(old_dir, name)
            if not os.path.exists(old):
                counts["not stored"] += 1
                continue
            counts["same" if same_equations(old, os.path.join(new_dir, name)) else "different"] += 1
        print(f"    CAD equation files: {counts}")


def report_text_claims(ours):
    print("\n[info] Sec. V-A.2, item 2: SSPG 'the lightest, most efficient, and most compact' for 4-7.2")
    for low in range(4, 8):
        parts = []
        for kind in KINDS:
            rows = [r for r in ours[kind, MAD] if low <= r["gearRatio"] < min(low + 1, 7.25)]
            if rows:
                parts.append(f"{kind} {min(r['mass'] for r in rows):.3f} kg "
                             f"{max(r['eff'] for r in rows) * 100:.1f} % "
                             f"{min(r['Actuator_width'] for r in rows):.1f} mm")
        print(f"  ratio {low}-{low + 1}: " + " | ".join(parts))


def report_mass_model(ours):
    print("\n[info] Fig. 5: our model masses against the authors' recorded SolidWorks masses "
          "(the CAD was not run)")
    for kind in KINDS:
        path = os.path.join(REPO, "plots", "simulation", "mass_comparison",
                            f"3DP_mass_comparison_{kind.lower()}.csv")
        ours_err, stored_err = [], []
        with open(path) as handle:
            for row in csv.DictReader(handle):
                if not row["Gear Ratio"] or not row["Mass Solidworks"]:
                    continue
                solid = float(row["Mass Solidworks"])
                stored_err.append(float(row["Mass Model Python"]) - solid)
                mine = nearest(ours[kind, MAD], float(row["Gear Ratio"]))
                if abs(mine["gearRatio"] - float(row["Gear Ratio"])) < 0.006:
                    ours_err.append(mine["mass"] - solid)
        rms = [math.sqrt(sum(e * e for e in errors) / len(errors)) for errors in (ours_err, stored_err)]
        print(f"  {kind}: RMS {rms[0]:.4f} kg with our masses ({len(ours_err)} points), {rms[1]:.4f} kg "
              f"with the stored ones ({len(stored_err)} points); paper {RMS_PAPER[kind]} kg")


def report_current(out):
    print("\n[info] Table I with the current version of the repository (actOpt.py)")
    motors = {"MN8014": "MN8014", MAD: "MAD_M6C12_KV170"}
    env = dict(os.environ, COMPACT_CAD_DIR=os.path.join(out, "current_cads"), PYTHONDONTWRITEBYTECODE="1")
    work = os.path.join(out, "current")
    os.makedirs(work, exist_ok=True)
    for kind, (motor, ratio, wanted) in TABLE_1.items():
        os.makedirs(os.path.join(work, "results", f"results_BruteForce_{motors[motor]}"), exist_ok=True)
        done = subprocess.run([sys.executable, os.path.join(REPO, "actOpt.py"), "--motor", motors[motor],
                               "--gb_type", kind.lower(), "--gr", str(ratio)],
                              cwd=work, env=env, capture_output=True, text=True, check=False)
        lines = [line for line in done.stdout.splitlines() if re.match(r"Number|Sun2|NumPlanet2|Gear Ratio\(", line)]
        print(f"  {kind} {ratio}: paper {list(wanted.values())}")
        for line in lines or ["failed: " + done.stderr.strip()[-300:]]:
            print("     ", line)
        path = results_file(work, kind, motors[motor])
        if os.path.exists(path) and read_table(path):
            row = nearest(read_table(path), ratio)
            print("      " + ", ".join(f"{k} {row[k]:.3f}" for k in ("mass", "eff", "Actuator_width",
                                                                      "peakTorque") if k in row))


def plot(ours, path):
    figure, axes = plt.subplots(2, 2, figsize=(13, 8))
    panels = [("Mass (kg)", lambda r: r["mass"]), ("Efficiency (%)", lambda r: 100 * r["eff"]),
              ("Cost", cost), ("Actuator width (mm)", lambda r: r["Actuator_width"])]
    for axis, (label, value) in zip(axes.flat, panels):
        for kind, colour in zip(("CPG", "DSPG", "SSPG", "WPG"), ("C0", "C1", "C2", "C3")):
            rows = ours[kind, MAD]
            axis.plot([r["gearRatio"] for r in rows], [value(r) for r in rows], "o-", ms=3,
                      color=colour, label=kind)
        axis.set_xlabel("Gear ratio")
        axis.set_ylabel(label)
        axis.grid(True)
    axes[0, 0].legend()
    figure.tight_layout()
    figure.savefig(path, dpi=110)


def main():
    out = os.environ.get("OUTPUT_DIR") or tempfile.mkdtemp(prefix="compact_demo_")
    paper = os.path.join(out, "paper")
    shutil.copytree(PAPER, paper, dirs_exist_ok=True)
    shutil.rmtree(os.path.join(paper, "results"))       # the stored results stay in PAPER only
    jobs = [("DSPG", [MAD]), ("WPG", [MAD]), ("CPG", [MAD]), ("SSPG", [MAD, "MN8014"])]
    print("[demo] Sweeps with the paper version (commit 1ef7605), output in", out, flush=True)
    with ThreadPoolExecutor(int(os.environ.get("WORKERS", "2"))) as pool:
        list(pool.map(lambda job: sweep(paper, *job), jobs))
    ours = {(kind, motor): read_table(results_file(paper, kind, motor)) for kind, motors in jobs for motor in motors}

    passed = True
    for name, title, check in (
            ("C1", "Table I", check_table_1),
            ("C2", "highest feasible ratio, MAD M6C12", check_range),
            ("C3", "gearbox type with the lowest cost (Fig. 6)", check_cheapest),
            ("C4", "predicted efficiency", check_efficiency),
            ("C5", "Fig. 6 data points", check_curves)):
        print(f"\n[{name}] {title}")
        good, text = check(ours)
        passed = passed and good
        print(f"  {'ok  ' if good else 'FAIL'}  {text}")
    report_stored(ours, paper)
    report_text_claims(ours)
    report_mass_model(ours)
    if os.environ.get("SKIP_CURRENT") != "1":
        report_current(out)
    plot(ours, os.path.join(out, "fig6.png"))
    print(f"\n[demo] RESULT: {'PASS' if passed else 'FAIL'}")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
