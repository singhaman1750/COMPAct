import os
V = os.environ.get('MAP', 'v5')  # map version: v4, v5, ...
os.makedirs(V, exist_ok=True)
import runpy, io, contextlib, statistics as st, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator
with contextlib.redirect_stdout(io.StringIO()): g=runpy.run_path('cmp105.py')
res=[r for r in g['res'] if not r['a']['dup']]
C={'metal':'#257de0','3dp':'#f47230'}; INK,INK2,GRID='#191919','#666666','#e7e7e7'
fig,axes=plt.subplots(1,4,figsize=(23,6.6),dpi=140,gridspec_kw={'width_ratios':[1.35,1,1,1]})
ax=axes[0]
for mat,lab in (('3dp','COMPAct 3D-printed'),('metal','COMPAct metal')):
    pts=[(r[mat+'_light']['width_with_driver_m']*1000/r['a']['L'], r[mat+'_light']['mass_kg']/r['a']['m']) for r in res if r[mat+'_light'] and r['a']['L']]
    ax.scatter(*zip(*pts),s=34,color=C[mat],alpha=.85,edgecolor='white',linewidth=.8,label=f'{lab} (n={len(pts)})',zorder=3)
ax.set_xscale('log'); ax.set_yscale('log')
tk=[0.5,0.75,1,1.5,2,3]
for f in (ax.xaxis,ax.yaxis):
    f.set_major_locator(FixedLocator(tk)); f.set_minor_locator(NullLocator()); f.set_major_formatter(FuncFormatter(lambda v,_:f'×{v:g}'))
ax.set_xlim(.45,3.3); ax.set_ylim(.55,3)
ax.axhline(1,color='#c2c2c2',lw=1); ax.axvline(1,color='#c2c2c2',lw=1)
ax.fill_between([.45,1],.55,1,color='#008a17',alpha=.07,zorder=0)
ax.text(.47,.57,'lighter and shorter',color='#006c10',fontsize=9,va='bottom')
ax.text(3.2,2.9,'heavier and longer',color=INK2,fontsize=9,ha='right',va='top')
ax.set_xlabel('Axial length, COMPAct / commercial (COMPAct incl. driver mount)',color=INK2)
ax.set_ylabel('Mass, COMPAct / commercial',color=INK2)
ax.set_title('Lightest COMPAct design per commercial actuator',loc='left',color=INK,fontsize=12)
ax.legend(frameon=False,loc='upper left',fontsize=9)
bands=[(0,10,'< 10'),(10,25,'10–25'),(25,60,'25–60'),(60,1000,'≥ 60')]
for ax,(title,fn,key) in zip(axes[1:],(('Median mass ratio by peak torque (N·m)',lambda r,m:r[m+'_light']['mass_kg']/r['a']['m'],'L'),
                                     ('Median length ratio by peak torque (N·m)',lambda r,m:r[m+'_light']['width_with_driver_m']*1000/r['a']['L'],'L'),
                                     ('Median diameter ratio by peak torque (N·m)',lambda r,m:r[m+'_light']['dia_widest_m']*1000/r['a']['D'],'D'))):
    h=.38
    for j,mat in enumerate(('metal','3dp')):
        for i,(lo,hi,lab) in enumerate(bands):
            v=[fn(r,mat) for r in res if r[mat+'_light'] and r['a'][key] and lo<=r['a']['tau']<hi]
            y=len(bands)-1-i+(h/2+.01)*(1 if j==0 else -1)
            ax.barh(y,st.median(v),height=h,color=C[mat],label=('COMPAct metal' if mat=='metal' else 'COMPAct 3D-printed') if i==0 else None)
            ax.text(st.median(v)+.03,y,f'×{st.median(v):.2f}  (n={len(v)})',va='center',fontsize=8.5,color=INK)
    ax.axvline(1,color=INK2,lw=1,ls='--'); ax.text(1.0,-.62,' commercial = ×1',fontsize=8,color=INK2,va='bottom')
    ax.set_yticks(range(len(bands))); ax.set_yticklabels([b[2] for b in bands][::-1],color=INK); ax.set_ylim(-.7,len(bands)-.35)
    ax.set_xlim(0,2.6); ax.grid(True,axis='x',color=GRID); ax.set_axisbelow(True)
    ax.set_title(title,loc='left',color=INK,fontsize=12)
for ax in axes:
    for s in ('top','right'): ax.spines[s].set_visible(False)
    ax.spines['left'].set_color('#c2c2c2'); ax.spines['bottom'].set_color('#c2c2c2'); ax.tick_params(colors=INK2,length=0)
axes[1].legend(frameon=False,loc='lower right',fontsize=9)
fig.text(.01,.01,'90 commercial actuators (105 rows; 13 lack torque, speed or mass; 2 exact duplicates dropped). A match is any map '+V+' design with at least the commercial peak torque and '
         'no-load speed, carrying full motor torque. COMPAct diameter is its widest part.\nCOMPAct mass has no driver board (most commercial masses include one). Unmatched (> 140 N·m): X12-320, X15-450, AKE90-8, J100-116P, J100-64P, '
         'EC-A10020-P2-24, EC-A13715 (+ B1-16 for 3dp).',fontsize=8.5,color=INK2)
fig.tight_layout(rect=(0,.05,1,1)); fig.savefig(f'{V}/summary.png'); print('ok')

# full table
L=['| commercial | status | kg | N·m | rad/s | Ø×L mm | metal lightest match | kg | Ø×L mm | mass × | length × | 3dp lightest match | kg | mass × | length × |','|'+'---|'*15]
for r in sorted(res,key=lambda r:r['a']['tau']):
    a=r['a']; s=f"| {a['manufacturer']} {a['actuator']} | {a['catalogue_status']} | {a['m']:.3f} | {a['tau']:g} | {a['w0']:.1f} | {a['D'] or 0:.0f}×{a['L'] or 0:.0f} |"
    for mat in ('metal','3dp'):
        b=r[mat+'_light']
        if not b: s+=' none |'+(' | | | |' if mat=='metal' else ' | | |'); continue
        lr=f"{b['width_with_driver_m']*1000/a['L']:.2f}" if a['L'] else '-'
        if mat=='metal': s+=f" {b['motor']} {b['gb_type'].upper()} {b['ratio']:.1f}:1 | {b['mass_kg']:.3f} | {b['dia_widest_m']*1000:.0f}×{b['width_with_driver_m']*1000:.0f} | {b['mass_kg']/a['m']:.2f} | {lr} |"
        else: s+=f" {b['motor']} {b['gb_type'].upper()} {b['ratio']:.1f}:1 | {b['mass_kg']:.3f} | {b['mass_kg']/a['m']:.2f} | {lr} |"
    L.append(s)
open(f'{V}/per_actuator_table.md','w',encoding='utf-8').write('\n'.join(L)+'\n')
