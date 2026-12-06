"""Merchant product metadata and local product search. No consumer profiling."""
import argparse,json,os,re
from .google_extended import _read,_id
def products():
    account=_id("GME_MERCHANT_ACCOUNT")
    obj=_read("https://merchantapi.googleapis.com/products/v1/accounts/"+account+"/products?pageSize=50",os.environ["GME_MERCHANT_TOKEN"])
    rows=obj.get("products",[])
    if not isinstance(rows,list):raise ValueError("invalid products")
    result=[]
    for row in rows[:50]:
        a=row.get("productAttributes",row.get("attributes",{}))
        result.append({"id":str(row.get("name",""))[:240],"title":str(a.get("title",""))[:240],
            "description":str(a.get("description",""))[:1000],"price":a.get("price"),"availability":a.get("availability")})
    return {"products":result,"complete":not obj.get("nextPageToken") and len(rows)<=50}
def recommend(rows,query,limit=10):
    if not 1<=len(query)<=250 or not 1<=limit<=20 or len(rows)>50:raise ValueError("bounds")
    terms=set(re.findall(r"\w+",query.lower()))
    scored=[]
    for r in rows:
        score=len(terms & set(re.findall(r"\w+",(r["title"]+" "+r["description"]).lower())))
        if score:scored.append((score,r["id"],r))
    return [r for _,_,r in sorted(scored,key=lambda a:(-a[0],a[1]))[:limit]]
def main():
    p=argparse.ArgumentParser();p.add_argument("--query");p.add_argument("--confirm-authorized-read",action="store_true");a=p.parse_args()
    if not a.confirm_authorized_read:p.error("confirm authorized catalog read")
    report=products()
    if a.query:report["recommendations"]=recommend(report["products"],a.query)
    print(json.dumps(report,indent=2))
if __name__=="__main__":main()
