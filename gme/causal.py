"""Matched-pair geographic randomized experiment analysis, aggregate outcomes only."""
import math,statistics,random,csv,argparse,json
from .core import markets,outcome,Policy
def analyze(pairs,seed=4,permutations=2000):
    if not 12<=len(pairs)<=500 or type(permutations) is not int or not 100<=permutations<=20000:
        raise ValueError("pair or permutation bounds")
    # Each row contains one randomized treated/control geo pair and pre/post revenue.
    diffs=[];spend=0.
    for row in pairs:
        if len(row)!=5 or any(type(x) not in (int,float) or not math.isfinite(x) or x<0 for x in row):
            raise ValueError("nonnegative finite aggregate numbers required")
        tp,tq,cp,cq,extra=row
        diffs.append((tq-tp)-(cq-cp));spend+=extra
    obs=statistics.mean(diffs);se=statistics.stdev(diffs)/math.sqrt(len(diffs))
    r=random.Random(seed);extreme=0
    for _ in range(permutations):
        perm=abs(sum(x*(1 if r.getrandbits(1) else -1) for x in diffs)/len(diffs))
        extreme+=int(perm>=abs(obs)-1e-12)
    return {"pairs":len(diffs),"mean_did":obs,"approx_95_interval":[obs-1.96*se,obs+1.96*se],
            "randomization_p":(extreme+1)/(permutations+1),
            "incremental_roas":sum(diffs)/spend if spend else None,
            "assumptions_verified":False,
            "assumptions":["randomized assignment within pairs","no interference","fixed horizon","valid matched pairs","extra spend measured correctly"]}
def read_csv(path):
    fields=["treated_pre","treated_post","control_pre","control_post","incremental_spend"]
    with open(path,newline="",encoding="utf-8") as src:
        reader=csv.DictReader(src)
        if reader.fieldnames!=fields:raise ValueError("expected exact aggregate columns")
        result=[]
        for row in reader:
            if row.get(None):raise ValueError("extra values")
            if len(result)>=500:raise ValueError("too many pairs")
            result.append(tuple(float(row[k]) for k in fields))
    return result
def synthetic_pairs(seed=17,n=24):
    r=random.Random(seed)
    return [(a:=r.uniform(1000,5000),a+200+r.uniform(-100,100),
             b:=r.uniform(1000,5000),b+r.uniform(-100,100),100.) for _ in range(n)]
def main():
    p=argparse.ArgumentParser();p.add_argument("--csv");p.add_argument("--confirm-authorized-aggregates",action="store_true");a=p.parse_args()
    if a.csv and not a.confirm_authorized_aggregates:p.error("confirm authorized aggregate data")
    result=analyze(read_csv(a.csv) if a.csv else synthetic_pairs())
    result["synthetic"]=not bool(a.csv)
    print(json.dumps(result,indent=2,allow_nan=False))
if __name__=="__main__":main()
