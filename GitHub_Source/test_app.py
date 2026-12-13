"""Run locally after installing Streamlit: python test_app.py."""
from pathlib import Path
from streamlit.testing.v1 import AppTest
if __name__=='__main__':
    app=AppTest.from_file(str(Path(__file__).with_name('app.py')),default_timeout=60).run()
    def check():assert not app.exception,app.exception
    def button(label):next(b for b in app.button if b.label==label).click().run();check()
    def mode(label):app.radio[0].set_value(label).run();check()
    check();assert app.metric[0].value=='10.69 MW'
    app.slider(key='flow').set_value(20).run();check();assert app.metric[0].value=='21.38 MW'
    button('Reset to baseline');mode('Cycle explorer');mode('Missions')
    next(s for s in app.selectbox if s.label=='Load a scenario').set_value('Balanced / feasible').run();button('Apply scenario')
    assert any(m.value=='7/8' for m in app.metric)
    button('Record an attempt');assert any(m.value=='7/8' for m in app.metric)
    next(s for s in app.selectbox if s.label=='Select a mission to investigate').set_value('Cooling-duty manager').run();check()
    button('Load example for selected mission');button('Record an attempt');assert any(m.value=='8/8' for m in app.metric)
    mode('Comparison');button('Capture case B');button('Reset to baseline');button('Capture case A')
    mode('Investigations');button('Run sweep');mode('Second-law lab');mode('Model & validation');mode('Design optimizer');button('Search operating space')
    print('PASS: Streamlit runtime smoke test')
