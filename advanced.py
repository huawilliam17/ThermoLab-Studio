"""Second-law diagnostics and finite, constrained design-space exploration."""
from model import solve, BOUNDS


def losses(r, ambient_c=25):
    """Gouy-Stodola for adiabatic devices only, in MW. No reservoir model implied."""
    t0 = ambient_c + 273.15
    # Suppress negligible negative roundoff at an exactly isentropic limit.
    return {name: t0*(0.0 if -1e-8 < r[key] < 0 else r[key])/1000
            for name,key in [('pump','sgen_p'),('turbine','sgen_t')]}


def pressure_grid(params, min_power=12, min_eff=34, min_dry=.9, step=2):
    """Discrete pressure sweep; all other inputs fixed. Feasibility uses unrounded results."""
    boilers = list(range(2,16))
    condensers = sorted(set(range(5,51,step)) | {50})
    rows = []
    for boiler in boilers:
        for condenser in condensers:
            r = solve({**params,'boiler':boiler,'condenser':condenser})
            r['feasible'] = r['power']>=min_power and r['eff']>=min_eff and r['dry']>=min_dry
            rows.append(r)
    best = max((r for r in rows if r['feasible']),key=lambda r:r['eff'],default=None)
    return rows,best


def interpretation(r, baseline):
    """Describe measured differences, without attributing multi-input changes to one cause."""
    changed = [k for k in r['params'] if r['params'][k]!=baseline['params'][k]]
    d = f"Relative to baseline: power {r['power']-baseline['power']:+.2f} MW; efficiency {r['eff']-baseline['eff']:+.2f} percentage points; exhaust vapor {100*(r['dry']-baseline['dry']):+.2f} percentage points."
    reasons = {'boiler':'At fixed inlet temperature, increased boiler pressure can improve efficiency while making the exhaust wetter.', 'condenser':'Higher exhaust pressure reduces expansion work but generally improves exhaust dryness.', 'temp':'Superheating raises the available turbine enthalpy drop and usually improves exhaust dryness.', 'flow':'At fixed state conditions, power and heat rates scale with mass flow; thermal efficiency does not.', 'turbine':'A higher turbine efficiency extracts more enthalpy as work and can increase exhaust moisture.', 'pump':'Higher pump efficiency reduces shaft work consumption and slightly increases boiler heat demand.'}
    return d + (' '+reasons[changed[0]] if len(changed)==1 else (' Several controls changed; use a one-factor sweep to isolate causes.' if changed else ' All operating inputs are at baseline.'))
