# COMPAct maps v4 and v5 vs commercial actuators (2026-12-03)

For each commercial actuator in `commercial_actuators.csv` (105 rows; 92 have mass, peak torque and no-load
speed; 2 are exact duplicates), the lightest map design with at least the same peak torque and no-load speed,
carrying full motor torque. Ratios are COMPAct / commercial. One folder per map version: `v4/`, `v5/`.

Map v5 differs from v4 only in metal SSPG (one MR128 per planet), so the 3dp results are the same.

| Metal | v4 | v5 |
|---|---|---|
| matched | 83 / 90 | 83 / 90 |
| mass ratio, median (IQR) | 1.22 (1.03–1.61) | 1.19 (1.00–1.49) |
| COMPAct lighter | 18 | 22 |
| length ratio, median (incl. driver mount) | 1.40 | 1.35 |
| lighter and shorter | 6 | 7 |
| < 10 N·m: mass ratio median (lighter) | 1.67 (1) | 1.60 (5) |

| File (in `v4/` and `v5/`) | |
|---|---|
| `summary.png` | mass ratio vs length ratio (metal and 3dp) and median mass, length and diameter ratios by torque band |
| `mass_vs_torque.png` | peak torque against mass, every commercial actuator plus its lightest COMPAct match (metal and 3dp), joined by a line |
| `per_actuator_bars_metal.png` | mass, axial length and diameter, actuator by actuator (metal), sorted by peak torque |
| `vendors/<vendor>.png` | the same, one plot per vendor, with every listed actuator: no COMPAct match (red) and not comparable (datasheet lacks torque, speed or mass) included |
| `per_actuator_table.md` | the full table, metal and 3dp matches |
| `numbers.txt` | the summary statistics (`cmp105.py` output) |
| `cmp105.json` | the matches, as data |

`commercial_mass_vs_{torque,speed,length,diameter,inertia,ratio}.png` (top level, from `commercial_mass_plots.py`):
every commercial actuator alone, peak torque, no-load speed, axial length, diameter, rotor inertia (motor side;
only the 34 actuators in `../reference_actuators.md` have it) and gear ratio against mass, by vendor.

Scripts (run from this folder; `MAP` picks the map version, default `v5`; they read
`tools/actuator_map/maps/<MAP>/table_*.csv` and write into `<MAP>/`):

```bash
MAP=v5 python cmp105.py > v5/numbers.txt   # matches and statistics
MAP=v5 python plot105.py                    # summary.png, per_actuator_table.md
MAP=v5 python bars105.py                    # per_actuator_bars_metal.png
MAP=v5 python vendor_bars.py                # vendors/
MAP=v5 python mass_torque.py                # mass_vs_torque.png
```

Caveats: COMPAct mass has no driver board (most commercial masses include one); COMPAct length includes the
driver mount; COMPAct diameter is its widest part (`dia_widest_m`). 71 commercial rows are unscreened datasheet values. Metal designs have no contact-stress check
(bug 30) and some overloaded planet bearings (pin-load).
