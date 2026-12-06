"""Bounded loopback read benchmark, no writes."""
import argparse,json,os,time,math
from concurrent.futures import ThreadPoolExecutor
from urllib.request import Request,urlopen
def main():
    p=argparse.ArgumentParser();p.add_argument("--port",type=int,default=8080);p.add_argument("--requests",type=int,default=1000);p.add_argument("--workers",type=int,default=16);a=p.parse_args()
    if not 1024<=a.port<=65535 or not 1<=a.requests<=10000 or not 1<=a.workers<=64:p.error("bounds")
    token=os.environ["GME_READ_TOKEN"]
    def call(_):
        start=time.monotonic()
        try:
            with urlopen(Request(f"http://127.0.0.1:{a.port}/v1/active",headers={"Authorization":"Bearer "+token}),timeout=5) as r:
                r.read(100000);ok=r.status==200
        except Exception:ok=False
        return (time.monotonic()-start)*1000,ok
    start=time.monotonic()
    with ThreadPoolExecutor(max_workers=a.workers) as pool:rows=list(pool.map(call,range(a.requests)))
    elapsed=time.monotonic()-start;times=sorted(x[0] for x in rows if x[1]);pct=lambda p:times[max(0,math.ceil(len(times)*p)-1)] if times else None
    print(json.dumps({"requests":a.requests,"failures":len(rows)-len(times),"successful_rps":len(times)/elapsed,
        "p50_ms":pct(.5),"p95_ms":pct(.95),"p99_ms":pct(.99),"scope":"local read path"},indent=2))
if __name__=="__main__":main()
