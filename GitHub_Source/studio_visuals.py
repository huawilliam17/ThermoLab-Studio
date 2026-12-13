"""Interactive charts and original vector plant artwork. All displayed values come from the solver."""
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from model import envelope
from visuals import csv_data, quality_label

BG='#0b1524'; PANEL='#102034'; CYAN='#47d9e8'; GOLD='#ffba68'; WHITE='#e7eef9'; MUTED='#91a6bc'; GREEN='#62dfaa'; RED='#fb8b82'

def style(fig,height=420):
    fig.update_layout(template='plotly_dark',paper_bgcolor=BG,plot_bgcolor=BG,font=dict(color=WHITE,family='Arial',size=13),height=height,margin=dict(l=18,r=18,t=38,b=28),legend=dict(orientation='h',y=1.08),hoverlabel=dict(bgcolor=PANEL,font_color=WHITE))
    fig.update_xaxes(gridcolor='#233449',zerolinecolor='#33465d'); fig.update_yaxes(gridcolor='#233449',zerolinecolor='#33465d')
    return fig


def plant(r,animate=True):
    """Detailed vector engineering schematic; animation represents direction, not speed physics."""
    z=r['states']; p=r['params']; motion=''
    if animate:
        for path,col in [('M265 150 H670',GOLD),('M780 210 V358 H640',GOLD),('M440 358 H268',CYAN),('M190 319 V223',CYAN)]:
            for delay in (0,1.5,3):
                motion+=f'<circle r="4" fill="{col}" opacity=".95"><animateMotion path="{path}" dur="4.5s" begin="-{delay}s" repeatCount="indefinite"/></circle>'
    def state(n,x,y):
        a=z[n-1]; return f'<g class="state-card" transform="translate({x} {y})"><title>State {n}: {a["phase"]}; enthalpy {a["h"]:.2f} kJ/kg; entropy {a["s"]:.4f} kJ/kg K</title><rect width="164" height="50" rx="7" fill="#0c1929" stroke="#38506a"/><circle cx="18" cy="16" r="10" fill="#263e55"/><text x="18" y="20" text-anchor="middle" fill="#fff" font-size="12">{n}</text><text x="34" y="20" font-size="13" fill="#e7eef9">{a["p"]:g} MPa</text><text x="34" y="38" font-size="12" fill="#91a6bc">{a["t"]-273.15:.1f} °C</text></g>'
    return f'''<!doctype html><html><head><style>.state-card{{cursor:help}} .state-card:hover rect{{stroke:{CYAN};stroke-width:2.5}} @media(prefers-reduced-motion:reduce){{circle:has(animateMotion){{display:none}}}}</style></head><body style="margin:0;background:{BG}"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 470" width="100%" style="display:block;max-height:470px" role="img" aria-label="Live Rankine cycle process flow">
    <defs><pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse"><path d="M28 0H0V28" fill="none" stroke="#24374a" stroke-width=".6"/></pattern><linearGradient id="steel" x1="0" x2="0" y1="0" y2="1"><stop stop-color="#587187"/><stop offset=".45" stop-color="#243e57"/><stop offset="1" stop-color="#13263a"/></linearGradient><linearGradient id="heat" x1="0" x2="1"><stop stop-color="#53351e"/><stop offset="1" stop-color="#a15f32"/></linearGradient><linearGradient id="water" x1="0" x2="1"><stop stop-color="#153b51"/><stop offset="1" stop-color="#22627a"/></linearGradient><marker id="hot" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8Z" fill="{GOLD}"/></marker><marker id="cold" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8Z" fill="{CYAN}"/></marker></defs>
    <rect width="1000" height="470" rx="16" fill="{BG}"/><rect x="1" y="1" width="998" height="468" rx="16" fill="url(#grid)" stroke="#24374a"/>
    <g font-family="Arial,sans-serif" fill="{WHITE}"><text x="26" y="29" font-size="12" letter-spacing="2" fill="{CYAN}">01 / PROCESS FLOW • STEADY STATE</text><text x="974" y="29" text-anchor="end" font-size="12" fill="{MUTED}">WATER / IF97  •  {p['flow']:g} kg/s</text>
    <g fill="none" stroke-linejoin="round" stroke-linecap="round"><path d="M265 150H670" stroke="#573c2b" stroke-width="14"/><path d="M780 210V358H640" stroke="#573c2b" stroke-width="14"/><path d="M440 358H268" stroke="#17435a" stroke-width="14"/><path d="M190 319V223" stroke="#17435a" stroke-width="14"/><path d="M265 150H670 M780 210V358H640" stroke="{GOLD}" stroke-width="3" stroke-dasharray="7 8"/><path d="M440 358H268 M190 319V223" stroke="{CYAN}" stroke-width="3" stroke-dasharray="7 8"/><path d="M480 150h42 M780 266v33" stroke="{GOLD}" stroke-width="2" marker-end="url(#hot)"/><path d="M355 358h-42 M190 281v-26" stroke="{CYAN}" stroke-width="2" marker-end="url(#cold)"/></g>
    <!-- Boiler drum and coils -->
    <g><rect x="115" y="83" width="150" height="140" rx="20" fill="url(#steel)" stroke="#7590a4" stroke-width="2"/><rect x="128" y="98" width="124" height="105" rx="12" fill="url(#heat)" stroke="#be8150"/><path d="M143 183V118Q143 108 154 108H164Q175 108 175 118V180Q175 190 186 190H195Q206 190 206 180V118Q206 108 217 108H228Q239 108 239 118V182" stroke="{GOLD}" stroke-width="5" fill="none"/><rect x="147" y="76" width="86" height="11" rx="4" fill="#617d91"/><text x="190" y="66" text-anchor="middle" font-size="16" font-weight="bold">BOILER</text><text x="274" y="212" text-anchor="start" font-size="13" fill="{GOLD}">+{r['heat']:.2f} MW heat</text></g>
    <!-- Cutaway turbine, shaft and generator -->
    <g><path d="M670 112L824 78V220L670 190Z" fill="url(#steel)" stroke="#8ca3b6" stroke-width="2"/><path d="M680 151H840" stroke="#a6b9c9" stroke-width="7"/>{''.join(f'<path d="M{x} {112-(x-670)*.22:.1f}l-12 {39+(x-670)*.22:.1f} 12 {39+(x-670)*.19:.1f}" fill="none" stroke="{GOLD}" stroke-width="4"/>' for x in (700,730,760,790))}<rect x="840" y="127" width="86" height="48" rx="9" fill="url(#steel)" stroke="#7590a4"/><path d="M851 140h64 M851 150h64 M851 160h64" stroke="#829eb0" stroke-width="2"/><text x="747" y="64" text-anchor="middle" font-size="16" font-weight="bold">TURBINE</text><text x="883" y="191" text-anchor="middle" font-size="11" fill="{MUTED}">SHAFT</text><text x="690" y="245" text-anchor="middle" font-size="13" fill="{GOLD}">{r['turbineMW']:.2f} MW work out</text></g>
    <!-- Pump volute -->
    <g><circle cx="219" cy="358" r="49" fill="url(#steel)" stroke="#86b2c5" stroke-width="2"/><circle cx="219" cy="358" r="31" fill="#12364c" stroke="{CYAN}"/><circle cx="219" cy="358" r="7" fill="{CYAN}"/>{''.join(f'<path d="M219 351Q241 341 244 359" stroke="{CYAN}" stroke-width="5" fill="none" transform="rotate({a} 219 358)"/>' for a in (0,72,144,216,288))}<text x="219" y="423" text-anchor="middle" font-size="16" font-weight="bold">PUMP</text><text x="219" y="442" text-anchor="middle" font-size="13" fill="{CYAN}">{r['pumpMW']:.3f} MW work in</text></g>
    <!-- Shell-and-tube condenser -->
    <g><rect x="440" y="316" width="200" height="84" rx="25" fill="url(#water)" stroke="#81b5c8" stroke-width="2"/><ellipse cx="459" cy="358" rx="14" ry="35" fill="#183e55" stroke="#6c9db0"/><ellipse cx="621" cy="358" rx="14" ry="35" fill="#183e55" stroke="#6c9db0"/>{''.join(f'<path d="M466 {y}H614" stroke="{CYAN}" stroke-width="3"/>' for y in (335,346,357,368,379))}<text x="540" y="423" text-anchor="middle" font-size="16" font-weight="bold">CONDENSER</text><text x="540" y="442" text-anchor="middle" font-size="13" fill="{CYAN}">{r['reject']:.2f} MW heat out</text></g>
    {state(3,380,85)}{state(4,805,275)}{state(1,274,300)}{state(2,18,249)}
    <g transform="translate(375 188)"><rect width="260" height="104" rx="12" fill="#0d1b2c" stroke="#38506a"/><text x="130" y="25" font-size="11" letter-spacing="2" text-anchor="middle" fill="{MUTED}">NET SHAFT OUTPUT</text><text x="130" y="62" font-size="34" font-weight="bold" text-anchor="middle" fill="{CYAN}">{r['power']:.2f} MW</text><text x="130" y="85" text-anchor="middle" font-size="14" fill="{WHITE}">{r['eff']:.2f}% thermal efficiency</text></g>
    <text x="26" y="458" font-size="11" fill="{MUTED}">Animated particles: direction only • not a transient or velocity model</text>{motion}</g></svg></body></html>'''


def cycle_plot(r, kind='T–s', ideal=None):
    xkey,ykey,xt,yt=('s','t','Entropy (kJ/kg K)','Temperature (°C)') if kind=='T–s' else ('h','p','Enthalpy (kJ/kg)','Pressure (MPa)') if kind=='P–h' else ('s','h','Entropy (kJ/kg K)','Enthalpy (kJ/kg)')
    def xx(z):return [a[xkey] for a in z]
    def yy(z):return [a[ykey]-(273.15 if ykey=='t' else 0) for a in z]
    f=go.Figure()
    for i,line in enumerate(envelope()):
        f.add_scatter(x=xx(line),y=yy(line),mode='lines',line=dict(color=MUTED,dash='dot',width=1.5),name='Saturation boundary',showlegend=i==0,hoverinfo='skip')
    if ideal:
        for i,path in enumerate(ideal['paths']):f.add_scatter(x=xx(path),y=yy(path),mode='lines',line=dict(color=GREEN,dash='dash',width=2),name='Ideal cycle',showlegend=i==0)
    for path,name,col in zip(r['paths'],['Pump','Boiler','Turbine','Condenser'],[CYAN,GOLD,'#f08b66','#78aaf8']):
        f.add_scatter(x=xx(path),y=yy(path),mode='lines',name=name,line=dict(color=col,width=3),hovertemplate='%{x:.3f}, %{y:.3f}<extra>'+name+'</extra>')
    z=r['states']; f.add_scatter(x=xx(z),y=yy(z),text=['1','2','3','4'],textposition=['bottom left','top left','top right','bottom right'],mode='markers+text',marker=dict(color=WHITE,size=9,line=dict(color=BG,width=1)),showlegend=False)
    z=r['ideal'];f.add_scatter(x=xx(z),y=yy(z),text=['2s','4s'],textposition='bottom right',mode='markers+text',marker=dict(color=GREEN,symbol='diamond-open',size=11),name='Isentropic references')
    f.update_xaxes(title=xt);f.update_yaxes(title=yt,type='log' if ykey=='p' else 'linear')
    return style(f,460)


def energy(r):
    f=go.Figure(go.Sankey(arrangement='snap',node=dict(label=['Boiler heat','Cycle','Net shaft output','Condenser heat'],color=[GOLD,'#486580',CYAN,'#78aaf8'],pad=25,thickness=23),link=dict(source=[0,1,1],target=[1,2,3],value=[r['heat'],r['power'],r['reject']],color=['rgba(255,186,104,.45)','rgba(71,217,232,.45)','rgba(120,170,248,.45)'],hovertemplate='%{value:.3f} MW<extra></extra>')))
    return style(f,310)


def sweep_plot(rows,key,label):
    f=make_subplots(rows=3,cols=1,shared_xaxes=True,vertical_spacing=.09)
    for i,(k,y,m,c) in enumerate([('power','Power (MW)',1,CYAN),('eff','Efficiency (%)',1,GOLD),('dry','Vapor fraction (%)',100,GREEN)],1):
        f.add_scatter(x=[r['params'][key] for r in rows],y=[r[k]*m for r in rows],mode='lines+markers',line=dict(color=c,width=3),showlegend=False,row=i,col=1);f.update_yaxes(title=y,row=i,col=1)
    f.add_hline(y=90,line_dash='dash',line_color=RED,row=3,col=1); f.update_xaxes(title=label,row=3,col=1)
    return style(f,660)


def design_map(rows,best,current):
    f=go.Figure()
    for valid,col,label in [(False,'#60738b','Outside constraints'),(True,GREEN,'Feasible')]:
        a=[r for r in rows if r['feasible']==valid]
        f.add_scatter(x=[r['eff'] for r in a],y=[100*r['dry'] for r in a],mode='markers',name=label,marker=dict(color=col,size=8,opacity=.8),customdata=[[r['params']['boiler'],r['params']['condenser'],r['power']] for r in a],hovertemplate='Efficiency %{x:.2f}%<br>Vapor %{y:.2f}%<br>Boiler %{customdata[0]} MPa<br>Condenser %{customdata[1]} kPa<br>Power %{customdata[2]:.2f} MW<extra></extra>')
    for r,col,name,symbol in [(current,GOLD,'Current case','diamond'),(best,CYAN,'Best feasible sample','star')]:
        if r:f.add_scatter(x=[r['eff']],y=[100*r['dry']],mode='markers',marker=dict(color=col,size=17,symbol=symbol,line=dict(color=WHITE,width=1)),name=name)
    f.update_xaxes(title='Thermal efficiency (%)');f.update_yaxes(title='Exhaust vapor fraction (%)');return style(f,465)


def pressure_map(rows,best):
    ps=sorted({r['params']['boiler'] for r in rows});cs=sorted({r['params']['condenser'] for r in rows});lookup={(r['params']['boiler'],r['params']['condenser']):r for r in rows}
    f=go.Figure(go.Heatmap(x=ps,y=cs,z=[[lookup[p,c]['eff'] for p in ps] for c in cs],colorscale='Tealgrn',colorbar=dict(title='η (%)'),hovertemplate='Boiler %{x} MPa<br>Condenser %{y} kPa<br>Efficiency %{z:.2f}%<extra></extra>'))
    ok=[r for r in rows if r['feasible']];f.add_scatter(x=[r['params']['boiler'] for r in ok],y=[r['params']['condenser'] for r in ok],mode='markers',marker=dict(color=WHITE,size=6,symbol='circle-open',line=dict(width=1.5)),name='Feasible sample')
    if best:f.add_scatter(x=[best['params']['boiler']],y=[best['params']['condenser']],mode='markers',marker=dict(color=GOLD,size=16,symbol='star'),name='Best feasible')
    f.update_xaxes(title='Boiler pressure (MPa)');f.update_yaxes(title='Condenser pressure (kPa)');return style(f,465)


def comparison(a,b):
    f=make_subplots(rows=1,cols=3,subplot_titles=['Net power (MW)','Thermal efficiency (%)','Vapor fraction (%)'])
    for i,(key,m) in enumerate([('power',1),('eff',1),('dry',100)],1):
        f.add_bar(x=['A','B'],y=[m*a[key],m*b[key]],marker_color=[MUTED,CYAN],text=[f'{m*a[key]:.2f}',f'{m*b[key]:.2f}'],textposition='auto',showlegend=False,row=1,col=i)
        f.update_yaxes(rangemode='tozero',row=1,col=i)
    return style(f,320)


def grid_csv(rows):
    """Include the feasibility decision in the exported design-space dataset."""
    import csv, io
    out=io.StringIO(); fields=['boiler','condenser','temp','flow','turbine','pump','power','eff','dry','feasible']
    w=csv.DictWriter(out,fieldnames=fields); w.writeheader()
    for r in rows:w.writerow({k:r['params'][k] if k in r['params'] else r[k] for k in fields})
    return out.getvalue()


def mission_board(goals):
    """Worst constraint progress; bars cap at 120% for legibility, hover gives exact ratios."""
    f=go.Figure()
    names=[g['name'] for g in goals][::-1]; ratios=[100*g['progress'] for g in goals][::-1]
    f.add_bar(y=names,x=[min(120,max(0,v)) for v in ratios],orientation='h',marker_color=[GREEN if g['passed'] else GOLD for g in goals[::-1]],customdata=[[v,g['goal']] for v,g in zip(ratios,goals[::-1])],hovertemplate='%{y}<br>Worst target ratio: %{customdata[0]:.1f}%<br>%{customdata[1]}<extra></extra>')
    f.add_vline(x=100,line_dash='dash',line_color=WHITE,annotation_text='Target')
    f.update_xaxes(title='Target attainment (%) · 100 = pass',range=[0,125]);f.update_yaxes(automargin=True)
    return style(f,390)


def performance_ribbon(r):
    """Energy budget as a stacked horizontal chart, with explicit gross and net labels."""
    f=go.Figure()
    for name,val,color in [('Net shaft output',r['power'],CYAN),('Condenser rejection',r['reject'],'#718cbb')]:
        f.add_bar(y=['Boiler heat input'],x=[val],orientation='h',name=name,marker_color=color,text=[f'{val:.2f} MW'],textposition='inside',hovertemplate='%{x:.3f} MW<extra>'+name+'</extra>')
    f.update_layout(barmode='stack',showlegend=True);f.update_xaxes(title='Energy rate (MW)',rangemode='tozero');return style(f,205)


def state_profile(r,property_key='t'):
    labels={'t':('Temperature (°C)',-273.15),'p':('Pressure (MPa)',0),'h':('Enthalpy (kJ/kg)',0),'s':('Entropy (kJ/kg K)',0)}
    title,offset=labels[property_key]; z=r['states']
    f=go.Figure(go.Scatter(x=['1 · Condenser exit','2 · Pump exit','3 · Boiler exit','4 · Turbine exit','1 · Condenser exit'],y=[a[property_key]+offset for a in z+[z[0]]],mode='lines+markers',marker=dict(size=12,color=[CYAN,CYAN,GOLD,GOLD,CYAN]),line=dict(color=MUTED,width=2),hovertemplate='%{x}<br>%{y:.3f}<extra></extra>'))
    f.update_yaxes(title=title,type='log' if property_key=='p' else 'linear');f.update_xaxes(tickangle=-15);return style(f,320)
