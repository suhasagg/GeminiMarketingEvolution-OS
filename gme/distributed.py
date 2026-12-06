"""Optional Ray task waves for aggregate synthetic policy evaluation."""
from .core import catalog,evaluate
def score_chunk(policies,data):
    return [(evaluate(p,data)[0]["net_per_geo"],p.id,p) for p in policies]
def search(data,workers=4):
    import ray
    if not ray.is_initialized():raise RuntimeError("connect to authorized private Ray cluster explicitly")
    if type(workers) is not int or not 1<=workers<=8 or not 12<=len(data)<=500:raise ValueError("bounds")
    remote=ray.remote(num_cpus=1)(score_chunk);shared=ray.put(data);policies=list(catalog());results=[]
    for offset in range(0,len(policies),workers*8):
        jobs=[remote.remote(policies[i:i+8],shared) for i in range(offset,min(offset+workers*8,len(policies)),8)]
        try:results.extend(row for batch in ray.get(jobs,timeout=120) for row in batch)
        except Exception:
            for job in jobs:ray.cancel(job,force=False)
            raise
    return max(results,key=lambda row:(row[0],row[1]))[2]
def main():
    import ray,json,argparse
    from dataclasses import asdict
    from .core import markets,gate,Policy
    p=argparse.ArgumentParser();p.add_argument("--workers",type=int,default=4);p.add_argument("--confirm-private-cluster",action="store_true");a=p.parse_args()
    if not a.confirm_private_cluster:p.error("confirm authorized private Ray cluster")
    ray.init(address="auto")
    try:
        candidate=search(markets(22,60),a.workers)
        print(json.dumps({"candidate":asdict(candidate),"holdout":gate(Policy(),candidate,markets(33,60))},indent=2))
    finally:ray.shutdown()
if __name__=="__main__":main()
