"""Eight measurable teaching challenges; all results evaluated on unrounded solver data."""
import csv
import io
from model import DEFAULT
from advanced import losses

BALANCED = dict(boiler=4, condenser=5, temp=600, flow=20, turbine=95, pump=90)
# Each tuple: metric, relation, target, unit, label.  The 90% quality target is illustrative.
DEFINITIONS = [
    ('Dispatch operator', 'Meet a basic electrical-dispatch proxy (net shaft power).', [('power','>=',10,'MW','Net power')], 'Increase flow or specific turbine work.', {**DEFAULT}),
    ('Efficiency engineer', 'Convert more supplied heat into net work.', [('eff','>=',35,'%','Thermal efficiency')], 'Raise superheat or turbine efficiency; inspect moisture.', BALANCED),
    ('Blade protection', 'Limit moisture at turbine exhaust.', [('vapor','>=',90,'%','Exhaust vapor fraction')], 'Raise superheat or condenser pressure; inspect efficiency.', {**DEFAULT,'temp':600,'condenser':30}),
    ('Balanced plant', 'Meet three simultaneous operating requirements.', [('power','>=',12,'MW','Net power'),('eff','>=',34,'%','Thermal efficiency'),('vapor','>=',90,'%','Exhaust vapor fraction')], 'Balance pressure, superheat, flow and efficiencies.', BALANCED),
    ('Peak dispatch', 'Meet a higher load while retaining the moisture criterion.', [('power','>=',25,'MW','Net power'),('vapor','>=',90,'%','Exhaust vapor fraction')], 'Increase flow without sacrificing dryness.', BALANCED),
    ('Auxiliary power audit', 'Limit pump shaft consumption relative to gross turbine work.', [('pump_share','<=',0.5,'%','Pump / turbine work'),('power','>=',10,'MW','Net power')], 'Reduce pump work with lower boiler pressure or higher pump efficiency.', BALANCED),
    ('Cooling-duty manager', 'Supply useful output within a condenser heat-rejection budget.', [('reject','<=',25,'MW','Condenser heat'),('power','>=',12,'MW','Net power')], 'Find an efficient operating point at moderate flow.', {**BALANCED,'flow':10}),
    ('Irreversibility investigator', 'Reduce specific lost work in the two adiabatic devices at 25 °C.', [('exergy_specific','<=',80,'kJ/kg','Pump + turbine destroyed exergy'),('vapor','>=',90,'%','Exhaust vapor fraction')], 'Increase component efficiencies and offset wetter expansion with superheat.', BALANCED),
]

def values(r):
    return dict(power=r['power'],eff=r['eff'],vapor=100*r['dry'],reject=r['reject'],
                pump_share=100*r['wp']/r['wt'],exergy_specific=1000*sum(losses(r,25).values())/r['params']['flow'])

def evaluate(r):
    metrics=values(r); out=[]
    for name,description,criteria,hint,preset in DEFINITIONS:
        checks=[]
        for key,relation,target,unit,label in criteria:
            actual=metrics[key]; passed=actual>=target if relation=='>=' else actual<=target
            ratio=actual/target if relation=='>=' else (target/actual if actual>0 else 1.)
            margin=actual-target if relation=='>=' else target-actual
            checks.append(dict(key=key,label=label,relation=relation,target=target,unit=unit,actual=actual,passed=passed,margin=margin,ratio=ratio))
        out.append(dict(name=name,description=description,checks=checks,hint=hint,preset=preset,passed=all(c['passed'] for c in checks),progress=min(c['ratio'] for c in checks),goal='; '.join(f"{c['label']} {c['relation']} {c['target']:g} {c['unit']}" for c in checks)))
    return out

def attempt(r,number):
    results=evaluate(r)
    return {'attempt':number,**r['params'],**values(r),'passed_count':sum(g['passed'] for g in results),**{g['name']:g['passed'] for g in results}}

def attempts_csv(rows):
    if not rows:return ''
    f=io.StringIO(); w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows);return f.getvalue()
