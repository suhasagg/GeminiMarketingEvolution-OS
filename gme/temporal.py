"""Multi-period aggregate campaign twin with carryover, saturation and budget constraints."""
import math,random,json,argparse
from .core import Policy,CHANNELS,CREATIVES,markets,BUDGET
from .registry import Registry
def simulate(policy,seed=42,n=24,weeks=8,carryover=.30):
    if type(weeks) is not int or not 1<=weeks<=52 or type(n) is not int or not 12<=n<=100:
        raise ValueError("temporal study bounds")
    if type(carryover) not in (int,float) or not 0<=carryover<=.8:raise ValueError("carryover bound")
    r=random.Random(seed^0xAA13);data=markets(seed,n)
    stocks=[[0.]*4 for _ in data];timeline=[]
    for t in range(weeks):
        # Each week uses the same fixed per-geo budget and explicit seasonality.
        channel=[0.]*4;organic=0.
        for i,m in enumerate(data):
            demand=m.demand*(1+.12*math.sin(2*math.pi*t/13))*r.uniform(.9,1.1)
            for j,a in enumerate(policy.allocation):
                spend=BUDGET*a/10;stocks[i][j]=carryover*stocks[i][j]+spend
                s=m.saturation[j]
                channel[j]+=m.response[j]*s*(1-math.exp(-stocks[i][j]/s))*demand*m.creative[CREATIVES.index(policy.creative)]
            organic+=m.organic
        spend=BUDGET*n;inc=sum(channel)
        timeline.append({"week":t+1,"spend":spend,"incremental_revenue":inc,"organic":organic,"net":inc-spend,
                         "channel_incremental":dict(zip(CHANNELS,channel))})
    total=sum(x["spend"] for x in timeline);inc=sum(x["incremental_revenue"] for x in timeline)
    return {"synthetic":True,"weeks":weeks,"n":n,"seed":seed,"policy":policy.id,
            "carryover":carryover,"spend":total,"incremental_revenue":inc,"iroas":inc/total,"timeline":timeline}
def main():
    p=argparse.ArgumentParser();p.add_argument("--db",default="gme.db");p.add_argument("--weeks",type=int,default=8)
    p.add_argument("--n",type=int,default=24);p.add_argument("--seed",type=int,default=42);a=p.parse_args()
    print(json.dumps(simulate(Registry(a.db).active(),a.seed,a.n,a.weeks),indent=2))
if __name__=="__main__":main()
