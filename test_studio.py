"""Run with Python after installing Plotly. Numerical/visual helpers, no Streamlit runtime."""
import csv, io, json
from pathlib import Path
from xml.etree import ElementTree
from model import solve, DEFAULT, sweep, missions
from advanced import losses, pressure_grid, interpretation
from studio_visuals import plant, cycle_plot, energy, sweep_plot, design_map, pressure_map, comparison, grid_csv
from model import STUDIES

if __name__=='__main__':
    r=solve(paths=True); i=solve({'turbine':100,'pump':100},paths=True)
    assert abs(r['power']-10.687527)<1e-5
    assert abs(solve({'flow':20})['power']-2*r['power'])<1e-8
    assert abs(solve({'flow':20})['eff']-r['eff'])<1e-9
    assert i['eff']>r['eff']
    assert max(abs(v) for v in losses(i).values())<1e-7
    assert losses(r)['turbine']>losses(r)['pump']>0
    assert abs(sum(losses(r,40).values())/sum(losses(r,25).values())-313.15/298.15)<1e-9
    for flag in (True,False):
        svg=plant(r,flag).split('<svg',1)[1].split('</svg>',1)[0]
        ElementTree.fromstring('<svg'+svg+'</svg>')
        assert ('animateMotion' in svg)==flag
    for kind in ('T–s','P–h','h–s'):cycle_plot(r,kind,i).to_json()
    energy(r).to_json(); comparison(r,i).to_json()
    for key in STUDIES:sweep_plot(sweep(key),key,STUDIES[key][2]).to_json()
    p=dict(boiler=4,condenser=5,temp=600,flow=20,turbine=95,pump=90)
    rows,best=pressure_grid(p,step=5)
    assert len(rows)==140 and sum(z['feasible'] for z in rows)==48
    assert best and all(g['passed'] for g in missions(best)[:4])
    assert best['eff']==max(z['eff'] for z in rows if z['feasible'])
    assert all(z['params']['flow']==20 for z in rows)
    assert pressure_grid(p,min_power=100,step=5)[1] is None
    assert len(list(csv.DictReader(io.StringIO(grid_csv(rows)))))==140
    design_map(rows,best,r).to_json();pressure_map(rows,best).to_json()
    assert 'Several controls changed' in interpretation(best,r)
    result={'baseline_exergy_MW':losses(r),'ideal_power_MW':i['power'],'ideal_eff_pct':i['eff'],'sample_count':len(rows),'feasible_count':sum(z['feasible'] for z in rows),'best':{k:best[k] for k in ('params','power','eff','dry')}}
    out=Path(__file__).parent/'results';(out/'studio_validation.json').write_text(json.dumps(result,indent=2));(out/'pressure_grid.csv').write_text(grid_csv(rows))
    from mission_lab import DEFINITIONS, evaluate, attempt, attempts_csv, BALANCED
    from studio_visuals import mission_board, performance_ribbon, state_profile
    assert len(DEFINITIONS)==8
    assert sum(g['passed'] for g in evaluate(solve()))==1
    assert sum(g['passed'] for g in evaluate(solve(BALANCED)))==7
    earned=set()
    for name,_,_,_,preset in DEFINITIONS:
        goals=evaluate(solve(preset)); assert next(g for g in goals if g['name']==name)['passed'],name
        earned.update(g['name'] for g in goals if g['passed'])
    assert len(earned)==8
    assert 'Cooling-duty manager' in attempts_csv([attempt(solve(BALANCED),1)])
    mission_board(evaluate(r)).to_json();performance_ribbon(r).to_json()
    for prop in ('t','p','h','s'):state_profile(r,prop).to_json()
    print('PASS: all eight missions individually achievable, history export and new charts.')
    print('PASS: baseline, scaling, ideal limit, exergy, SVG, 3 cycle plots, 6 sweeps, design grid, infeasible case, CSV and comparison.');print(json.dumps(result,indent=2))
