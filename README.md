# ThermoLab Studio v2 | AME 310
Interactive nonideal Rankine-cycle laboratory. The original validated IF97 thermodynamic engine is unchanged; the Streamlit presentation layer adds advanced engineering analysis.

## Launch on macOS
```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```
Open http://localhost:8501. Keep the terminal open; Ctrl+C stops the server. Python 3.10–3.12 recommended. No credentials needed.

## Eight laboratory modes
- Control room: animated original vector equipment, live properties, energy Sankey, component power, vapor fraction, equipment inspector, selectable state-property profiles and stacked energy budget.
- Cycle explorer: T–s, P–h (log pressure), h–s, ideal vs actual overlay and reference states.
- Missions: eight engineering objectives, per-constraint margins, interactive progress bars, example presets, cumulative recorded completion and CSV attempt history.
- Comparison: capture/restore two cases; side-by-side plots, differences and CSV export.
- Investigations: six one-factor sweeps (13 samples each), graphs and CSV.
- Design optimizer: discrete pressure grid with adjustable power, efficiency and vapor targets. Apply the best feasible sample or export the grid. No global-optimality guarantee.
- Second-law lab: adiabatic pump/turbine entropy generation and exergy destruction at adjustable environment temperature. No boiler/condenser exergy without reservoir temperatures.
- Model & validation: live closure residuals, governing equations, assumptions and verification data.

## Demo
Baseline: 10.69 MW, 33.42%, 88.99% vapor. Double flow: 21.38 MW, unchanged efficiency. Reset and set boiler to 12 MPa: 34.54% efficiency, 86% vapor. Capture baseline A, select Balanced / feasible and click Apply scenario: 27.03 MW, 38.26%, 90.02% vapor, seven of eight current missions. Record the attempt, select Cooling-duty manager, expand the hint, load its example (10 kg/s), and record again: all eight earned across two cases. Capture B. In Design optimizer, use Balanced / feasible, 12 MW, 34%, 90%, 5 kPa grid step: 140 samples, 48 feasible, best 4 MPa / 5 kPa. In Second-law lab reset to baseline: 18.8 kW pump and 1,779.6 kW turbine at 25 °C. Ideal component preset drives both near zero.

## Verify
`python validate.py` reruns 21 published reference comparisons, 64 corner cases and 432-case grid (original four jointly, eight individually). `python test_studio.py` tests the new exergy, grid, SVG, charts and CSV helpers; these passed in the v2 build environment. `python test_app.py` runs a Streamlit runtime smoke test; Streamlit was not installable in that environment, so run locally before submission. Capture actual interface/mission screenshots after testing. The eight mission thresholds are instructional, not real plant limits. The cooling duty target deliberately conflicts with high output; cumulative achievements persist only for the Streamlit session. Static `results/studio_plant.png` is rendered from the actual SVG helper, not a browser screenshot.

## Deploy
Upload this directory's contents, including .streamlit/config.toml, not .venv or __pycache__. Select main branch and app.py at https://share.streamlit.io. Configure privacy and grant instructor access to the application and source repository separately. Test the real online link.

## Model scope and architecture
app.py orchestrates widgets and session state; model.py solves the cycle; steam.py computes restricted IF97 regions 1, 2 and 4; advanced.py implements grid search and adiabatic exergy; studio_visuals.py draws figures; visuals.py retains legacy helper functions and CSV/quality formatting. Steady flow, no leakage, adiabatic pump/turbine, constant-pressure exchangers, saturated condenser liquid, negligible KE/PE and pressure losses. The 90% vapor criterion is educational. Saturation boundaries stop at 16 MPa. Flow animation and adiabatic connecting lines are illustrative. No generator losses, transient dynamics, equipment sizing or measured plant validation.

References: IAPWS R7-97(2012), https://iapws.org/technical-guidance/release/IF97-Rev; Penkova, Advanced Interactive Projects, AME 310, USC, fall 2026; Streamlit documentation, https://docs.streamlit.io/; Plotly documentation, https://plotly.com/python/.

AI assistance was used in developing the application and report draft. Review, reproduce and disclose according to course policy.
