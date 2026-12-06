"""AlphaEvolve-inspired bounded algorithm discovery over a typed allocation DSL.

No executable model output, dynamic imports, source rewriting, or evaluator changes.
"""
import argparse,json,math,random,statistics
from dataclasses import dataclass,asdict
from .core import Policy,markets,evaluate,digest,CREATIVES
@dataclass(frozen=True)
class Algorithm:
    mode:str="marginal"
    exploration:int=0
    creative:str="benefit"
    def __post_init__(self):
        if self.mode not in ("marginal","equal","response","saturation") or type(self.exploration) is not int or not 0<=self.exploration<=3 or self.creative not in CREATIVES:raise ValueError("invalid algorithm")
    @property
    def id(self):return digest(asdict(self))
def allocate(a,data):
    response=[statistics.mean(m.response[j]*m.demand for m in data) for j in range(4)]
    saturation=[statistics.mean(m.saturation[j] for m in data) for j in range(4)]
    units=[1]*4
    for _ in range(6):
        def score(j):
            if a.mode=="equal":v=-units[j]
            elif a.mode=="response":v=response[j]/(1+units[j])
            elif a.mode=="saturation":v=saturation[j]/(1+units[j])
            else:v=response[j]*saturation[j]*(math.exp(-1000*units[j]/saturation[j])-math.exp(-1000*(units[j]+1)/saturation[j]))
            # Fixed DSL parameter favors under-allocated channels.
            return v/(1+a.exploration*units[j]*.1) if a.mode!="equal" else v
        j=max((j for j in range(4) if units[j]<5),key=lambda j:(score(j),-j))
        units[j]+=1
    return Policy(tuple(units),a.creative)
def evolve(seed=21,generations=4,population_size=12):
    if type(generations) is not int or not 1<=generations<=8 or type(population_size) is not int or not 4<=population_size<=24:raise ValueError("bounds")
    rng=random.Random(seed);train=markets(rng.getrandbits(64),80);hold=markets(rng.getrandbits(64),80)
    modes=("marginal","equal","response","saturation")
    pop=[Algorithm("equal",0,"benefit")]+[Algorithm(rng.choice(modes),rng.randrange(4),rng.choice(CREATIVES)) for _ in range(population_size-1)]
    baseline=Algorithm("equal",0,"benefit");trace=[]
    def rank(a):return evaluate(allocate(a,train),train)[0]["net_per_geo"],a.id
    for g in range(generations):
        winners=sorted(set(pop),key=rank,reverse=True)[:3]
        trace.append({"generation":g+1,"best":asdict(winners[0]),"training_net":rank(winners[0])[0]})
        pop=list(winners)
        while len(pop)<population_size:
            p=rng.choice(winners);q=rng.choice(winners)
            pop.append(Algorithm(rng.choice([p.mode,q.mode,rng.choice(modes)]),rng.choice([p.exploration,q.exploration,rng.randrange(4)]),rng.choice([p.creative,q.creative,rng.choice(CREATIVES)])))
    best=winners[0]
    # Algorithms are frozen; each derives a policy from training, never the holdout.
    from .core import gate
    return {"synthetic":True,"method":"typed heuristic evolution","trace":trace,"algorithm":asdict(best),"policy":asdict(allocate(best,train)),
        "holdout":gate(allocate(baseline,train),allocate(best,train),hold),"activation":False}
def main():
    p=argparse.ArgumentParser();p.add_argument("--seed",type=int,default=21);p.add_argument("--generations",type=int,default=4);a=p.parse_args()
    print(json.dumps(evolve(a.seed,a.generations),indent=2))
if __name__=="__main__":main()
