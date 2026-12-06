"""Fixed endpoint read-only reporting adapters."""
import argparse,json,os,re
from urllib.request import Request,build_opener,HTTPRedirectHandler
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
def _id(name):
    v=os.environ[name]
    if not re.fullmatch(r"[0-9]{1,20}",v):raise ValueError("invalid account id")
    return v
def _read(url,token,body=None,extra=None):
    req=Request(url,data=None if body is None else json.dumps(body).encode(),
        headers={"Authorization":"Bearer "+token,"Accept":"application/json","Content-Type":"application/json",**(extra or {})},
        method="GET" if body is None else "POST")
    with build_opener(NoRedirect()).open(req,timeout=25) as r:
        raw=r.read(2000001)
        if len(raw)>2000000:raise ValueError("response cap")
    obj=json.loads(raw)
    if not isinstance(obj,dict):raise ValueError("invalid envelope")
    return obj
def _rows(obj,key,fields):
    rows=obj.get(key,[])
    if not isinstance(rows,list):raise ValueError("invalid rows")
    return {"rows":[{k:str(r.get(k,""))[:240] for k in fields} for r in rows[:50] if isinstance(r,dict)],
            "complete":not obj.get("nextPageToken") and len(rows)<=50}
def dv360():
    return _rows(_read("https://displayvideo.googleapis.com/v4/advertisers/"+_id("GME_DV360_ADVERTISER")+"/campaigns?pageSize=50",os.environ["GME_DV360_TOKEN"]),"campaigns",("campaignId","displayName","entityStatus"))
def cm360():
    return _rows(_read("https://dfareporting.googleapis.com/dfareporting/v5/userprofiles/"+_id("GME_CM360_PROFILE")+"/advertisers?maxResults=50",os.environ["GME_CM360_TOKEN"]),"advertisers",("id","name","status"))
def merchant():
    return _rows(_read("https://merchantapi.googleapis.com/accounts/v1/accounts?pageSize=50",os.environ["GME_MERCHANT_TOKEN"]),"accounts",("name","accountName"))
def sa360():
    extra={"login-customer-id":_id("GME_SA360_LOGIN")} if os.environ.get("GME_SA360_LOGIN") else {}
    obj=_read("https://searchads360.googleapis.com/v0/customers/"+_id("GME_SA360_CUSTOMER")+"/searchAds360:search",os.environ["GME_SA360_TOKEN"],
        {"query":"SELECT campaign.id, campaign.status FROM campaign LIMIT 50"},extra)
    return _rows({"campaigns":[r.get("campaign",{}) for r in obj.get("results",[])],"nextPageToken":obj.get("nextPageToken")},"campaigns",("id","status"))
def main():
    p=argparse.ArgumentParser();p.add_argument("resource",choices=("dv360","sa360","cm360","merchant"));p.add_argument("--confirm-authorized-read",action="store_true");a=p.parse_args()
    if not a.confirm_authorized_read:p.error("confirm authorized read")
    print(json.dumps({"scope":"read-only metadata","result":{"dv360":dv360,"sa360":sa360,"cm360":cm360,"merchant":merchant}[a.resource]()},indent=2))
if __name__=="__main__":main()
