"""Independent presentation helpers for the Streamlit interface."""
import csv
import io
import plotly.graph_objects as go
from model import envelope, DEFAULT


def quality_label(r):
    """Quality is undefined outside the two-phase saturation region."""
    if r['quality'] is None:
        return r['states'][3]['phase']
    return f"{100*r['quality']:.2f}%"


def schematic(r, animate=True):
    """Self-contained SVG; movement is illustrative, not simulated dynamics."""
    p = r['params']
    motion = ''
    if animate:
        for path, color in [('M145 77 H465 V235 H300', '#F0AB55'),
                            ('M205 235 H100 V113', '#59C7DF')]:
            duration = max(1.8, 9 - p['flow']/4)
            motion += f'<circle r="5" fill="{color}"><animateMotion dur="{duration}s" repeatCount="indefinite" path="{path}"/></circle>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 310" width="100%" role="img" aria-label="Rankine cycle equipment and energy flows">
    <rect width="600" height="310" rx="15" fill="#142D40"/>
    <defs><marker id="a" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8Z" fill="#F0AB55"/></marker><marker id="b" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8Z" fill="#59C7DF"/></marker></defs>
    <g font-family="Arial,sans-serif" font-size="15" fill="#fff">
    <path d="M145 77 H424" stroke="#F0AB55" stroke-width="5" fill="none" marker-end="url(#a)"/>
    <path d="M465 113 V235 H335" stroke="#F0AB55" stroke-width="5" fill="none" marker-end="url(#a)"/>
    <path d="M205 235 H100 V193" stroke="#59C7DF" stroke-width="5" fill="none" marker-end="url(#b)"/>
    <path d="M100 145 V113" stroke="#59C7DF" stroke-width="5" fill="none" marker-end="url(#b)"/>
    <rect x="55" y="48" width="90" height="65" rx="8" fill="#8B4E1B" stroke="#F0AB55"/><text x="100" y="73" text-anchor="middle" font-weight="bold">BOILER</text><path d="M70 95l12 -15 12 15 12 -15 12 15 12 -15" fill="none" stroke="#F0AB55" stroke-width="2"/>
    <path d="M425 50L505 35V120L425 105Z" fill="#31566E" stroke="#BFD9E7"/><text x="465" y="82" text-anchor="middle" font-weight="bold">TURBINE</text>
    <circle cx="100" cy="169" r="24" fill="#31566E" stroke="#59C7DF"/><path d="M88 180L100 155L112 180Z" fill="#59C7DF"/><text x="54" y="174" text-anchor="end">Pump</text>
    <rect x="205" y="210" width="130" height="50" rx="7" fill="#21495D" stroke="#59C7DF"/><text x="270" y="241" text-anchor="middle" font-weight="bold">CONDENSER</text>
    <text x="100" y="27" text-anchor="middle" fill="#F0AB55">+{r['heat']:.2f} MW heat</text>
    <text x="465" y="23" text-anchor="middle" fill="#F0AB55">{r['turbineMW']:.2f} MW work out</text>
    <text x="270" y="283" text-anchor="middle" fill="#59C7DF">{r['reject']:.2f} MW heat out</text>
    <text x="100" y="207" text-anchor="middle" font-size="12">{r['pumpMW']:.2f} MW in</text>
    <text x="285" y="63" text-anchor="middle">3 | {p['boiler']:g} MPa · {p['temp']:g} °C</text>
    <text x="115" y="134" font-size="12">2</text><text x="152" y="254" font-size="12">1</text>
    <text x="477" y="171" font-size="12">4 | {p['condenser']:g} kPa</text>
    <text x="275" y="130" text-anchor="middle" fill="#BFD9E7">Mass flow {p['flow']:g} kg/s</text>
    <text x="275" y="165" text-anchor="middle" font-size="23" font-weight="bold">{r['power']:.2f} MW net</text>
    <text x="275" y="188" text-anchor="middle" fill="#BFD9E7">Efficiency {r['eff']:.2f}%</text>
    {motion}</g></svg>'''


def ts_figure(r):
    fig = go.Figure()
    for line in envelope():
        fig.add_scatter(x=[z['s'] for z in line], y=[z['t']-273.15 for z in line],
                        mode='lines', line=dict(color='#8093A2', dash='dot'),
                        showlegend=False, hoverinfo='skip')
    for path, name, color in zip(r['paths'], ['Pump','Boiler','Turbine','Condenser'],
                                 ['#087E8B','#D97706','#B45309','#087E8B']):
        fig.add_scatter(x=[z['s'] for z in path], y=[z['t']-273.15 for z in path],
                        mode='lines', name=name, line=dict(color=color,width=3))
    z = r['states']
    fig.add_scatter(x=[a['s'] for a in z], y=[a['t']-273.15 for a in z],
                    text=['1','2','3','4'], textposition=['bottom left','top left','top right','bottom right'],
                    mode='markers+text', marker=dict(color='#142D40',size=8), showlegend=False)
    fig.update_layout(xaxis_title='Entropy (kJ/kg K)',yaxis_title='Temperature (°C)',
                      height=420,margin=dict(l=10,r=10,t=15,b=10),legend=dict(orientation='h'))
    return fig


def sweep_figure(rows, key, label):
    from plotly.subplots import make_subplots
    fig = make_subplots(rows=3, cols=1, shared_xaxes=True, vertical_spacing=.09)
    for i, (metric, unit, mult, color) in enumerate([
        ('power','Net power (MW)',1,'#087E8B'),('eff','Efficiency (%)',1,'#D97706'),
        ('dry','Vapor fraction (%)',100,'#31566E')],1):
        fig.add_scatter(x=[r['params'][key] for r in rows], y=[mult*r[metric] for r in rows],
                        mode='lines+markers',line=dict(color=color,width=3),showlegend=False,row=i,col=1)
        fig.update_yaxes(title_text=unit,row=i,col=1)
    fig.add_hline(y=90,line_dash='dash',line_color='#D97706',row=3,col=1)
    fig.update_xaxes(title_text=label,row=3,col=1)
    fig.update_layout(height=660,margin=dict(l=10,r=10,t=10,b=10))
    return fig


def csv_data(rows):
    output = io.StringIO()
    keys = list(DEFAULT) + ['power','eff','dry','wt','wp','qi','qo','res']
    writer = csv.DictWriter(output,fieldnames=keys)
    writer.writeheader()
    for r in rows:
        writer.writerow({k:r['params'][k] if k in DEFAULT else r[k] for k in keys})
    return output.getvalue()
