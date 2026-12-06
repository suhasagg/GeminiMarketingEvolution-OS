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

def test_ucp_continue_url(monkeypatch):
    from gme import ucp
    merchant="https://merchant.example"
    monkeypatch.setenv("GME_UCP_CART_ENDPOINT",merchant+"/ucp/v1")
    monkeypatch.setenv("GME_UCP_SANDBOX_TOKEN","fixture")
    def call(url,body=None,headers=None):
        if body is None:return {"ucp":{"version":ucp.VERSION,"capabilities":{ucp.CAP:[{"version":ucp.VERSION}]},
            "services":{"dev.ucp.shopping":[{"version":ucp.VERSION,"transport":"rest","endpoint":merchant+"/ucp/v1"}]}}}
        assert headers["Payment-Environment"]=="sandbox"
        assert body["line_items"][0]["quantity"]==2
        return {"id":"fixture-cart","continue_url":merchant+"/checkout?cart=fixture","ucp":{"capabilities":{ucp.CAP:[{"version":ucp.VERSION}]}}}
    monkeypatch.setattr(ucp,"_call",call)
    r=ucp.transfer(merchant,[{"id":"item-1","quantity":2}],"f89e668c-2e67-469a-b355-f5e1b67a5f09",confirmed=True)
    assert r["continue_url"].endswith("cart=fixture") and not r["order_placed"]
def test_create_plan(monkeypatch):
    from gme.ads_execution import create_paused
    monkeypatch.setenv("GME_ADS_CUSTOMER","123")
    p=create_paused("GME-test-demo",1000000)
    assert p["status"]=="PAUSED"
    with pytest.raises(PermissionError):create_paused("GME-test-demo",1000000,apply=True,approval="bad")
