import os
V = os.environ.get('MAP', 'v5')  # map version: v4, v5, ...
os.makedirs(V, exist_ok=True)
import runpy, io, contextlib, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
with contextlib.redirect_stdout(io.StringIO()): g=runpy.run_path('cmp105.py')
P=[r for r in g['res'] if not r['a']['dup'] and r['metal_light']]
P.sort(key=lambda r:r['a']['tau'])
BLUE,ORANGE,GRID,INK,INK2='#257de0','#f47230','#e7e7e7','#191919','#666666'
n=len(P); h=.38
fig,axes=plt.subplots(1,3,figsize=(22,n*0.36+2),dpi=120,sharey=True)
panels=[('Mass (kg)',lambda a:a['m'],lambda b:b['mass_kg']),('Axial length (mm)',lambda a:a['L'],lambda b:b['width_with_driver_m']*1000),('Diameter (mm)',lambda a:a['D'],lambda b:b['dia_widest_m']*1000)]
for ax,(t,fa,fb) in zip(axes,panels):
    for i,r in enumerate(P):
        a,b=r['a'],r['metal_light']; y=n-1-i; va,vb=fa(a),fb(b)
        if va: ax.barh(y+h/2+.01,va,height=h,color=BLUE,label='Commercial' if i==0 else None)
        ax.barh(y-h/2-.01,vb,height=h,color=ORANGE,label='COMPAct metal (lightest match)' if i==0 else None)
        txt=f'×{vb/va:.2f}' if va else 'no commercial value'
        good=va and vb<=va
        ax.text(max(va or 0,vb)*1.02,y,txt,va='center',fontsize=7.5,color='#006c10' if good else INK,fontweight='bold' if good else 'normal')
    ax.set_title(t,loc='left',fontsize=13,color=INK); ax.grid(True,axis='x',color=GRID); ax.set_axisbelow(True)
    for s in ('top','right','left'): ax.spines[s].set_visible(False)
    ax.spines['bottom'].set_color('#c2c2c2'); ax.tick_params(colors=INK2,length=0)
    ax.set_xlim(0,max(max(fa(r['a']) or 0,fb(r['metal_light'])) for r in P)*1.15)
lab=[f"{r['a']['manufacturer']} {r['a']['actuator']}  ({r['a']['tau']:g} N·m)\n→ {r['metal_light']['motor']} {r['metal_light']['gb_type'].upper()} {r['metal_light']['ratio']:.1f}:1" for r in P]
axes[0].set_yticks(range(n)); axes[0].set_yticklabels(lab[::-1],fontsize=7,color=INK); axes[0].set_ylim(-.7,n-.3)
hd,lb=axes[0].get_legend_handles_labels()
fig.legend(hd,lb,loc='upper center',ncol=2,frameon=False,fontsize=10,bbox_to_anchor=(.6,.998))
fig.text(.01,.002,'Sorted by peak torque. Lightest map '+V+' metal design with at least the commercial peak torque and no-load speed. ×n = COMPAct / commercial (green: COMPAct smaller). '
         'COMPAct mass has no driver board; COMPAct length includes the driver mount; COMPAct diameter is its widest part.',fontsize=8,color=INK2)
fig.tight_layout(rect=(0,.006,1,.992)); fig.savefig(f'{V}/per_actuator_bars_metal.png'); print(n)
