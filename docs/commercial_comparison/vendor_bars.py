import os
V = os.environ.get('MAP', 'v5')  # map version: v4, v5, ...
os.makedirs(V, exist_ok=True)
"""Per-vendor bar plots: every commercial actuator vs its lightest COMPAct metal match (MAP=v4 or v5)
(at least the same peak torque and no-load speed, full motor torque). Run from this folder."""
import csv, matplotlib
from pathlib import Path
matplotlib.use('Agg'); import matplotlib.pyplot as plt
T = f'../../tools/actuator_map/maps/{V}/table_metal.csv'
rows = list(csv.DictReader(open(T, encoding='utf-8')))
for r in rows:
    for k in ('mass_kg', 'peak_torque_out_Nm', 'no_load_speed_out_rad_s', 'width_with_driver_m', 'dia_widest_m', 'ratio', 'torque_carried_fraction'):
        r[k] = float(r[k]) if r[k] else None
f = lambda s: float(s) if s else None
refs = []
for a in csv.DictReader(open('commercial_actuators.csv', encoding='utf-8')):
    a.update(m=f(a['mass_kg']), tau=f(a['peak_torque_Nm']), w0=f(a['no_load_speed_rad_s']),
             L=f(a['length_m']) and f(a['length_m']) * 1000,
             D=f(a['diameter_m']) and f(a['diameter_m']) * 1000)
    a['match'] = None
    if a['tau'] and a['w0']:
        c = [r for r in rows if r['peak_torque_out_Nm'] >= a['tau'] and r['no_load_speed_out_rad_s'] >= a['w0']
             and (r['torque_carried_fraction'] or 1) >= 0.999]
        a['match'] = min(c, key=lambda r: r['mass_kg']) if c else None
    refs.append(a)
BLUE, ORANGE, GRID, INK, INK2, GOOD = '#257de0', '#f47230', '#e7e7e7', '#191919', '#666666', '#006c10'
out = Path(V) / 'vendors'; out.mkdir(exist_ok=True)
for vendor in sorted({a['manufacturer'] for a in refs}, key=str.lower):
    P = sorted([a for a in refs if a['manufacturer'] == vendor], key=lambda a: (a['tau'] is None, a['tau'] or 0))
    n, h = len(P), .38
    fig, axes = plt.subplots(1, 3, figsize=(21, max(3.2, n * .62 + 1.6)), dpi=130, sharey=True)
    panels = [('Mass (kg)', 'm', lambda b: b['mass_kg']), ('Axial length (mm)', 'L', lambda b: b['width_with_driver_m'] * 1000),
              ('Diameter (mm)', 'D', lambda b: b['dia_widest_m'] * 1000)]
    for ax, (title, ka, fb) in zip(axes, panels):
        xmax = max([a[ka] or 0 for a in P] + [fb(a['match']) for a in P if a['match']] + [1e-3])
        for i, a in enumerate(P):
            y, va, b = n - 1 - i, a[ka], a['match']
            if va: ax.barh(y + h / 2 + .01, va, height=h, color=BLUE, label='Commercial')
            if b:
                vb = fb(b); ax.barh(y - h / 2 - .01, vb, height=h, color=ORANGE, label='COMPAct metal (lightest match)')
                if va:
                    good = vb <= va
                    ax.text(max(va, vb) + xmax * .015, y, f'×{vb / va:.2f}', va='center', fontsize=9,
                            color=GOOD if good else INK, fontweight='bold' if good else 'normal')
                else:
                    ax.text(vb + xmax * .015, y - h / 2, 'no commercial value', va='center', fontsize=8, color=INK2)
            else:
                why = ('no COMPAct match' if a['tau'] and a['w0'] else
                       'not comparable: no ' + ' / '.join(k for k, v in (('peak torque', a['tau']), ('no-load speed', a['w0']), ('mass', a['m'])) if not v))
                x = (va or 0) + xmax * .015
                ax.text(x, y - (h / 2 if va else 0), why if ka == 'm' or va else ('' if ka != 'm' and not va and why.startswith('not') else why),
                        va='center', fontsize=8.5, color='#c0392b' if why == 'no COMPAct match' else INK2, style='italic')
                if not va and ka == 'L' and a['match'] is None and why == 'no COMPAct match':
                    pass
        ax.set_title(title, loc='left', fontsize=12, color=INK)
        ax.set_xlim(0, xmax * 1.3); ax.grid(True, axis='x', color=GRID); ax.set_axisbelow(True)
        for s in ('top', 'right', 'left'): ax.spines[s].set_visible(False)
        ax.spines['bottom'].set_color('#c2c2c2'); ax.tick_params(colors=INK2, length=0)
    lab = []
    for a in P:
        spec = f"{a['tau']:g} N·m, {a['w0']:.1f} rad/s" if a['tau'] and a['w0'] else (f"{a['tau']:g} N·m" if a['tau'] else 'no specs')
        b = a['match']
        lab.append(f"{a['actuator']}  ({spec})\n" + (f"→ {b['motor']} {b['gb_type'].upper()} {b['ratio']:.1f}:1" if b else '→ none'))
    axes[0].set_yticks(range(n)); axes[0].set_yticklabels(lab[::-1], fontsize=8.5, color=INK); axes[0].set_ylim(-.7, n - .3)
    hd, lb = axes[0].get_legend_handles_labels(); hd2, lb2 = axes[1].get_legend_handles_labels()
    leg = dict(zip(lb + lb2, hd + hd2))
    fig.legend(leg.values(), leg.keys(), loc='upper right', ncol=2, frameon=False, fontsize=9.5)
    fig.suptitle(f'{vendor}: commercial vs COMPAct metal (map {V})', x=.01, ha='left', fontsize=13, color=INK)
    fig.text(.01, .005, 'Match: lightest map '+V+' metal design with at least the commercial peak torque and no-load speed. ×n = COMPAct / commercial '
             '(green: COMPAct smaller). COMPAct mass has no driver board; COMPAct length includes the driver mount; COMPAct diameter is its widest part.', fontsize=7.5, color=INK2)
    fig.tight_layout(rect=(0, .02, 1, .96))
    fig.savefig(out / f"{vendor.lower().replace(' ', '_')}.png"); plt.close(fig)
    print(vendor, n, 'matched', sum(1 for a in P if a['match']))
