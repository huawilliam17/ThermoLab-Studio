"""Reproduce the numerical checks and CSV investigations with standard Python."""
import csv,json,itertools,math
from pathlib import Path
from steam import region,tsat
from model import solve,sweep,missions,DEFAULT,BOUNDS,STUDIES
OUT=Path(__file__).resolve().parent/'results'; OUT.mkdir(exist_ok=True)
def run():
    checks=[]
    for p,t,r,refs in [(3,300,1,(115.331273,.392294792,.00100215168)),(80,300,1,(184.142828,.368563852,.000971180894)),(3,500,1,(975.542239,2.58041912,.001202418)),(.0035,300,2,(2549.91145,8.52238967,39.4913866)),(.0035,700,2,(3335.68375,10.1749996,92.3015898)),(30,700,2,(2631.49474,5.17540298,.00542946619))]:
        z=region(p,t,r)
        for k,ref in zip(('h','s','v'),refs): checks.append(dict(test=f'R{r}: {p} MPa, {t} K, {k}',ref=ref,actual=z[k],rel_pct=abs((z[k]-ref)/ref)*100))
    for p,ref in [(.1,372.755919),(1,453.035632),(10,584.149488)]:
        val=tsat(p); checks.append(dict(test=f'Tsat {p} MPa',ref=ref,actual=val,rel_pct=abs((val-ref)/ref)*100))
    assert max(c['rel_pct'] for c in checks)<.0001
    base=solve(); ideal=solve(dict(turbine=100,pump=100)); coarse=solve(tol=1e-5)
    # Independent rounded reference calculation from tabulated saturation and superheated values.
    # Use rounded IF97 table values here; the published point checks above are independent of our implementation.
    hf=191.81; sf=.6492; hg=2583.89; sg=8.1489; vf=.0010103; h3=3399.37; s3=6.72638
    x=(s3-sf)/(sg-sf); h4s=hf+x*(hg-hf); wp=vf*(8000-10)/.80; wt=.85*(h3-h4s); q=h3-hf-wp
    hand=dict(wp=wp,wt=wt,power=10*(wt-wp)/1000,eff=100*(wt-wp)/q,x_ideal=x)
    cases=[solve(dict(zip(BOUNDS,v))) for v in itertools.product(*[list(x) for x in BOUNDS.values()])]
    assert all(0<r['eff']<100 and r['power']>0 and r['sgen_p']>=-1e-5 and r['sgen_t']>=-1e-5 for r in cases)
    assert all(abs(r['res'])<1e-4 for r in cases)
    # Grid search is a reproducible feasibility check, not a global optimizer.
    feasible=[]; mission_counts={g["name"]:0 for g in missions(base)}
    for p,pc,t,et in itertools.product([4,6,8,10,12,15],[5,10,20,30,40,50],[500,550,600],[85,90,95,100]):
        r=solve(dict(boiler=p,condenser=pc,temp=t,turbine=et,flow=20,pump=90))
        goals=missions(r)
        for goal in goals: mission_counts[goal['name']]+=int(goal['passed'])
        if all(m['passed'] for m in goals[:4]): feasible.append(r)
    best=max(feasible,key=lambda r:r['eff']); assert all(m['passed'] for m in missions(best)[:4])
    for k in STUDIES:
        rows=sweep(k); columns=list(DEFAULT)+['eff','power','dry','wt','wp','qi','qo','res']
        with open(OUT/f'{k}_sweep.csv','w',newline='') as file:
            writer=csv.writer(file); writer.writerow(columns)
            for r in rows: writer.writerow([r['params'][j] for j in DEFAULT]+[r[j] for j in columns[len(DEFAULT):]])
    with open(OUT/'property_validation.csv','w',newline='') as file:
        w=csv.DictWriter(file,fieldnames=checks[0]); w.writeheader(); w.writerows(checks)
    summary=dict(base=base,ideal=ideal,hand=hand,best=best,checks=checks,corners=len(cases),max_energy=max(abs(r['res']) for r in cases),min_entropy=min(min(r['sgen_p'],r['sgen_t']) for r in cases),max_mass=max(abs(r['mass_res']) for r in cases),coarse_delta=abs(base['power']-coarse['power']),feasible=len(feasible),mission_counts=mission_counts)
    (OUT/'validation.json').write_text(json.dumps(summary,indent=2)); print('PASS:',len(checks),'property checks;',len(cases),'corner cases;',len(feasible),'feasible mission cases. Best:',best['params'],best['eff'],best['power'],best['dry']); return summary
if __name__=='__main__':run()
