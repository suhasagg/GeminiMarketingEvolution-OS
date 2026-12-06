"""Bounded model/harness comparison with one holdout finalist."""
import argparse,json,time
from .core import Policy,markets,evaluate,gate,search
from .gemini import Gemini
def compare(model_ids,n=60,seed=37):
    if not 1<=len(model_ids)<=2 or len(set(model_ids))!=len(model_ids) or not 24<=n<=200:raise ValueError("bounds")
    train=markets(seed,n);hold=markets(seed+1,n);baseline=Policy();candidates=[];traces=[]
    for name,k in [("catalog",0)]+[(m,i) for m in model_ids for i in (1,2)]:
        start=time.monotonic()
        if k==0:p=search(train)
        else:
            gem=Gemini();gem.model=name
            proposals=[gem.propose(baseline,evaluate(baseline,train)[0]) for _ in range(k)]
            p=max(proposals,key=lambda x:(evaluate(x,train)[0]["net_per_geo"],x.id))
        score=evaluate(p,train)[0]["net_per_geo"]
        candidates.append((score,-k,p.id,name,p))
        traces.append({"model":name,"proposal_count":k,"training_net":score,"elapsed_seconds":time.monotonic()-start})
    _,neg,_,name,p=max(candidates,key=lambda x:x[:3])
    return {"synthetic":True,"selected_model":name,"proposals":-neg,"training_trials":traces,
        "holdout":gate(baseline,p,hold),"activation":False}
def main():
    p=argparse.ArgumentParser();p.add_argument("--models",nargs="+",required=True);p.add_argument("--confirm-network",action="store_true");a=p.parse_args()
    if not a.confirm_network:p.error("confirm model calls")
    print(json.dumps(compare(a.models),indent=2))
if __name__=="__main__":main()
