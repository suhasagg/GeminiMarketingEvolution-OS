"""Local measured throughput, percentile latency and Python allocation peak."""
import argparse,time,json,math,tracemalloc
from concurrent.futures import ThreadPoolExecutor
from gme.core import Policy,markets,evaluate
def main():
    p=argparse.ArgumentParser();p.add_argument("--n",type=int,default=500)
    p.add_argument("--requests",type=int,default=100);p.add_argument("--workers",type=int,default=4);a=p.parse_args()
    if not 12<=a.n<=500 or not 1<=a.requests<=1000 or not 1<=a.workers<=16:p.error("workload limits")
    data=markets(42,a.n);policy=Policy()
    def run(_):
        start=time.perf_counter();evaluate(policy,data);return (time.perf_counter()-start)*1000
    tracemalloc.start();start=time.perf_counter()
    with ThreadPoolExecutor(max_workers=a.workers) as pool:times=sorted(pool.map(run,range(a.requests)))
    elapsed=time.perf_counter()-start;_,peak=tracemalloc.get_traced_memory();tracemalloc.stop()
    pct=lambda p:times[max(0,math.ceil(len(times)*p)-1)]
    print(json.dumps({"synthetic":True,"requests":a.requests,"geos":a.n,"workers":a.workers,"requests_per_sec":a.requests/elapsed,
                      "p50_ms":pct(.5),"p95_ms":pct(.95),"p99_ms":pct(.99),"peak_python_bytes":peak},indent=2))
if __name__=="__main__":main()
