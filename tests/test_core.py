import pytest
from gme.core import *
from gme.registry import Registry,Conflict
from gme.causal import analyze,synthetic_pairs
from gme.evidence import Evidence
from gme.research import study
def test_catalog_and_budget():
    data=markets(1,24)
    assert data==markets(1,24)
    assert all(sum(p.allocation)==10 for p in catalog())
    assert evaluate(Policy(),data)[0]["spend"]==240000
    assert not gate(Policy(),Policy(),data)["passed"]
    with pytest.raises(ValueError):Policy((10,0,0,0))
def test_geo():
    result=analyze(synthetic_pairs(),permutations=100)
    assert result["mean_did"]>0 and not result["assumptions_verified"]
    assert 0<result["randomization_p"]<=1
def test_registry(tmp_path):
    reg=Registry(tmp_path/"state.db");e=reg.experiment(48)
    assert reg.verify()
    with pytest.raises(Conflict):reg.promote(e["id"],"0"*64)
    if e["status"]=="pending":
        assert reg.promote(e["id"],e["baseline"])["status"]=="promoted"
        assert reg.rollback(e["id"])["status"]=="rolled_back"
    assert Evidence(reg).retrieve("study:"+e["id"],"policy")
def test_research():
    assert study(24,1,1)["synthetic"]
def test_api(tmp_path):
    from fastapi.testclient import TestClient
    from gme.api import create_app
    c=TestClient(create_app(Registry(tmp_path/"api.db"),"r"*32,"o"*32))
    assert c.get("/healthz").status_code==200
    assert c.get("/v1/active").status_code==401
    assert c.get("/v1/active",headers={"Authorization":"Bearer "+"r"*32}).status_code==200
    assert c.post("/v1/studies",json={"n":24},headers={"Authorization":"Bearer "+"r"*32}).status_code==403
