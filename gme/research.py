"""Offline bounded generations and parallel catalog evaluation."""
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
import random
from .core import Policy,catalog,markets,evaluate,gate
def _score(args):
    p,data=args
    return evaluate(p,data)[0]["net_per_geo"],p.id,p
def parallel_search(data,workers=2):
    if type(workers) is not int or not 1<=workers<=8 or len(data)>500:raise ValueError("worker or data bounds")
    with ProcessPoolExecutor(max_workers=workers) as ex:
        return max(ex.map(_score,((p,data) for p in catalog()),chunksize=8),key=lambda x:(x[0],x[1]))[2]
def study(n=60,generations=3,workers=2,seed=42,model=None):
    if type(generations) is not int or not 1<=generations<=5:raise ValueError("generation bounds")
    rng=random.Random(seed);baseline=Policy();history=[]
    for i in range(generations):
        train=rng.getrandbits(64);hold=rng.getrandbits(64)
        data=markets(train,n)
        candidate=model.propose(baseline,evaluate(baseline,data)[0]) if model else parallel_search(data,workers)
        result=gate(baseline,candidate,markets(hold,n))
        history.append({"generation":i+1,"train_seed":train,"holdout_seed":hold,"baseline":asdict(baseline),"candidate":asdict(candidate),"report":result})
        if not result["passed"]:break
        baseline=candidate
    return {"synthetic":True,"activation":False,"history":history,"final_policy":asdict(baseline)}
