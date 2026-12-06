"""Aggregate synthetic campaign response, bounded allocation and paired evaluation."""
from dataclasses import dataclass,asdict
from itertools import product
import json,hashlib,random,math,statistics
CHANNELS=("search","youtube","display","shopping")
CREATIVES=("benefit","education","comparison")
BUDGET=10000.
def canonical(obj):
    return json.dumps(obj,sort_keys=True,separators=(",",":"),allow_nan=False)
def digest(obj):
    return hashlib.sha256(canonical(obj).encode()).hexdigest()
@dataclass(frozen=True)
class Policy:
    allocation:tuple[int,...]=(3,3,2,2)
    creative:str="benefit"
    def __post_init__(self):
        if not isinstance(self.allocation,(tuple,list)) or len(self.allocation)!=4 or any(type(x) is not int or not 1<=x<=5 for x in self.allocation) or sum(self.allocation)!=10:
            raise ValueError("allocation must sum to ten, each channel 1..5")
        object.__setattr__(self,"allocation",tuple(self.allocation))
        if self.creative not in CREATIVES:raise ValueError("unknown creative")
    @property
    def id(self):return digest(asdict(self))

@dataclass(frozen=True)
class Market:
    geo:str
    demand:float
    response:tuple[float,...]
    saturation:tuple[float,...]
    creative:tuple[float,...]
    organic:float
    noise:float

def markets(seed,n=48):
    if type(n) is not int or not 12<=n<=500:raise ValueError("12..500 geo clusters")
    r=random.Random(seed)
    return [Market(f"synthetic-geo-{i}",r.uniform(.7,1.3),
                   tuple(r.uniform(.75,1.25)*a for a in (3.4,2.6,1.7,3.0)),
                   tuple(r.uniform(1100,2400) for _ in CHANNELS),
                   tuple(r.uniform(.92,1.08) for _ in CREATIVES),
                   r.uniform(1500,3500),r.gauss(0,100)) for i in range(n)]

def outcome(policy,market):
    spends=[BUDGET*x/10 for x in policy.allocation]
    factor=market.creative[CREATIVES.index(policy.creative)]
    # Authored saturation curves, no individual users or inferred personal traits.
    incremental=sum(a*s*(1-math.exp(-x/s)) for a,s,x in zip(market.response,market.saturation,spends))*market.demand*factor
    return {"spend":sum(spends),"incremental_revenue":incremental,
            "revenue":market.organic+market.noise+incremental,
            "net":incremental-sum(spends)}

def evaluate(policy,data):
    if not data:raise ValueError("empty markets")
    rows=[outcome(policy,m) for m in data]
    sums={key:sum(r[key] for r in rows) for key in rows[0]}
    return {**sums,"n":len(data),"iroas":sums["incremental_revenue"]/sums["spend"],
            "net_per_geo":sums["net"]/len(data),"synthetic":True},[r["net"] for r in rows]

def catalog():
    for a in product(range(1,6),repeat=4):
        if sum(a)==10:
            for c in CREATIVES:yield Policy(a,c)

def search(data):
    return max(catalog(),key=lambda p:(evaluate(p,data)[0]["net_per_geo"],p.id))

def gate(baseline,candidate,data):
    b,x=evaluate(baseline,data);c,y=evaluate(candidate,data)
    diffs=[v-u for u,v in zip(x,y)]
    mean=statistics.mean(diffs);se=statistics.stdev(diffs)/math.sqrt(len(diffs))
    # Approximate normal CI; independent synthetic clusters assumed.
    lower=mean-1.96*se
    reasons=[]
    if baseline.id==candidate.id:reasons.append("same configuration")
    if lower<=0:reasons.append("paired lower bound not positive")
    if abs(c["spend"]-b["spend"])>1e-6:reasons.append("unequal spend")
    if sum(d<0 for d in diffs)/len(diffs)>.35:reasons.append("too many geo regressions")
    return {"baseline":b,"candidate":c,"mean_delta":mean,"approx_95_interval":[lower,mean+1.96*se],
            "negative_geo_fraction":sum(d<0 for d in diffs)/len(diffs),
            "passed":not reasons,"reasons":reasons,"synthetic":True}

def plan(policy):
    return {"budget_agent":dict(zip(CHANNELS,[BUDGET*a/10 for a in policy.allocation])),
            "creative_agent":{"template":policy.creative},
            "measurement_agent":{"metric":"incremental revenue minus spend","scope":"synthetic"},
            "activation":"simulation_only","policy_id":policy.id}
