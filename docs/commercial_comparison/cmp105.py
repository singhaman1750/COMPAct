import os
V = os.environ.get('MAP', 'v5')  # map version: v4, v5, ...
os.makedirs(V, exist_ok=True)
import csv, statistics as st, json
T=f'../../tools/actuator_map/maps/{V}/'
F=('mass_kg','peak_torque_out_Nm','no_load_speed_out_rad_s','width_with_driver_m','width_body_m','dia_widest_m','dia_body_m','ratio','torque_carried_fraction')
def load(mat):
    rows=list(csv.DictReader(open(T+f'table_{mat}.csv',encoding='utf-8')))
    for r in rows:
        for k in F: r[k]=float(r[k]) if r[k] not in ('',None) else None
    return rows
D={m:load(m) for m in ('metal','3dp')}
refs=[]; skipped=[]
for a in csv.DictReader(open('commercial_actuators.csv',encoding='utf-8')):
    try: a.update(m=float(a['mass_kg']),tau=float(a['peak_torque_Nm']),w0=float(a['no_load_speed_rad_s']))
    except ValueError: skipped.append(a['actuator']); continue
    a['L']=float(a['length_m'])*1000 if a['length_m'] else None
    a['D']=float(a['diameter_m'])*1000 if a['diameter_m'] else None
    refs.append(a)
# drop exact duplicates (same mass, torque, speed, length) for stats
seen=set(); 
for a in refs:
    k=(a['m'],a['tau'],a['w0'],a['L']); a['dup']=k in seen; seen.add(k)
res=[]
for a in refs:
    r={'a':a}
    for mat,rows in D.items():
        m=[x for x in rows if x['peak_torque_out_Nm']>=a['tau'] and x['no_load_speed_out_rad_s']>=a['w0'] and (x['torque_carried_fraction'] or 1)>=0.999]
        r[mat+'_n']=len(m)
        r[mat+'_light']=min(m,key=lambda x:x['mass_kg']) if m else None
        r[mat+'_short']=min(m,key=lambda x:x['width_with_driver_m']) if m else None
        # Pareto: any design both lighter and shorter (with driver)?
        if a['L']:
            both=[x for x in m if x['mass_kg']<=a['m'] and x['width_with_driver_m']*1000<=a['L']]
            r[mat+'_both']=min(both,key=lambda x:x['mass_kg']) if both else None
            fitD=[x for x in m if a['D'] and x['dia_widest_m']*1000<=a['D']]
            r[mat+'_fitD']=min(fitD,key=lambda x:x['mass_kg']) if fitD else None
    res.append(r)
json.dump([{**{k:(v if not isinstance(v,dict) or k=='a' else {kk:v[kk] for kk in ('motor','gb_type','ratio','mass_kg','width_with_driver_m','width_body_m','dia_widest_m','peak_torque_out_Nm','no_load_speed_out_rad_s')}) for k,v in r.items()}} for r in res],open(f'{V}/cmp105.json','w'),indent=0,default=str)
print('usable',len(refs),'skipped',len(skipped),skipped)
print('unique',sum(not a['dup'] for a in refs))
for mat in ('metal','3dp'):
    U=[r for r in res if not r['a']['dup']]
    mt=[r for r in U if r[mat+'_light']]
    print(f'\n== {mat}: matched {len(mt)}/{len(U)} unique; unmatched:',[r['a']['actuator']+f" ({r['a']['tau']:g}Nm,{r['a']['w0']:.0f}rad/s)" for r in U if not r[mat+'_light']])
    mr=[r[mat+'_light']['mass_kg']/r['a']['m'] for r in mt]
    print(' lightest match: mass ratio median %.2f IQR %.2f-%.2f min %.2f max %.2f; lighter %d'%(st.median(mr),*st.quantiles(mr,n=4)[::2],min(mr),max(mr),sum(x<1 for x in mr)))
    lr=[r[mat+'_light']['width_with_driver_m']*1000/r['a']['L'] for r in mt if r['a']['L']]
    lb=[r[mat+'_light']['width_body_m']*1000/r['a']['L'] for r in mt if r['a']['L']]
    dr=[r[mat+'_light']['dia_widest_m']*1000/r['a']['D'] for r in mt if r['a']['D']]
    print(' lightest match: length(w/driver) ratio median %.2f; body-only %.2f; dia ratio median %.2f'%(st.median(lr),st.median(lb),st.median(dr)))
    sr=[r[mat+'_short']['width_with_driver_m']*1000/r['a']['L'] for r in mt if r['a']['L']]
    sm=[r[mat+'_short']['mass_kg']/r['a']['m'] for r in mt if r['a']['L']]
    print(' shortest match: length ratio median %.2f, shorter %d/%d; its mass ratio median %.2f'%(st.median(sr),sum(x<1 for x in sr),len(sr),st.median(sm)))
    print(' lighter AND shorter (w/ driver):',sum(1 for r in mt if r.get(mat+'_both')),[ (r['a']['actuator'], r[mat+'_both']['motor'],r[mat+'_both']['gb_type']) for r in mt if r.get(mat+'_both')])
    fd=[r for r in mt if r['a']['D']]
    print(' fits in commercial diameter: %d/%d'%(sum(1 for r in fd if r.get(mat+'_fitD')),len(fd)))
    # by manufacturer
    by={}
    for r in mt: by.setdefault(r['a']['manufacturer'],[]).append(r[mat+'_light']['mass_kg']/r['a']['m'])
    print(' by maker:',{k:(len(v),round(st.median(v),2)) for k,v in sorted(by.items())})
    for lo,hi in ((0,10),(10,25),(25,60),(60,1000)):
        v=[r[mat+'_light']['mass_kg']/r['a']['m'] for r in mt if lo<=r['a']['tau']<hi]
        l=[r[mat+'_light']['width_with_driver_m']*1000/r['a']['L'] for r in mt if lo<=r['a']['tau']<hi and r['a']['L']]
        if v: print(f'  τ {lo}-{hi}: n={len(v)} mass ratio median {st.median(v):.2f}, lighter {sum(x<1 for x in v)}; length ratio median {st.median(l):.2f}')
