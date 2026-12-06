import pytest,json
from gme.google_extended import dv360,sa360,merchant,cm360
def test_reporting(monkeypatch):
    for k in ("GME_DV360_TOKEN","GME_CM360_TOKEN","GME_SA360_TOKEN","GME_MERCHANT_TOKEN"):monkeypatch.setenv(k,"test")
    for k in ("GME_DV360_ADVERTISER","GME_CM360_PROFILE","GME_SA360_CUSTOMER"):monkeypatch.setenv(k,"123")
    def fake(url,token,body=None,extra=None):
        if "displayvideo" in url:return {"campaigns":[{"campaignId":"123"}]}
        if "dfareporting" in url:return {"advertisers":[{"id":"123"}]}
        if "searchads360" in url:
            assert body["query"].endswith("LIMIT 50")
            return {"results":[{"campaign":{"id":"123"}}]}
        return {"accounts":[{"name":"accounts/123"}]}
    monkeypatch.setattr("gme.google_extended._read",fake)
    assert dv360()["rows"][0]["campaignId"]=="123"
    assert cm360()["rows"][0]["id"]=="123"
    assert sa360()["rows"][0]["id"]=="123"
    assert merchant()["rows"][0]["name"]=="accounts/123"
def test_tenants(tmp_path,monkeypatch):
    from fastapi.testclient import TestClient
    from gme.tenants import create_tenant_app
    monkeypatch.setenv("GME_TENANT_ROOT",str(tmp_path));monkeypatch.setenv("GME_TENANTS_JSON",json.dumps({"a":{"reader":"a"*32,"operator":"b"*32},"b":{"reader":"c"*32,"operator":"d"*32}}))
    c=TestClient(create_tenant_app())
    assert c.get("/tenants/a/v1/active",headers={"Authorization":"Bearer "+"a"*32}).status_code==200
    assert c.get("/tenants/b/v1/active",headers={"Authorization":"Bearer "+"a"*32}).status_code==401
def test_deep_optional():
    pytest.importorskip("torch")
    from gme.deep_learning import train
    assert train(episodes=20,horizon=2)["synthetic"]
