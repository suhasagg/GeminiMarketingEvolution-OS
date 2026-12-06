from gme.temporal import simulate
from gme.core import Policy,BUDGET
from gme.learning import train
from gme.dashboard import render
from gme.registry import Registry
def test_temporal():
    a=simulate(Policy(),1,12,4)
    assert a==simulate(Policy(),1,12,4)
    assert a["spend"]==BUDGET*12*4
    assert len(a["timeline"])==4
def test_team():
    assert train(1,100)["synthetic"]
def test_dashboard(tmp_path):
    s=render(Registry(tmp_path/"demo.db"))
    assert "Synthetic research evidence" in s
    assert "<script" not in s
