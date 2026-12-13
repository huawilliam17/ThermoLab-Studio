"""ThermoLab Studio: Streamlit interface. Run with python -m streamlit run app.py."""
import streamlit as st
import streamlit.components.v1 as components
import plotly.graph_objects as go
from model import DEFAULT, BOUNDS, STUDIES, solve, sweep, missions
from advanced import losses, pressure_grid, interpretation
from mission_lab import DEFINITIONS, BALANCED, attempt, attempts_csv, values
from studio_visuals import mission_board, performance_ribbon, state_profile
from studio_visuals import (plant, cycle_plot, energy, sweep_plot, design_map,
                            pressure_map, comparison, csv_data, grid_csv, quality_label, style, CYAN, GOLD, GREEN)

st.set_page_config(page_title='ThermoLab Studio | AME 310',page_icon='⚙️',layout='wide')
st.markdown('''<style>
.block-container{padding-top:2.2rem;max-width:1550px} [data-testid="stMetric"]{background:linear-gradient(125deg,#13263a,#0f1f32);border:1px solid #2c4056;border-radius:12px;padding:15px 17px} [data-testid="stMetricValue"]{color:#47d9e8;font-weight:650} [data-testid="stSidebar"]{border-right:1px solid #2c4056} h1,h2,h3{letter-spacing:-.025em} .eyebrow{color:#47d9e8;font-size:.77rem;letter-spacing:.18em;font-weight:700} .hero{padding:16px 0 6px} .hero h1{font-size:2.55rem;margin:0;background:linear-gradient(90deg,#e7eef9,#47d9e8);-webkit-background-clip:text;-webkit-text-fill-color:transparent} [data-testid="stMetric"]:hover{border-color:#47d9e8} [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p{font-size:.90rem} .hero p{color:#91a6bc;margin-top:4px} .status{display:inline-block;padding:5px 10px;border:1px solid #42647a;border-radius:20px;color:#a5dbe3;font-size:.78rem} div[data-testid="stVerticalBlockBorderWrapper"]{border-color:#2c4056;border-radius:12px}
</style>''',unsafe_allow_html=True)
LABELS={k:v[2] for k,v in STUDIES.items()}
HINTS=dict(boiler='High-side pressure. Higher pressure can increase efficiency at the expense of exhaust quality.',condenser='Low-side pressure. Lower pressure increases expansion but may increase wetness.',temp='Superheated steam temperature at turbine inlet.',flow='Mass circulating per second; changes rates but not state properties.',turbine='Actual divided by isentropic turbine work.',pump='Isentropic divided by actual pump work.')
OPTIMAL=dict(boiler=4,condenser=5,temp=600,flow=20,turbine=95,pump=90)
PRESETS={'Baseline':DEFAULT,'Balanced / feasible':OPTIMAL,'High power':{**DEFAULT,'flow':30},'Drier exhaust':{**DEFAULT,'temp':600,'condenser':30},'Ideal components':{**DEFAULT,'turbine':100,'pump':100}}
PAGES=['Control room','Cycle explorer','Missions','Comparison','Investigations','Design optimizer','Second-law lab','Model & validation']

@st.cache_data(show_spinner=False)
def calculate(params,paths=False):return solve(params,paths=paths)
@st.cache_data(show_spinner=False)
def calculate_sweep(key,params):return sweep(key,params)
@st.cache_data(show_spinner=False)
def calculate_grid(params,power,eff,dry,step):return pressure_grid(params,power,eff,dry,step)

def load(params):
    for k,v in params.items():st.session_state[k]=int(v)
    st.session_state.paused=False

def chart(fig):st.plotly_chart(fig,use_container_width=True,theme=None,config={'displaylogo':False,'scrollZoom':True})
def state_table(r):
    st.dataframe([{'State':str(i),'Pressure (MPa)':round(z['p'],4),'T (°C)':round(z['t']-273.15,2),'h (kJ/kg)':round(z['h'],3),'s (kJ/kg K)':round(z['s'],5),'v (m³/kg)':round(z['v'],6),'Phase':z['phase'],'Quality x':None if z['x'] is None else round(z['x'],5)} for i,z in enumerate(r['states'],1)],hide_index=True,use_container_width=True)

def hero(n,title,description):
    st.markdown(f'<div class="hero"><div class="eyebrow">THERMOLAB STUDIO / {n} &nbsp;·&nbsp; AME 310</div><h1>{title}</h1><p>{description}</p></div>',unsafe_allow_html=True)

for key,value in DEFAULT.items():st.session_state.setdefault(key,value)
for key,value in {'paused':False,'case_a':None,'case_b':None,'study':None,'grid':None,'attempts':0,'mission_log':[]}.items():st.session_state.setdefault(key,value)
with st.sidebar:
    st.markdown('<div class="eyebrow">VIRTUAL POWER PLANT</div>',unsafe_allow_html=True)
    st.title('ThermoLab')
    mode=st.radio('Laboratory mode',PAGES,label_visibility='collapsed')
    st.divider();st.markdown('**Operating conditions**')
    preset=st.selectbox('Load a scenario',list(PRESETS))
    st.button('Apply scenario',on_click=load,args=(PRESETS[preset],),use_container_width=True)
    st.button('Reset to baseline',on_click=load,args=(DEFAULT,),use_container_width=True)
    for key,(lo,hi) in BOUNDS.items():st.slider(LABELS[key],int(lo),int(hi),step=5 if key=='temp' else 1,key=key,help=HINTS[key])
    st.toggle('Pause display',key='paused',help='Freeze the last solved case. Resume to apply pending settings.')
    st.caption('Steady-state snapshots • no physical startup dynamics')
params={k:st.session_state[k] for k in DEFAULT}
if not st.session_state.paused or 'display_result' not in st.session_state:st.session_state.display_result=calculate(params,True)
r=st.session_state.display_result;base=calculate(DEFAULT)
headers={'Control room':('01','Plant control room','Operate the cycle and observe the effect of every engineering decision.'),'Cycle explorer':('02','Thermodynamic cycle explorer','Inspect the states and overlay reversible component references.'),'Missions':('03','Mission command center','Eight engineering challenges. Explore trade-offs, verify constraints and log operating decisions.'),'Comparison':('04','Scenario comparison','Capture, restore and compare two operating strategies.'),'Investigations':('05','Investigation laboratory','Isolate one independent variable while keeping five inputs fixed.'),'Design optimizer':('06','Constrained design space','Search a finite pressure grid for the highest-efficiency feasible sample.'),'Second-law lab':('07','Irreversibility laboratory','Quantify entropy generation and lost work in adiabatic devices.'),'Model & validation':('08','Model assurance','Trace the equations, assumptions and numerical residuals.')}
hero(*headers[mode]);st.markdown(f'<span class="status">{"DISPLAY PAUSED" if st.session_state.paused else "● LIVE · IF97 ENGINE"}</span>',unsafe_allow_html=True)
if st.session_state.paused:st.info('Display paused; results below reflect the last solved inputs. Resume to apply slider changes.')
cols=st.columns(4)
cols[0].metric('Net shaft power',f"{r['power']:.2f} MW",f"{r['power']-base['power']:+.2f} MW")
cols[1].metric('Thermal efficiency',f"{r['eff']:.2f}%",f"{r['eff']-base['eff']:+.2f} pp")
cols[2].metric('Exhaust quality / phase',quality_label(r),f"{100*(r['dry']-base['dry']):+.2f} pp vapor")
cols[3].metric('Boiler heat input',f"{r['heat']:.2f} MW",f"{r['heat']-base['heat']:+.2f} MW",delta_color='off')
if r['dry']<.9:st.warning('Moisture study criterion not met: exhaust vapor fraction below 90%. This is an educational threshold, not a certified equipment limit.')
else:st.success('Exhaust meets the educational 90% vapor criterion.')

if mode=='Control room':
    components.html(plant(r,not st.session_state.paused),height=475,scrolling=False)
    st.caption('Animated flow represents direction only. All pressures, temperatures and rates are computed values.')
    left,right=st.columns([1.4,1])
    with left:
        st.subheader('Energy routing');chart(energy(r));st.caption('Cycle boundary: heat input splits into net shaft output and condenser heat rejection; pump work is internal to the net-work calculation.')
    with right:
        st.subheader('Operator insights');st.info(interpretation(r,base))
        st.markdown('**Exhaust vapor fraction**');st.progress(float(r['dry']),text=f"{100*r['dry']:.2f}% vapor by mass")
        st.markdown(f"Liquid fraction: **{100*(1-r['dry']):.2f}%** · 90% vapor study threshold")
        st.markdown('**Component power**');c=st.columns(2);c[0].metric('Turbine',f"{r['turbineMW']:.2f} MW");c[1].metric('Pump draw',f"{r['pumpMW']:.3f} MW")
    st.subheader('Component inspector')
    left,right=st.columns([1,1.2])
    with left:
        device=st.selectbox('Inspect equipment',['Pump','Boiler','Turbine','Condenser'])
        idx=['Pump','Boiler','Turbine','Condenser'].index(device)
        a,b=r['states'][idx],r['states'][(idx+1)%4]
        k,rate,desc=[('wp','pumpMW','Work input'),('qi','heat','Heat input'),('wt','turbineMW','Work output'),('qo','reject','Heat rejection')][idx]
        st.metric(desc,f"{r[rate]:.3f} MW");st.caption(f"Specific transfer: {r[k]:.3f} kJ/kg")
        st.dataframe([{'Property':'Pressure (MPa)','In':a['p'],'Out':b['p']},{'Property':'Temperature (°C)','In':a['t']-273.15,'Out':b['t']-273.15},{'Property':'Enthalpy (kJ/kg)','In':a['h'],'Out':b['h']},{'Property':'Entropy (kJ/kg K)','In':a['s'],'Out':b['s']}],hide_index=True,use_container_width=True)
    with right:
        prop=st.radio('State profile',['t','p','h','s'],format_func=lambda k:{'t':'Temperature','p':'Pressure','h':'Enthalpy','s':'Entropy'}[k],horizontal=True)
        chart(state_profile(r,prop))
    chart(performance_ribbon(r))
    st.subheader('Live state points');state_table(r)
    st.download_button('Export current case CSV',csv_data([r]),file_name='current_case.csv')

elif mode=='Cycle explorer':
    a,b=st.columns([1,1]);kind=a.radio('Diagram',['T–s','P–h','h–s'],horizontal=True);overlay=b.checkbox('Overlay ideal pump + turbine',value=True)
    ideal=calculate({**r['params'],'pump':100,'turbine':100},True)
    chart(cycle_plot(r,kind,ideal if overlay else None))
    st.caption('Saturation boundaries stop at 16 MPa (region 3 is not modeled). Pump/turbine lines join calculated endpoints, not resolved internal paths. P–h pressure uses a logarithmic axis.')
    st.subheader('Ideal vs. actual at the same pressures, temperature and flow')
    c=st.columns(3);c[0].metric('Ideal net output',f"{ideal['power']:.2f} MW");c[1].metric('Actual net output',f"{r['power']:.2f} MW");c[2].metric('Ideal thermal efficiency',f"{ideal['eff']:.2f}%")
    state_table(r)
    st.dataframe([{'Reference':name,'h (kJ/kg)':round(z['h'],4),'s (kJ/kg K)':round(z['s'],5),'T (°C)':round(z['t']-273.15,2)} for name,z in zip(['2s (ideal pump)','4s (ideal turbine)'],r['ideal'])],hide_index=True,use_container_width=True)
    st.latex(r'\eta_t=(h_3-h_4)/(h_3-h_{4s})\qquad \eta_p=(h_{2s}-h_1)/(h_2-h_1)')

elif mode=='Missions':
    goals=missions(r); n=sum(g['passed'] for g in goals); total=len(goals)
    history=st.session_state.mission_log
    earned={g['name'] for g in goals if any(row[g['name']] for row in history)}
    c=st.columns(3);c[0].metric('Current case',f'{n}/{total}');c[1].metric('Verified across attempts',f'{len(earned)}/{total}');c[2].metric('Recorded attempts',len(history))
    st.progress(n/total,text=f'{n} of {total} current targets satisfied')
    st.caption('Challenges are separate operating assignments. Peak dispatch and cooling-duty targets may conflict; earn all eight across multiple recorded cases, not necessarily in one case.')
    left,right=st.columns([1.1,1])
    with left:
        chart(mission_board(goals))
    with right:
        selected=st.selectbox('Select a mission to investigate',[g['name'] for g in goals])
        g=next(g for g in goals if g['name']==selected)
        st.subheader(g['name']);st.write(g['description'])
        for check in g['checks']:
            st.metric(check['label'],f"{check['actual']:.3f} {check['unit']}",f"{check['margin']:+.3f} margin",delta_color='normal')
            st.caption(f"Target {check['relation']} {check['target']:g} {check['unit']} · {'PASS' if check['passed'] else 'NOT MET'}")
        with st.expander('Engineering hint and verified example'):
            st.write(g['hint']);st.caption('The example is a starting point; change controls to develop your own operating strategy.')
            st.button('Load example for selected mission',on_click=load,args=(g['preset'],),use_container_width=True)
    for i in range(0,total,2):
        for col,g in zip(st.columns(2),goals[i:i+2]):
            with col:
                with st.container(border=True):
                    st.markdown(f"**{i+goals[i:i+2].index(g)+1:02d} / {g['name']}**")
                    st.caption(g['goal']);st.progress(float(max(0,min(1,g['progress']))))
                    if g['passed']:st.success('Current case passes')
                    else:st.warning('Current case not yet passing')
                    st.caption('Recorded success' if g['name'] in earned else 'Not yet recorded')
    if st.button('Record an attempt',type='primary',disabled=st.session_state.paused):
        history.append(attempt(r,len(history)+1));st.rerun()
    if history:
        st.subheader('Mission log');st.dataframe(history,hide_index=True,use_container_width=True)
        st.download_button('Export mission history CSV',attempts_csv(history),file_name='mission_history.csv')
        if st.button('Clear mission history'):
            st.session_state.mission_log=[];st.rerun()
    components.html(plant(r,not st.session_state.paused),height=475)

elif mode=='Comparison':
    for col,key in zip(st.columns(2),['a','b']):
        with col:
            with st.container(border=True):
                st.subheader(f'Case {key.upper()}')
                if st.button(f'Capture case {key.upper()}',use_container_width=True):st.session_state[f'case_{key}']=r
                case=st.session_state[f'case_{key}']
                if case:
                    st.caption(' · '.join(f'{k}: {v:g}' for k,v in case['params'].items()));st.metric('Net output',f"{case['power']:.2f} MW");st.button(f'Load case {key.upper()}',on_click=load,args=(case['params'],),use_container_width=True)
    a,b=st.session_state.case_a,st.session_state.case_b
    if a and b:
        chart(comparison(a,b));st.info(interpretation(b,a).replace('Relative to baseline','Case B relative to case A').replace('All operating inputs are at baseline.','All operating inputs match.'))
        rows=[{'Quantity':LABELS[k],'A':a['params'][k],'B':b['params'][k],'B − A':b['params'][k]-a['params'][k]} for k in DEFAULT]
        for name,k,m in [('Net power (MW)','power',1),('Efficiency (%)','eff',1),('Vapor fraction (%)','dry',100),('Heat input (MW)','heat',1),('Heat rejection (MW)','reject',1)]:rows.append({'Quantity':name,'A':round(a[k]*m,3),'B':round(b[k]*m,3),'B − A':round((b[k]-a[k])*m,3)})
        st.dataframe(rows,hide_index=True,use_container_width=True);st.download_button('Download comparison CSV',csv_data([a,b]),file_name='comparison.csv')
    else:st.info('Capture both operating cases to compare them.')

elif mode=='Investigations':
    key=st.selectbox('Independent variable',list(STUDIES),format_func=lambda k:STUDIES[k][2]);st.caption('13 equally spaced samples across the approved range; five remaining inputs stay fixed.')
    if st.button('Run sweep',type='primary'):st.session_state.study=(key,r['params'].copy(),calculate_sweep(key,r['params']))
    if st.session_state.study:
        key0,inputs,rows=st.session_state.study
        st.markdown(f"**Completed sweep: {STUDIES[key0][2]}**");st.caption('Fixed values: '+str({k:v for k,v in inputs.items() if k!=key0}))
        if key0!=key or any(inputs[k]!=r['params'][k] for k in inputs if k!=key0):st.info('Displayed results are from the saved sweep, not the newly selected conditions. Run again to refresh.')
        chart(sweep_plot(rows,key0,STUDIES[key0][2]));st.info(interpretation(rows[-1],rows[0]).replace('Relative to baseline','High endpoint relative to low endpoint'))
        st.dataframe([{STUDIES[key0][2]:round(z['params'][key0],3),'Power (MW)':round(z['power'],3),'Efficiency (%)':round(z['eff'],3),'Vapor fraction (%)':round(100*z['dry'],3)} for z in rows],hide_index=True,use_container_width=True)
        st.download_button('Export sweep CSV',csv_data(rows),file_name=f'{key0}_sweep.csv')

elif mode=='Design optimizer':
    st.markdown('**Set the engineering constraints**');c=st.columns(4)
    power=c[0].number_input('Minimum net MW',min_value=0.,max_value=100.,value=12.,step=1.)
    eff=c[1].number_input('Minimum efficiency (%)',min_value=0.,max_value=60.,value=34.,step=.5)
    dry=c[2].number_input('Minimum vapor (%)',min_value=0.,max_value=100.,value=90.,step=1.)/100
    step=c[3].selectbox('Condenser grid step (kPa)',[5,2,1],index=0)
    st.caption('Boiler pressure: integer MPa from 2 to 15; condenser pressure: 5–50 kPa including endpoints. The other four inputs remain fixed at the displayed case. The objective is maximum thermal efficiency, not maximum power.')
    if st.button('Search operating space',type='primary'):
        with st.spinner('Solving the pressure grid…'):
            rows,best=calculate_grid(r['params'],power,eff,dry,step)
        st.session_state.grid=(r['params'].copy(),power,eff,dry,step,rows,best)
    if st.session_state.grid:
        inputs,p0,e0,d0,s0,rows,best=st.session_state.grid
        st.caption(f'Saved search constraints: ≥{p0:g} MW, ≥{e0:g}%, ≥{100*d0:g}% vapor. Fixed: '+str({k:v for k,v in inputs.items() if k not in ('boiler','condenser')}))
        if (p0,e0,d0,s0)!=(power,eff,dry,step) or any(inputs[k]!=r['params'][k] for k in ('temp','flow','turbine','pump')):st.info('Saved search differs from current constraints or fixed inputs; run again for updated results.')
        c=st.columns(3);c[0].metric('Samples evaluated',len(rows));c[1].metric('Feasible samples',sum(x['feasible'] for x in rows));c[2].metric('Best sampled efficiency',f"{best['eff']:.2f}%" if best else 'None')
        left,right=st.columns(2)
        with left:st.subheader('Efficiency–moisture trade-off');chart(design_map(rows,best,r))
        with right:st.subheader('Pressure operating map');chart(pressure_map(rows,best))
        if best:
            st.success(f"Best feasible sample: {best['params']['boiler']} MPa boiler / {best['params']['condenser']} kPa condenser · {best['power']:.2f} MW · {best['eff']:.2f}% · {100*best['dry']:.2f}% vapor.")
            st.button('Apply best feasible sample',on_click=load,args=(best['params'],),use_container_width=True)
        else:st.warning('No feasible point on this sampled grid. Try higher superheat or mass flow, or revise the target constraints.')
        st.download_button('Export sampled grid CSV',grid_csv(rows),file_name='pressure_grid.csv');st.caption('Finite grid search, not a proof of global optimality; vapor fraction is 100% for superheated states, where quality is undefined.')
    else:st.info('Try the Balanced / feasible preset first, then search for a better pressure combination.')

elif mode=='Second-law lab':
    ambient=st.slider('Reference environment temperature (°C)',0,40,25);d=losses(r,ambient)
    st.latex(r'\dot S_{gen}=\dot m(s_{out}-s_{in}),\qquad \dot E_D=T_0\dot S_{gen}')
    st.caption('Adiabatic pump and turbine only. Heat-source and heat-sink temperatures are unspecified, so boiler/condenser entropy generation and full-cycle exergy efficiency are not calculated.')
    c=st.columns(3);c[0].metric('Pump destroyed exergy',f"{d['pump']*1000:.2f} kW");c[1].metric('Turbine destroyed exergy',f"{d['turbine']*1000:.2f} kW");c[2].metric('Total (two devices)',f"{sum(d.values()):.3f} MW")
    fig=go.Figure(go.Bar(x=['Pump','Turbine'],y=[d['pump']*1000,d['turbine']*1000],marker_color=[CYAN,GOLD],text=[f"{d['pump']*1000:.2f}",f"{d['turbine']*1000:.2f}"],textposition='auto'));fig.update_yaxes(title='Exergy destruction (kW)');chart(style(fig,340))
    st.dataframe([{'Device':'Pump','Entropy generation (kW/K)':r['sgen_p'],'Exergy destruction (kW)':d['pump']*1000},{'Device':'Turbine','Entropy generation (kW/K)':r['sgen_t'],'Exergy destruction (kW)':d['turbine']*1000}],hide_index=True,use_container_width=True)
    st.info('Try setting both efficiencies to 100%. Entropy generation and destroyed exergy should approach zero within numerical tolerance. Changing reference temperature scales destroyed exergy, not the Rankine cycle states.')

else:
    st.subheader('First-law closure');st.latex(r'\dot Q_{in}-\dot Q_{out}-\dot W_{net}=0')
    c=st.columns(3);c[0].metric('Energy residual (kW)',f"{r['res']:.2e}");c[1].metric('Mass residual (kg/s)',f"{r['mass_res']:.2e}");c[2].metric('Relative energy error (%)',f"{r['rel']:.2e}")
    st.dataframe([{'Component':name,'Specific transfer (kJ/kg)':round(r[k],4),'Rate (MW)':round(r[rate],4)} for name,k,rate in [('Pump work in','wp','pumpMW'),('Boiler heat in','qi','heat'),('Turbine work out','wt','turbineMW'),('Condenser heat out','qo','reject')]],hide_index=True,use_container_width=True)
    st.write(f"Pump residual: {r['pump_res']:.3e} kW · turbine residual: {r['turbine_res']:.3e} kW")
    st.caption('Mass continuity is imposed by the model. Energy closure is a numerical consistency check, not independent experimental validation.')
    st.subheader('Model scope');st.markdown('Steady state; pure water; adiabatic pump and turbine; negligible kinetic and potential energy changes; constant-pressure boiler and condenser; saturated liquid leaving condenser; no leakage, generator losses, pressure drops or dynamic equipment maps.')
    st.markdown('**Property engine:** restricted IAPWS-IF97 regions 1, 2 and 4. Phase-aware bisection recovers temperature from pressure and enthalpy or entropy; mixture states use saturation interpolation.')
    st.subheader('Reproducible verification');st.write('Run `python validate.py` to reproduce 21 published reference-property checks, 64 range-corner tests, a rounded calculation, solver sensitivity, six sweeps and the 432-case feasibility grid (original four criteria plus per-mission counts). Run `python test_studio.py` for upgraded numerical, eight-mission and chart tests.')
    from pathlib import Path
    p=Path(__file__).parent/'results'/'property_validation.csv'
    if p.exists():st.download_button('Download reference-property validation',p.read_bytes(),file_name='property_validation.csv')
st.divider();st.caption('ThermoLab Studio v2 · AME 310 · Educational steady-state Rankine-cycle model. Not for plant design or operational safety decisions.')
