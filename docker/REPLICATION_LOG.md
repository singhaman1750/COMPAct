---
venue: ICRA
year: 2026
repo: singhaman1750__COMPAct
url: https://github.com/singhaman1750/COMPAct
commit: a328689
paper: "COMPAct: Computational Optimization and Automated Modular design of Planetary Actuators"
languages: Python
ros: none
upstream_docker: none
replication_files: Dockerfile, docker/fetch_paper_version.sh, docker/paper_version.sha256, docker/demo/run_demo.py, docker/demo/paper_sweep.py
base_image: python:3.12-slim-bookworm
gpu_required: "no"
data: "bundled (motor and design parameters, Fig. 5 and 6 data, bench recordings); the paper version of the optimiser (commit 1ef7605, 35 small files) is downloaded and checked during the build"
demo: "re-runs the full gear-ratio sweep of the paper version (SSPG, CPG, DSPG, WPG on the MAD M6C12; SSPG on the MN8014), checks Table I and Fig. 6, then runs Table I with the current version"
run_command: "docker build -t compact:demo . && docker run --rm compact:demo"
result: partial
result_detail: "Submission version (commit 1ef7605): Table I 4/4 designs identical; all 100 points of the authors' Fig. 6 data reproduced exactly (mass, efficiency, width); predicted efficiency 96.0 % and 93.8 % as in the paper; cheapest type SSPG up to 7.3, CPG 8-15, WPG alone above 33.02. The pre-written criterion still prints FAIL, on C2 only: highest ratio SSPG 7.33 (paper text 7.2) and DSPG 33.02 (text 32), values that are also in the authors' own data. Version a328689: 3 of 4 Table I designs (DSPG differs); main at 2b1ef02 has new cost weights and gives other designs for CPG, DSPG and WPG. CAD models and prototypes not reproduced."
fixes: "paper version fetched by commit, because the current code sizes gears with other motor torques, PLA density and mass formulas; DSPG search run through the authors' later two_stage_search.py (same pairs, same order; checked against the original loops on one ratio bin: 372 s against 2.4 s, identical output); scripts run for chosen motors only, without editing them; output folders created"
image_size: 656 MB
build_minutes: 2
work_minutes: 95
date: "2026-12-22"
---

## Summary

Partial. The optimisation half of the paper reproduces exactly with the code of the submission
(commit 1ef7605, 2025-09-17): the four designs of Table I and every point of the authors' Fig. 6
data. The result is not `success` for two reasons:

- the criterion written before the first run printed `FAIL` on one of its five parts (C2, the highest
  feasible ratio per gearbox type), and it was kept;
- the other half of the paper was not reproduced: the parametric CAD models need SolidWorks or an
  Onshape account, and the prototypes with their measured efficiency, backlash and stiffness are
  hardware.

The C2 failure is a mismatch between the paper's text and the authors' own data, not between our run
and their data.

## Repository

Pure Python, brute-force search over teeth, module and number of planets. The paper covers four types
for framed outrunner motors; the current version has 15 types, 33 motors, tests and a list of known
problems (`ISSUES.md`).

Versions compared:

| Version | What it is |
|---|---|
| 1ef7605 (2025-09-17) | last commit before the arXiv submission (October 2025); the next code change is of January 2026. Used for the criterion |
| tag `v1.0-icra2026` (c34465a, 2026-07-13) | tagged by the authors as "code as published with the ICRA 2026 paper"; PLA density 1250 instead of 1430 kg/m3 |
| a328689 (main when we tested, 2026-12; called "current version" below) | peak torque per motor (MAD M6C12: 3.03 instead of 2.30 Nm), corrected mass models |

## Steps

1. Read the paper (arXiv v2, text and page images of Table I, Figs. 5 and 6), the issues, branches
   and history.
2. Wrote the criterion before running any code. The committed result files
   had been read by then, so the test is whether the code reproduces them:
   - C1: Table I, the four designs identical (teeth, module, planets, ratio);
   - C2: highest feasible ratio for the MAD M6C12: SSPG 7.1-7.3, CPG 17-18, DSPG 32-33, WPG 60-61;
   - C3: lowest Fig. 6 cost per ratio bin: SSPG in 4-7, CPG in 8-14, WPG alone above 33;
   - C4: predicted efficiency 96.0 % (SSPG 7.2) and 93.8 % (CPG 14), within 0.1 point;
   - C5: Fig. 6 data points within 0.005 kg, 0.002 efficiency, 0.5 mm width.
3. Built the image. `docker/fetch_paper_version.sh` downloads the 35 files of 1ef7605 with checksums.
4. The DSPG search of that version nests all stage-2 designs in all stage-1 designs for each ratio
   (the stored run took 42,209 s). It is run through `two_stage_search.py`, which the authors added
   later. Check on the bin 22-23: original loops 371.9 s, pair search 2.4 s; results file and CAD
   equation files identical.
5. First run: C1, C3, C4, C5 hold, C2 fails. The criterion was not changed. Two report-only details
   were corrected afterwards: the CAD equation files are compared as numbers (they differ in the
   last digits, about 1e-14), and the DSPG limit in the script was written 33.01 and is now 33 as in
   the criterion (no effect on the outcome).
6. Added `git` to the image for the repository's tests, rebuilt, and ran the demo again: same numbers.
7. Extra runs outside the criterion: all six motors, the tag, the current version, the authors'
   scripts on their bench recordings, the repository's tests.

## Result

Second run (7 min 56 s with 2 CPUs; the first run gave the same numbers):

```
[C1] Table I
  SSPG MN8014     paper 7.2: [25, 65, 155, 0.5, 3]
                  ours  7.200: [25.0, 65.0, 155.0, 0.5, 3.0] -> same
  CPG  MAD_M6C12  paper 14.0: [18, 66, 33, 117, 0.6, 0.6, 3]
                  ours  14.000: [18.0, 66.0, 33.0, 117.0, 0.6, 0.6, 3.0] -> same
  DSPG MAD_M6C12  paper 22.05: [35, 52, 139, 0.5, 3, 23, 28, 79, 1.0, 3]
                  ours  22.047: [35.0, 52.0, 139.0, 0.5, 3.0, 23.0, 28.0, 79.0, 1.0, 3.0] -> same
  WPG  MAD_M6C12  paper 16.36: [66, 45, 156, 33, 144, 0.5, 0.5, 6]
                  ours  16.364: [66.0, 45.0, 156.0, 33.0, 144.0, 0.5, 0.5, 6.0] -> same
  ok    4/4 designs of Table I identical

[C2] highest feasible ratio, MAD M6C12
  FAIL  SSPG 4.06-7.33 (paper max 7.1-7.3); CPG 4.00-17.73 (paper max 17-18); DSPG 7.00-33.02 (paper max 32-33); WPG 10.50-60.80 (paper max 60-61)

[C3] gearbox type with the lowest cost (Fig. 6)
  lowest cost per bin: 4:SSPG 5:SSPG 6:SSPG 7:SSPG 8:CPG 9:CPG 10:CPG 11:CPG 12:CPG 13:CPG 14:CPG 15:CPG 16:WPG 17:WPG 18:WPG 19:DSPG 20:WPG 21:DSPG 22:WPG 23:DSPG 24:DSPG 25:WPG 26:WPG 27:DSPG 28:DSPG 29:WPG 30:WPG 31:DSPG 32:DSPG 33:WPG 34:WPG 35:WPG 36:WPG 37:WPG 39:WPG 40:WPG 41:WPG 42:WPG 43:WPG 44:WPG 46:WPG 47:WPG 48:WPG 49:WPG 51:WPG 52:WPG 53:WPG 54:WPG 56:WPG 57:WPG 58:WPG 59:WPG 60:WPG
  ok    SSPG 4-7, CPG 8-14, WPG above 33

[C4] predicted efficiency
  ok    SSPG 96.0 % (paper 96.0 %); CPG 93.8 % (paper 93.8 %)

[C5] Fig. 6 data points
  ok    SSPG 7/7 points, largest difference mass 0.000 kg, efficiency 0.000, width 0.00 mm
      CPG 14/14 points, largest difference mass 0.000 kg, efficiency 0.000, width 0.00 mm
      DSPG 28/28 points, largest difference mass 0.000 kg, efficiency 0.000, width 0.00 mm
      WPG 51/51 points, largest difference mass 0.000 kg, efficiency 0.000, width 0.00 mm
...
[demo] RESULT: FAIL
```

### Paper against our runs (commit 1ef7605)

| Quantity | Paper | Ours |
|---|---|---|
| SSPG, MN8014 (Table I) | 7.2:1, [25, 65, 155, 0.5, 3] | identical |
| CPG, M6C12 | 14:1, [18, 66, -, 0.6, 3] + [-, 33, 117, 0.6, 3] | identical |
| DSPG, M6C12 | 22.05:1, [35, 52, 139, 0.5, 3] + [23, 28, 79, 1.0, 3] | identical (22.047) |
| WPG, M6C12 | 16.36:1, [66, 45, 156, 0.5, 6] + [-, 33, 144, 0.5, 6] | identical (16.364) |
| Predicted efficiency SSPG / CPG | 96 % / 93.8 % | 96.0 % / 93.8 % |
| Highest ratio SSPG / CPG / DSPG / WPG (text) | 7.2 / 18 / 32 / 60 | 7.33 / 17.73 / 33.02 / 60.8 |
| Fig. 6 data (authors' CSV files) | 7 + 14 + 28 + 51 points | 100 of 100 found, no difference in mass, efficiency or width |
| Cheapest type | SSPG 4-7.2, CPG 7.2-15, WPG or DSPG 15-32, WPG above | SSPG to bin 7, CPG 8-15, WPG or DSPG 16-32, WPG above |
| Fig. 5 RMS, SSPG / CPG / DSPG / WPG | 0.01 / 0.005 / 0.024 / 0.028 kg | 0.0093 / 0.0052 / 0.0237 / 0.0276 kg |

Fig. 5 uses our model masses and the SolidWorks masses that the authors recorded; the CAD itself was
not run.

### Against the files stored in the repository (separate from the paper)

- MAD M6C12: CPG 14/14, WPG 51/51 and DSPG 28/28 rows identical in all columns; SSPG 7/7 stored rows
  found (they come from a step of 0.5; the committed step is 0.1). MN8014 SSPG: 31/31.
- Other motors: SSPG all stored rows found (U8, U10, VT8020 7 each, U12 10). CPG: U8 13/13; for U10,
  MN8014, VT8020 and U12 all 58 rows equal except the width, stored as 0. WPG: the stored files are
  older and leave out the outer bearing; 252 of 254 designs are the same, and adding the bearing
  gives our mass. DSPG was run for the MAD M6C12 only.
- CAD equation files: all 184 files written by the sweeps (SSPG, CPG, WPG, DSPG for the M6C12, SSPG for the
  MN8014) have the same variables and values as the committed ones, within 1e-9.

### Other versions

| Table I row | tag v1.0-icra2026 | current version, ratio range | current version, `actOpt.py --gr` |
|---|---|---|---|
| SSPG 7.2 | same design | same | same |
| CPG 14 | same | same | same |
| DSPG 22-23 | same | [29, 43, 115, 0.6, 3] + [23, 28, 79, 1.0, 3], 22.02 | [24, 45, 114, 0.7, 3] + [32, 28, 88, 0.9, 4], 21.56 |
| WPG 16-17 | same | same | same |

At the tag the masses are 4-9 % lower (PLA density). In the current version the WPG masses are
4-31 % higher than in the paper version (16.36:1: 1.030 against 0.842 kg).

### Later check with main at 2b1ef02 (2026-12-22)

After the runs above, `main` had moved on (new cost weights, metal mode, exact-fit tolerance). The files
of this folder were run on it in the same image, with the new source mounted:

- demo: C1-C5 as above (they use the submission version); the repository's tests: 1762 passed;
- Table I with `main`, MAD M6C12 and MN8014, search over the ratio range as in the paper:

| Table I row | main 2b1ef02, ratio range | main 2b1ef02, `actOpt.py --gr` |
|---|---|---|
| SSPG 7.2 | same | same |
| CPG 14-15 | [18, 65, -, 0.6, 3] + [-, 31, 114, 0.6, 3], 14.28 | [18, 63, -, 0.6, 3] + [-, 30, 111, 0.6, 3], 13.95 |
| DSPG 22-23 | [27, 39, 105, 0.6, 3] + [24, 30, 84, 0.9, 3], 22.00 | [29, 37, 103, 0.6, 3] + [20, 28, 76, 1.0, 3], 21.85 |
| WPG 16-17 | [32, 48, 128, 0.6, 4] + [-, 28, 108, 0.6, 4], 16.20 | same as the range |

- The cause was tested by changing the configuration in a copy. With the earlier width weight
  (`K_Width` 0.2 instead of 0.01) the CPG and WPG rows return to Table I. With also the earlier peak
  torque of the M6C12 (2.30 instead of 3.03 Nm) the DSPG row returns too.
- With `K_Width` 0.2 the SSPG row becomes [20, 52, 124, 0.6, 3], also 7.2:1. The reason is the exact-fit
  tolerance of `ISSUES.md` no. 24 (2026-11-30): this sun has a pitch radius of exactly 6 mm, the limit, and
  was rejected by rounding. The same one-line tolerance in the submission version changes the SSPG row
  in the same way (cost 3.159 against 3.355, mass 0.843 against 0.847 kg, efficiency 95.1 against 96.0 %)
  and leaves the CPG and DSPG rows as they are (the check belongs to the class used by SSPG and DSPG).
  The design in the paper is valid; it is only not the one with the lowest cost.
- The tag `v1.0-icra2026` was run again for the full ratio ranges: 4/4 designs of
  Table I identical, with the same highest ratios as the submission version.

### Bench recordings (analysis only, hardware not reproduced)

The authors' scripts on their recorded data give: backlash 0.0103 rad (0.59 deg) SSPG and 0.0455 rad
(2.61 deg) CPG, as in the paper; stiffness CPG 211.0 / 192.2 Nm/rad as in Table II, SSPG 235.3 / 248.3
(mean 241.8) where Table II prints 238.4 / 247.0 (242.7); mechanical efficiency 51-80 % SSPG and
50-70 % CPG (paper: 60-80 % and about 60 %).

### Tests of the current version

`pytest`: 1230 passed (they need `git`; without it 9 of them fail, so it is in the image). Golden check:
43 of 58 cases equal; the other 15 differ in the last digits only (largest relative change in the
results files 1.3e-15; the check compares text), so probably another CPU or NumPy build.

## How to reproduce

```bash
git clone -b osrr-replication https://github.com/OpenSourceRoboticsRepos/singhaman1750__COMPAct.git
cd singhaman1750__COMPAct
docker build -t compact:demo .
docker run --rm compact:demo        # about 8 minutes on 2 CPUs
# keep results, CAD equation files and the plot (the folder must be writable for user 1000)
docker run --rm -v <output>:/out -e OUTPUT_DIR=/out compact:demo
# one design with the current version
docker run --rm compact:demo python actOpt.py --motor MN8014 --gb_type sspg --gr 7.2
```

The command ends with `[demo] RESULT: FAIL` and exit code 1 because of C2 (see above).

## Limitations / notes

- Text of the paper against its own data and code (all visible in the authors' files too):
  - "SSPG up to 7.2, DSPG to 32": their Fig. 5 data has an SSPG at 7.333 and their Fig. 6 data a DSPG
    at 33.02;
  - "WPG spans the full 4:1-60:1 range": the first feasible WPG is at 10.5;
  - "SSPG ... most efficient" for 4-7.2: the CPG is slightly more efficient near 4 and 5 (Fig. 6 data:
    96.3 % at 4.0 and 96.5 % at 5.17, against 95.7-96.1 % for the SSPG points up to 5.03);
  - the constraints say at least 18 teeth and 2-7 planets; the configuration uses at least 28 teeth
    for the planets (upstream issue 50) and 3-7 planets;
  - the cost that is minimised uses the planet face widths, not the actuator width of Eq. 17 and
    Fig. 6 (upstream issue 56).
- The recorded C5 agreement is with the authors' CSV files behind Fig. 6; the figure in the paper was
  compared by eye with our plot.
- Measured with 2 CPUs; times are indicative.
- SolidWorks and Onshape were not used. Whether the CAD models rebuild was not tested.

## Reviewer note (2026-12-22)

- Result `partial` confirmed. The optimisation part of the paper is reproduced exactly with the code of the submission: compared again with a separate script, all 100 points of the authors' Fig. 6 data (7 + 14 + 28 + 51) agree in ratio, mass, efficiency and width, and the cheapest gearbox type per ratio is the same as in this log.
- The FAIL of check C2 comes from the text of the paper (7.2:1 and 32:1), while the authors' own data has 7.33 and 33.02. It is kept, because the criterion is not changed after a run.
- What keeps the result at partial is mainly the other half of the paper: the CAD models and the two prototypes with their measurements were not reproduced. The version used is the commit before the submission, not the current one, whose designs differ from Table I (see "Later check").
