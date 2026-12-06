"""UCP 2026-04-08 sandbox cart client.

Never completes checkout, transmits payment credentials, or creates an order.
The merchant origin is trusted operator configuration, never model output.
"""
import argparse,json,os,uuid,re
from urllib.parse import urlsplit
from urllib.request import Request,build_opener,HTTPRedirectHandler
VERSION="2026-04-08";CAP="dev.ucp.shopping.cart"
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
def origin(url,allow_query=False):
    x=urlsplit(url)
    if x.scheme!="https" or not x.hostname or x.username or x.password or x.port not in (None,443) or (x.query and not allow_query) or x.fragment:raise ValueError("HTTPS origin required")
    return (x.scheme,x.hostname,x.port or 443)
def items(raw):
    if not isinstance(raw,list) or not 1<=len(raw)<=20:raise ValueError("cart item bounds")
    result=[];seen=set()
    for row in raw:
        if not isinstance(row,dict) or set(row)!={"id","quantity"}:raise ValueError("unexpected cart fields")
        item=row["id"];q=row["quantity"]
        if not isinstance(item,str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,120}",item) or item in seen or type(q) is not int or not 1<=q<=10:raise ValueError("invalid item or quantity")
        seen.add(item);result.append({"item":{"id":item},"quantity":q})
    return result
def _call(url,body=None,headers=None):
    req=Request(url,data=None if body is None else json.dumps(body).encode(),headers={"Accept":"application/json","Content-Type":"application/json",**(headers or {})},method="GET" if body is None else "POST")
    with build_opener(NoRedirect()).open(req,timeout=20) as r:
        data=r.read(1_000_001)
        if len(data)>1_000_000:raise ValueError("response too large")
    value=json.loads(data)
    if not isinstance(value,dict):raise ValueError("invalid response")
    return value
def discover(merchant):
    x=urlsplit(merchant);expected=origin(merchant)
    if x.path not in ("","/"):raise ValueError("merchant origin must not contain path")
    profile=_call(merchant.rstrip("/")+"/.well-known/ucp")
    ucp=profile["ucp"]
    if ucp["version"]!=VERSION or not any(v.get("version")==VERSION for v in ucp["capabilities"].get(CAP,[])):raise ValueError("unsupported cart capability")
    for s in ucp["services"]["dev.ucp.shopping"]:
        ep=s.get("endpoint","")
        if s.get("version")==VERSION and s.get("transport")=="rest" and origin(ep)==expected:
            # Pin endpoint to the separately reviewed local operator configuration.
            if ep.rstrip("/")!=os.environ["GME_UCP_CART_ENDPOINT"].rstrip("/"):raise ValueError("endpoint not approved")
            return ep.rstrip("/")
    raise ValueError("no compatible approved cart service")
def transfer(merchant,raw,key,*,confirmed=False):
    if not confirmed:raise PermissionError("explicit sandbox cart-transfer approval required")
    key=str(uuid.UUID(key))
    body={"line_items":items(raw)}
    endpoint=discover(merchant)
    result=_call(endpoint+"/carts",body,{"Authorization":"Bearer "+os.environ["GME_UCP_SANDBOX_TOKEN"],
        "Idempotency-Key":key,"Request-Id":str(uuid.uuid4()),"Payment-Environment":"sandbox"})
    url=result["continue_url"]
    if origin(url,allow_query=True)!=origin(merchant):raise ValueError("unapproved continuation origin")
    if not any(v.get("version")==VERSION for v in result.get("ucp",{}).get("capabilities",{}).get(CAP,[])):raise ValueError("incompatible response")
    return {"sandbox":True,"cart_id":str(result["id"])[:240],"continue_url":url,
        "currency":result.get("currency"),"totals":result.get("totals",[]),"order_placed":False,"payment_submitted":False}
def main():
    p=argparse.ArgumentParser();p.add_argument("items_json");p.add_argument("--idempotency-key",required=True);p.add_argument("--confirm-sandbox-transfer",action="store_true");a=p.parse_args()
    if not a.confirm_sandbox_transfer:p.error("confirm sandbox cart transfer")
    with open(a.items_json,encoding="utf-8") as src:
        raw=src.read(20001)
    if len(raw)>20000:raise ValueError("input limit")
    print(json.dumps(transfer(os.environ["GME_UCP_MERCHANT_ORIGIN"],json.loads(raw),a.idempotency_key,confirmed=True),indent=2))
if __name__=="__main__":main()
