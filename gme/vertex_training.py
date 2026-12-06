"""Train a synthetic aggregate response regressor, independent test split, GCS artifacts.

Run locally or as the entry point of the Vertex custom training container.
No real customer data and no deployment.
"""
import argparse,json,os,tempfile,math
from pathlib import Path
from .core import markets,Policy,catalog,outcome,digest
def dataset(seed,n):
    rows=[];target=[];policies=list(catalog())
    for m in markets(seed,n):
        for p in policies[::7]:
            rows.append([m.demand,*m.response,*m.saturation,*m.creative,*p.allocation,float(("benefit","education","comparison").index(p.creative))])
            target.append(outcome(p,m)["incremental_revenue"])
    return rows,target
def train(out):
    import joblib,numpy as np
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.metrics import mean_absolute_error
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    x,y=dataset(101,80);xt,yt=dataset(202,40)
    model=RandomForestRegressor(n_estimators=80,max_depth=12,n_jobs=2,random_state=7).fit(x,y)
    baseline=float(np.mean(y))
    baseline_mae=float(mean_absolute_error(yt,[baseline]*len(yt)))
    mae=float(mean_absolute_error(yt,model.predict(xt)))
    report={"synthetic":True,"train_geo_seed":101,"holdout_geo_seed":202,"train_rows":len(y),"holdout_rows":len(yt),
        "mae":mae,"baseline_mae":baseline_mae,"passed":math.isfinite(mae) and mae<baseline_mae*.9,
        "deployment":False,"model_type":"RandomForestRegressor"}
    joblib.dump(model,out/"model.joblib")
    report["model_sha256"]=__import__("hashlib").sha256((out/"model.joblib").read_bytes()).hexdigest()
    report["report_digest"]=digest(report)
    (out/"evaluation.json").write_text(json.dumps(report,indent=2,allow_nan=False),encoding="utf-8")
    return report
def upload(local,uri):
    from google.cloud import storage
    if not uri.startswith("gs://") or not uri[5:].partition("/")[2]:raise ValueError("dedicated output prefix required")
    bucket,_,prefix=uri[5:].partition("/")
    client=storage.Client()
    for name in ("model.joblib","evaluation.json"):
        blob=client.bucket(bucket).blob(prefix.rstrip("/")+"/"+name)
        blob.upload_from_filename(str(Path(local)/name),if_generation_match=0,timeout=60)
def main():
    p=argparse.ArgumentParser();p.add_argument("--output",default="reports/vertex");p.add_argument("--gcs");a=p.parse_args()
    gcs=a.gcs or os.environ.get("AIP_MODEL_DIR")
    if gcs:
        with tempfile.TemporaryDirectory() as folder:
            report=train(folder);upload(folder,gcs)
    else:report=train(a.output)
    print(json.dumps(report,indent=2))
if __name__=="__main__":main()
