"""Cooperative tabular bandits with shared aggregate reward, no live deployment."""
import random,argparse,json
from dataclasses import asdict
from .core import Policy,catalog,CREATIVES,markets,outcome,gate
# Separate agents pick a feasible channel allocation and creative. One-step shared reward.
ALLOCATIONS=sorted({p.allocation for p in catalog()})
def train(seed=42,episodes=2000):
    if type(episodes) is not int or not 100<=episodes<=10000:raise ValueError("episode bound")
    rng=random.Random(seed);q=[[0.]*len(ALLOCATIONS),[0.]*len(CREATIVES)];counts=[[0]*len(x) for x in q]
    for i in range(episodes):
        m=markets(rng.getrandbits(64),12)[0]
        actions=[rng.randrange(len(t)) if rng.random()<.2 else max(range(len(t)),key=lambda j:t[j]) for t in q]
        p=Policy(ALLOCATIONS[actions[0]],CREATIVES[actions[1]])
        reward=outcome(p,m)["net"]
        for a,j in enumerate(actions):
            counts[a][j]+=1;q[a][j]+=(reward-q[a][j])/counts[a][j]
    best=[max(range(len(t)),key=lambda j:t[j]) for t in q]
    policy=Policy(ALLOCATIONS[best[0]],CREATIVES[best[1]])
    return {"synthetic":True,"method":"cooperative independent tabular bandit, one-step RL","policy":asdict(policy),
            "counts":counts,"holdout":gate(Policy(),policy,markets(seed^0xB12,100))}
def main():
    p=argparse.ArgumentParser();p.add_argument("--seed",type=int,default=42);p.add_argument("--episodes",type=int,default=2000);a=p.parse_args()
    print(json.dumps(train(a.seed,a.episodes),indent=2))
if __name__=="__main__":main()
