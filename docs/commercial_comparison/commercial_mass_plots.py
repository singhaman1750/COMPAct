# Peak torque, no-load speed, axial length, diameter, rotor inertia and gear ratio against mass, for every commercial actuator
# in commercial_actuators.csv (no COMPAct data). Rotor inertia comes from docs/reference_actuators.md (34 actuators).
# Writes commercial_mass_vs_{torque,speed,length,diameter,inertia,ratio}.png.
import csv, re, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, NullLocator, FuncFormatter
INK, INK2, GRID = '#191919', '#666666', '#e7e7e7'
COL = ['#257de0', '#f47230', '#00b894', '#f2a600', '#ee7fac', '#008a17', '#6a4ce2', '#ec4647']
MRK = ['o', 's', '^', 'D', 'v', 'P', 'X', 'p']
ROWS = list(csv.DictReader(open('commercial_actuators.csv', encoding='utf-8')))

J = {}   # rotor inertia, kg·m², by actuator id (motor side)
for line in open('../reference_actuators.md', encoding='utf-8'):
    c = [x.strip() for x in line.split('|')]
    if len(c) > 14 and re.match(r'^[0-9.]+e-0\d$', c[13]): J[c[1]] = float(c[13])

def points(col, keep_voltage, scale=1.0):
    """(vendor, label, mass, x) per actuator; rows with the same name (voltage stripped), mass and x shown once."""
    pts = {}
    for a in ROWS:
        try: m, x = float(a['mass_kg']), (J[a['id']] if col == 'J' else float(a[col])) * scale
        except (ValueError, KeyError): continue
        base = re.sub(r'\s*@.*$', '', a['actuator']).strip()
        pts.setdefault((a['manufacturer'], base, m, x), a['actuator'] if keep_voltage else base)
    return [(k[0], lab, k[2], k[3]) for k, lab in pts.items()]

# vendor colours fixed by the torque plot's counts, so a vendor has the same colour in both plots
count = {}
for v, *_ in points('peak_torque_Nm', False): count[v] = count.get(v, 0) + 1
order = sorted(count, key=lambda v: -count[v])
named = [v for v in order if count[v] > 1][:8]

def plot(pts, xlabel, xmax, xstep, title, note, out):
    fig, ax = plt.subplots(figsize=(16, 11), dpi=140)
    vendors = sorted({p[0] for p in pts}, key=lambda v: order.index(v) if v in order else 99)
    other = [v for v in vendors if v not in named]
    groups = [(v, COL[i], MRK[i], v) for i, v in enumerate(named)] + [(None, '#8a8a8a', 'h', 'Other (' + ', '.join(other) + ')')]
    for v, c, mk, lab in groups:
        sel = [p for p in pts if (p[0] == v if v else p[0] in other)]
        if sel:
            ax.scatter([p[2] for p in sel], [p[3] for p in sel], s=70, color=c, marker=mk, edgecolor='white',
                       linewidth=1, zorder=3, label=f'{lab} (n={len(sel)})')
    lab = {}
    for p in pts: lab.setdefault((p[2], p[3]), []).append(p[1])   # one label per point; coincident points share it
    for (m, x), names in lab.items():
        ax.annotate(' / '.join(dict.fromkeys(names)), (m, x), xytext=(5, 3), textcoords='offset points',
                    fontsize=6.5, color=INK2, zorder=4)
    ax.set_ylim(0, xmax); ax.set_xlim(0, 3.7)
    for f, tk in ((ax.xaxis, [y / 2 for y in range(0, 8)]), (ax.yaxis, [i * xstep for i in range(int(xmax / xstep) + 1)])):
        f.set_major_locator(FixedLocator(tk)); f.set_minor_locator(NullLocator()); f.set_major_formatter(FuncFormatter(lambda v, _: f'{v:g}'))
    ax.grid(True, color=GRID, lw=.8); ax.set_axisbelow(True)
    for s in ('top', 'right'): ax.spines[s].set_visible(False)
    for s in ('left', 'bottom'): ax.spines[s].set_color('#c2c2c2')
    ax.tick_params(colors=INK2)
    ax.set_ylabel(xlabel, color=INK2); ax.set_xlabel('Mass (kg)', color=INK2)
    ax.set_title(f'{title} ({len(pts)} actuators)', loc='left', color=INK, fontsize=13)
    ax.legend(frameon=False, loc='upper left' if 'torque' in out else 'best', fontsize=9.5)
    fig.text(.01, .005, 'Datasheet values from commercial_actuators.csv (71 rows unscreened). ' + note +
             ' Masses mostly include the driver board.', fontsize=8.5, color=INK2)
    fig.tight_layout(rect=(0, .015, 1, 1)); fig.savefig(out); plt.close(fig)

plot(points('peak_torque_Nm', False), 'Peak torque (N·m)', 470, 50,
     'Commercial actuators: peak torque against mass',
     'Voltage variants with the same mass and peak torque are shown once.', 'commercial_mass_vs_torque.png')
sp = points('no_load_speed_rad_s', True)
plot(sp, 'No-load speed (rad/s)', max(p[3] for p in sp) * 1.08, 10,
     'Commercial actuators: no-load speed against mass',
     'Voltage variants are separate points (their no-load speeds differ).', 'commercial_mass_vs_speed.png')
same = 'Voltage variants are shown once (same mass and size).'
for col, scale, lab, step, name, title in (
        ('length_m', 1000, 'Axial length (mm)', 10, 'length', 'axial length'),
        ('diameter_m', 1000, 'Diameter (mm)', 20, 'diameter', 'diameter'),
        ('J', 1e4, 'Rotor inertia, motor side (kg·cm²)', 2, 'inertia', 'rotor inertia'),
        ('gear_ratio', 1, 'Gear ratio', 5, 'ratio', 'gear ratio')):
    p = points(col, False, scale)
    plot(p, lab, max(q[3] for q in p) * 1.08, step, f'Commercial actuators: {title} against mass',
         same + (' Rotor inertia from docs/reference_actuators.md (34 rows).'
                 if col == 'J' else ''), f'commercial_mass_vs_{name}.png')
    print(name, len(p), max(q[3] for q in p))
