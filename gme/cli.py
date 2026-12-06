import argparse,json
from dataclasses import asdict
from .registry import Registry
from .core import plan
from .research import study
from .evidence import Evidence
from .gemini import Gemini
def main():
    p=argparse.ArgumentParser();p.add_argument("--db",default="gme.db")
    sub=p.add_subparsers(dest="cmd",required=True)
    for name in ("active","history","verify"):sub.add_parser(name)
    e=sub.add_parser("experiment");e.add_argument("--n",type=int,default=60);e.add_argument("--gemini",action="store_true")
    e=sub.add_parser("research");e.add_argument("--n",type=int,default=60);e.add_argument("--generations",type=int,default=3);e.add_argument("--workers",type=int,default=2);e.add_argument("--gemini",action="store_true")
    e=sub.add_parser("promote");e.add_argument("id");e.add_argument("expected")
    e=sub.add_parser("rollback");e.add_argument("id")
    e=sub.add_parser("evidence");e.add_argument("root");e.add_argument("question");e.add_argument("--semantic",action="store_true")
    e=sub.add_parser("google-read");e.add_argument("resource",choices=("ads-test","ga4","bigquery"));e.add_argument("--confirm-authorized-read",action="store_true")
    a=p.parse_args()
    if a.cmd=="google-read":
        if not a.confirm_authorized_read:p.error("confirm authorized read")
        from .google_data import ads_test,ga4,bigquery_aggregate
        result={"ads-test":ads_test,"ga4":ga4,"bigquery":bigquery_aggregate}[a.resource]()
    elif a.cmd=="research":
        result=study(a.n,a.generations,a.workers,model=Gemini() if a.gemini else None)
    else:
        reg=Registry(a.db)
        if a.cmd=="active":
            policy=reg.active();result={"policy":asdict(policy),"plan":plan(policy)}
        elif a.cmd=="history":result=reg.history()
        elif a.cmd=="verify":result={"valid":reg.verify()}
        elif a.cmd=="experiment":result=reg.experiment(a.n,Gemini().propose if a.gemini else None)
        elif a.cmd=="promote":result=reg.promote(a.id,a.expected)
        elif a.cmd=="rollback":result=reg.rollback(a.id)
        else:result=Evidence(reg).retrieve(a.root,a.question,Gemini() if a.semantic else None)
    print(json.dumps(result,indent=2,allow_nan=False))
if __name__=="__main__":main()
