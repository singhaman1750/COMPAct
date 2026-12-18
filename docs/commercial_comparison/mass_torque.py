import os
V = os.environ.get('MAP', 'v5')  # map version: v4, v5, ...
os.makedirs(V, exist_ok=True)
import runpy, io, contextlib, csv, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
with contextlib.redirect_stdout(io.StringIO()): g = runpy.run_path('cmp105.py')
res = [r for r in g['res'] if not r['a']['dup']]
C = {'metal': '#257de0', '3dp': '#f47230', 'com': '#5a5a5a'}; INK, INK2, GRID = '#191919', '#666666', '#e7e7e7'
# every commercial actuator with mass and peak torque (speed not needed for this plot)
seen, com = set(), []
for a in csv.DictReader(open('commercial_actuators.csv', encoding='utf-8')):
    try: m, t = float(a['mass_kg']), float(a['peak_torque_Nm'])
    except ValueError: continue
    k = (a['manufacturer'], a['actuator'], m, t)
    if k not in seen: seen.add(k); com.append((m, t))
fig, axes = plt.subplots(1, 2, figsize=(17, 7.5), dpi=140, sharex=True, sharey=True)
for ax, mat, lab in ((axes[0], 'metal', 'COMPAct metal'), (axes[1], '3dp', 'COMPAct 3D-printed')):
    pairs = [(r['a']['m'], r['a']['tau'], r[mat+'_light']['mass_kg'], r[mat+'_light']['peak_torque_out_Nm']) for r in res if r[mat+'_light']]
    for cm, ct, xm, xt in pairs:
        ax.plot([cm, xm], [ct, xt], color='#bdbdbd', lw=.8, zorder=1)
    ax.scatter(*zip(*com), s=40, color=C['com'], edgecolor='white', linewidth=.8, zorder=2, label=f'Commercial (n={len(com)})')
    ax.scatter([p[2] for p in pairs], [p[3] for p in pairs], s=40, color=C[mat], edgecolor='white', linewidth=.8, zorder=3,
               label=f'{lab}, lightest match (n={len(pairs)})')
    ax.set_xscale('log'); ax.set_yscale('log')
    ax.grid(True, which='major', color=GRID, lw=.8); ax.set_axisbelow(True)
    for s in ('top', 'right'): ax.spines[s].set_visible(False)
    for s in ('left', 'bottom'): ax.spines[s].set_color('#c2c2c2')
    ax.tick_params(colors=INK2)
    ax.set_xlabel('Mass (kg)', color=INK2)
    ax.set_title(f'{lab} vs commercial: peak torque against mass (map {V})', loc='left', color=INK, fontsize=12)
    ax.legend(frameon=False, loc='upper left', fontsize=9.5)
from matplotlib.ticker import FuncFormatter, FixedLocator, NullLocator
for f, tk in ((axes[0].xaxis, [0.15, 0.2, 0.3, 0.5, 0.7, 1, 1.5, 2, 3, 4]), (axes[0].yaxis, [3, 5, 10, 20, 50, 100, 200, 400])):
    f.set_major_locator(FixedLocator(tk)); f.set_minor_locator(NullLocator()); f.set_major_formatter(FuncFormatter(lambda v, _: f'{v:g}'))
axes[0].set_ylabel('Peak torque (N·m)', color=INK2)
fig.text(.01, .01, 'Grey lines join each commercial actuator to its lightest COMPAct match '
         '(≥ its peak torque and no-load speed, full motor torque carried). COMPAct mass has no driver board.',
         fontsize=8.5, color=INK2)
fig.tight_layout(rect=(0, .03, 1, 1)); fig.savefig(f'{V}/mass_vs_torque.png'); print(len(com), 'commercial')
