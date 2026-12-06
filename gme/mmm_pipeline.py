"""Aggregate geo-week panel validation and native Meridian fit/diagnostic artifacts."""
import argparse,json,math
from pathlib import Path
from .core import CHANNELS
from .mmm import fit
COLS=["geo","time","revenue","population","control"]+[f"{c}_{k}" for c in CHANNELS for k in ("media","spend")]
def load(path):
    import pandas as pd
    df=pd.read_csv(path,nrows=26001,dtype={"geo":str,"time":str})
    if list(df.columns)!=COLS or not 52<=len(df)<=26000:raise ValueError("schema or row count")
    if df.isna().any().any() or df.duplicated(["geo","time"]).any():raise ValueError("missing or duplicate geo-week")
    if not df.geo.str.fullmatch(r"[A-Za-z0-9_-]{1,64}").all():raise ValueError("geo labels")
    dates=sorted(pd.to_datetime(df.time,format="%Y-%m-%d",errors="raise").unique())
    if not 1<=df.geo.nunique()<=100 or not 52<=len(dates)<=260 or df.geo.nunique()*len(dates)!=len(df):raise ValueError("complete panel required")
    if any((pd.Timestamp(b)-pd.Timestamp(a)).days!=7 for a,b in zip(dates,dates[1:])):raise ValueError("weekly cadence")
    for col in COLS[2:]:
        df[col]=pd.to_numeric(df[col],errors="raise")
        if not df[col].map(math.isfinite).all() or (df[col]<0).any():raise ValueError("invalid numeric value")
    if (df.population<=0).any() or (df.groupby("geo").population.nunique()!=1).any():raise ValueError("stable population")
    if df.revenue.sum()<=0 or any(df[c+"_"+k].sum()<=0 for c in CHANNELS for k in ("media","spend")):raise ValueError("positive totals")
    return df.sort_values(["geo","time"]).reset_index(drop=True)
def build(df):
    from meridian.data.data_frame_input_data_builder import DataFrameInputDataBuilder
    return (DataFrameInputDataBuilder(kpi_type="revenue",default_kpi_column="revenue")
        .with_kpi(df).with_population(df).with_controls(df,control_cols=["control"])
        .with_media(df,media_cols=[c+"_media" for c in CHANNELS],media_spend_cols=[c+"_spend" for c in CHANNELS],media_channels=list(CHANNELS)).build())
def diagnostics(mmm):
    import arviz as az
    import numpy as np
    posterior=mmm.inference_data.posterior
    if posterior.sizes.get("chain",0)<2:raise ValueError("two chains required")
    rhat=az.rhat(posterior,method="rank")
    values=np.concatenate([np.asarray(v).ravel() for v in rhat.data_vars.values()])
    finite=values[np.isfinite(values)]
    max_rhat=float(finite.max()) if finite.size else None
    return {"max_rhat":max_rhat,"undefined_count":int(values.size-finite.size),
        "rhat_gate":bool(values.size and finite.size==values.size and max_rhat<=1.01),"independent_review_required":True}
def run(path,out):
    from meridian.schema.serde import meridian_serde
    df=load(path);out=Path(out);out.mkdir(mode=0o700,parents=True,exist_ok=False)
    mmm=fit(build(df),chains=4,adapt=500,burn=500,keep=500)
    report=diagnostics(mmm)
    meridian_serde.save_meridian(mmm,str(out/"model.binpb"))
    (out/"diagnostics.json").write_text(json.dumps(report,indent=2,allow_nan=False),encoding="utf-8")
    return report
def optimize_reviewed(mmm,output_dir,*,confirm_independent_review=False):
    from meridian.analysis import optimizer
    if not confirm_independent_review or not diagnostics(mmm)["rhat_gate"]:raise ValueError("independent review and convergence required")
    result=optimizer.BudgetOptimizer(mmm).optimize()
    result.output_optimization_summary("optimization.html",str(output_dir))
    return result
def main():
    p=argparse.ArgumentParser();p.add_argument("csv");p.add_argument("out");p.add_argument("--confirm-authorized-aggregates",action="store_true");a=p.parse_args()
    if not a.confirm_authorized_aggregates:p.error("confirm authorized aggregates")
    print(json.dumps(run(a.csv,a.out),indent=2))
if __name__=="__main__":main()
