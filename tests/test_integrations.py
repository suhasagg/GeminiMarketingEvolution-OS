import pytest
from gme.algorithm_discovery import Algorithm,allocate,evolve
from gme.core import markets
from gme.ads_execution import prepare,execute
from gme.ucp import items,origin,transfer
from gme.commerce import recommend
def test_algorithm():
    a=allocate(Algorithm(),markets(1,24))
    assert sum(a.allocation)==10 and min(a.allocation)>=1
    result=evolve(1,2,4)
    assert len(result["trace"])==2 and not result["activation"]
def test_ads_approval(monkeypatch):
    monkeypatch.setenv("GME_ADS_CUSTOMER","123")
    p=prepare("123","456","PAUSED")
    with pytest.raises(PermissionError):execute(p,apply=True,approval="wrong")
    with pytest.raises(ValueError):prepare("123","456","REMOVE")
def test_cart():
    assert items([{"id":"demo","quantity":2}])[0]["item"]["id"]=="demo"
    with pytest.raises(ValueError):items([{"id":"demo","quantity":0}])
    with pytest.raises(ValueError):origin("http://example.com")
    with pytest.raises(PermissionError):transfer("https://example.com",[],"bad")
def test_recommend():
    rows=[{"id":"1","title":"Blue shoe","description":"sport"},{"id":"2","title":"Coat","description":"winter"}]
    assert recommend(rows,"shoe")[0]["id"]=="1"
def test_vertex_optional(tmp_path):
    pytest.importorskip("sklearn")
    from gme.vertex_training import train
    r=train(tmp_path)
    assert r["synthetic"] and not r["deployment"] and (tmp_path/"model.joblib").exists()
