"""Cooperative deep policy networks, bounded synthetic temporal training."""
import argparse,json,random,math
from dataclasses import asdict
from .core import Policy,CREATIVES,catalog,markets,BUDGET,gate
ALLOCATIONS=sorted({p.allocation for p in catalog()})
def train(seed=42,episodes=500,horizon=8):
    import torch
    from torch import nn
    if type(episodes) is not int or not 20<=episodes<=3000 or type(horizon) is not int or not 2<=horizon<=12:raise ValueError("bounds")
    torch.manual_seed(seed);torch.set_num_threads(1);rng=random.Random(seed)
    nets=[nn.Sequential(nn.Linear(5,32),nn.Tanh(),nn.Linear(32,k)) for k in (len(ALLOCATIONS),len(CREATIVES))]
    params=[p for net in nets for p in net.parameters()];opt=torch.optim.Adam(params,lr=.002)
    def episode(m,training):
        stock=[0.]*4;logs=[];rewards=[];ent=[]
        for t in range(horizon):
            obs=torch.tensor([t/horizon]+[x/BUDGET for x in stock],dtype=torch.float32)
            ds=[torch.distributions.Categorical(logits=net(obs)) for net in nets]
            actions=[d.sample() if training else d.logits.argmax() for d in ds]
            p=Policy(ALLOCATIONS[int(actions[0])],CREATIVES[int(actions[1])])
            stock=[.3*x+BUDGET*a/10 for x,a in zip(stock,p.allocation)]
            rev=sum(a*s*(1-math.exp(-x/s)) for a,s,x in zip(m.response,m.saturation,stock))*m.demand*m.creative[CREATIVES.index(p.creative)]
            rewards.append((rev-BUDGET)/BUDGET)
            logs.append(sum(d.log_prob(a) for d,a in zip(ds,actions)));ent.append(sum(d.entropy() for d in ds))
        return logs,rewards,ent
    for _ in range(episodes):
        logs,rewards,ent=episode(markets(rng.getrandbits(64),12)[0],True)
        returns=[];r=0.
        for reward in reversed(rewards):r=reward+.95*r;returns.insert(0,r)
        ret=torch.tensor(returns);adv=(ret-ret.mean())/(ret.std(unbiased=False)+1e-6)
        loss=-(torch.stack(logs)*adv).mean()-.01*torch.stack(ent).mean()
        opt.zero_grad();loss.backward();torch.nn.utils.clip_grad_norm_(params,1.);opt.step()
    with torch.no_grad():
        obs=torch.zeros(5);choices=[int(net(obs).argmax()) for net in nets]
        p=Policy(ALLOCATIONS[choices[0]],CREATIVES[choices[1]])
        # Compare frozen temporal decisions to a fixed-policy comparator on separate markets.
        diffs=[]
        for m in markets(seed^0x783,100):
            learned=sum(episode(m,False)[1]);stock=[0.]*4;baseline=0.
            for _ in range(horizon):
                stock=[.3*x+BUDGET*a/10 for x,a in zip(stock,Policy().allocation)]
                rev=sum(a*s*(1-math.exp(-x/s)) for a,s,x in zip(m.response,m.saturation,stock))*m.demand*m.creative[0]
                baseline+=(rev-BUDGET)/BUDGET
            diffs.append(learned-baseline)
    import statistics
    mean=statistics.mean(diffs);margin=1.96*statistics.stdev(diffs)/math.sqrt(len(diffs))
    return {"synthetic":True,"method":"two-network cooperative REINFORCE","episodes":episodes,"horizon":horizon,
        "first_step_candidate":asdict(p),"static_holdout":gate(Policy(),p,markets(seed^0x987,100)),
        "temporal_holdout":{"paired_mean":mean,"approx_interval":[mean-margin,mean+margin],"n":len(diffs)},"live_activation":False}
def main():
    p=argparse.ArgumentParser();p.add_argument("--episodes",type=int,default=500);p.add_argument("--horizon",type=int,default=8);a=p.parse_args()
    print(json.dumps(train(episodes=a.episodes,horizon=a.horizon),indent=2))
if __name__=="__main__":main()
