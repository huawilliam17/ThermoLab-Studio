"""Steady-state nonideal Rankine cycle and parameter studies."""
from steam import region,sat,inverse,mix
from functools import lru_cache
DEFAULT=dict(boiler=8,condenser=10,temp=500,flow=10,turbine=85,pump=80)
BOUNDS=dict(boiler=(2,15),condenser=(5,50),temp=(400,600),flow=(1,30),turbine=(60,100),pump=(60,100))
STUDIES={'boiler':(2,15,'Boiler pressure (MPa)'), 'condenser':(5,50,'Condenser pressure (kPa)'), 'temp':(400,600,'Turbine inlet temperature (°C)'), 'turbine':(60,100,'Turbine efficiency (%)'), 'flow':(1,30,'Mass flow (kg/s)'), 'pump':(60,100,'Pump efficiency (%)')}
def solve(params=None,tol=1e-8,paths=False):
    a=DEFAULT.copy(); a.update(params or {})
    for k,(lo,hi) in BOUNDS.items():
        if not lo<=a[k]<=hi: raise ValueError(f'{k} must be between {lo} and {hi}')
    ph=a['boiler']; pl=a['condenser']/1000; m=a['flow']
    z1=sat(pl)[0]; z2s=inverse(ph,'s',z1['s'],tol); wp=(z2s['h']-z1['h'])/(a['pump']/100)
    z2=inverse(ph,'h',z1['h']+wp,tol); z3=region(ph,a['temp']+273.15,2)
    z4s=inverse(pl,'s',z3['s'],tol); wt=(z3['h']-z4s['h'])*(a['turbine']/100)
    z4=inverse(pl,'h',z3['h']-wt,tol)
    qi=z3['h']-z2['h']; qo=z4['h']-z1['h']; net=wt-wp
    # Shaft work is determined from isentropic reference states, independently of recovered actual states.
    res=m*(qi-qo-net); x=z4['x']; dry=x if x is not None else (1. if z4['phase']=='Superheated' else 0.)
    states=[z1,z2,z3,z4]; out=dict(params=a,states=states,wp=wp,wt=wt,qi=qi,qo=qo,net=net,power=m*net/1000,eff=100*net/qi,heat=m*qi/1000,reject=m*qo/1000,pumpMW=m*wp/1000,turbineMW=m*wt/1000,dry=dry,quality=x,res=res,mass_res=0.,rel=100*abs(res)/(m*qi),pump_res=m*(z2['h']-z1['h']-wp),turbine_res=m*(z3['h']-z4['h']-wt),sgen_p=m*(z2['s']-z1['s']),sgen_t=m*(z4['s']-z3['s']),ideal=[z2s,z4s])
    if paths:
        # Isobaric boiler/condenser paths use actual equilibrium properties; adiabatic paths are endpoint guides.
        def isobar(p,h1,h2): return [inverse(p,'h',h1+(h2-h1)*i/40) for i in range(41)]
        out['paths']=[[z1,z2],isobar(ph,z2['h'],z3['h']),[z3,z4],isobar(pl,z4['h'],z1['h'])]
    return out
@lru_cache(maxsize=1)
def envelope():
    # Truncated saturation boundaries: region 3 near critical is intentionally not evaluated.
    ps=[.001*(16/.001)**(i/100) for i in range(101)]
    return [[sat(p)[j] for p in ps] for j in (0,1)]
def sweep(key,params=None):
    lo,hi,_=STUDIES[key]; a=DEFAULT.copy(); a.update(params or {})
    return [solve({**a,key:lo+(hi-lo)*i/12}) for i in range(13)]
def missions(r):
    return [dict(name='Dispatch operator',goal='Net power ≥ 10 MW',passed=r['power']>=10,progress=r['power']/10),dict(name='Efficiency engineer',goal='Thermal efficiency ≥ 35%',passed=r['eff']>=35,progress=r['eff']/35),dict(name='Blade protection',goal='Exit vapor fraction ≥ 0.90 (or superheated)',passed=r['dry']>=.9,progress=r['dry']/.9),dict(name='Balanced plant',goal='≥ 12 MW, ≥ 34% efficiency, vapor fraction ≥ 0.90',passed=r['power']>=12 and r['eff']>=34 and r['dry']>=.9,progress=min(r['power']/12,r['eff']/34,r['dry']/.9))]
