"""Native Meridian GeoX study design, no campaign activation."""
import argparse,datetime,json,math
def load(path):
    import pandas as pd
    df=pd.read_csv(path,nrows=100001,dtype={"location":str})
    if list(df.columns)!=["date","location","conversions","spend"] or not 100<=len(df)<=100000:raise ValueError("schema")
    if df.isna().any().any() or not df.location.str.fullmatch(r"[A-Za-z0-9_-]{1,64}").all():raise ValueError("missing data or invalid location")
    df["date"]=pd.to_datetime(df.date,format="%Y-%m-%d",errors="raise")
    if df.duplicated(["date","location"]).any():raise ValueError("duplicate geo date")
    n=df.location.nunique();days=sorted(df.date.unique())
    if not 10<=n<=500 or not 84<=len(days)<=730 or len(df)!=n*len(days):raise ValueError("complete daily panel required")
    if any((pd.Timestamp(b)-pd.Timestamp(a)).days!=1 for a,b in zip(days,days[1:])):raise ValueError("daily cadence")
    for c in ("conversions","spend"):
        df[c]=pd.to_numeric(df[c],errors="raise")
        if not df[c].map(math.isfinite).all() or (df[c]<0).any() or df[c].sum()<=0:raise ValueError("invalid numeric data")
    return df
def design(df,budget,duration=28):
    import meridian_geox as geox
    if type(budget) not in (int,float) or not math.isfinite(budget) or not 0<budget<=1 or type(duration) is not int or not 7<=duration<=56:raise ValueError("bounds")
    if df.date.nunique()<3*duration:raise ValueError("insufficient pretest")
    cfg=geox.DesignConfig(experiment_duration=datetime.timedelta(days=duration),experiment_types=geox.ExperimentType.HEAVY_UP,
        methodology=geox.Methodology.TBR,geo_assignment_rule=geox.GeoAssignmentRule.STRATIFIED_SAMPLING,design_output_count=5)
    return geox.run_design(df,cfg,geox.Constraints(included_control_geos=set(),excluded_geos=set(),excluded_dates=set(),budget_constraint=geox.Budget(budget_pct=budget)))
def analyze(df,design_path,start,end):
    import pandas as pd
    import meridian_geox as geox
    from pathlib import Path
    with Path(design_path).open(encoding="utf-8") as src:
        raw=src.read(20_000_001)
    if len(raw)>20_000_000:raise ValueError("design file too large")
    design=geox.Design.load_from_json(raw)
    start=pd.Timestamp(start);end=pd.Timestamp(end)
    if start>end or start<=df.date.min() or end>df.date.max():raise ValueError("invalid analysis window")
    result=geox.analyze(df,geox.AnalysisConfig(design=design,analysis_start_date=start,analysis_end_date=end,excluded_dates=set()))
    def estimate(v):
        if v is None:return None
        out={}
        for k in ("point_estimate","lower_bound","upper_bound","standard_deviation","p_value"):
            value=float(getattr(v,k))
            out[k]=value if math.isfinite(value) else None
        return out
    return {"cells":{str(k):{"lift":estimate(v.lift),"percent_lift":estimate(v.percent_lift),"icpd":estimate(v.icpd)} for k,v in result.results.items()},
            "review_required":True,"activation":False}
def main():
    from pathlib import Path
    p=argparse.ArgumentParser();sub=p.add_subparsers(dest="command",required=True)
    d=sub.add_parser("design");d.add_argument("csv");d.add_argument("--budget-pct",type=float,required=True)
    d.add_argument("--duration",type=int,default=28);d.add_argument("--out",required=True)
    a=sub.add_parser("analyze");a.add_argument("csv");a.add_argument("design_json");a.add_argument("--start",required=True);a.add_argument("--end",required=True)
    for command in (d,a):command.add_argument("--confirm-authorized-aggregates",action="store_true")
    args=p.parse_args()
    if not args.confirm_authorized_aggregates:p.error("confirm authorized aggregates")
    if args.command=="design":
        result=design(load(args.csv),args.budget_pct,args.duration)
        out=Path(args.out);out.mkdir(mode=0o700,parents=True,exist_ok=False)
        for i,(key,value) in enumerate(result.designs.items()):
            (out/f"candidate-{i+1}.json").write_text(value.export_to_json(),encoding="utf-8")
        result.design_metrics.to_csv(out/"metrics.csv",index=False)
        report={"design_ids":[str(k) for k in result.designs],"activation":False,"review_required":True}
    else:report=analyze(load(args.csv),args.design_json,args.start,args.end)
    print(json.dumps(report,indent=2,allow_nan=False))
if __name__=="__main__":main()
