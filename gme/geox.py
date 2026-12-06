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
    if type(budget) not in (int,float) or not math.isfinite(budget) or not 0<budget<=1e8 or type(duration) is not int or not 7<=duration<=56:raise ValueError("bounds")
    if df.date.nunique()<3*duration:raise ValueError("insufficient pretest")
    cfg=geox.DesignConfig(experiment_duration=datetime.timedelta(days=duration),experiment_types=geox.ExperimentType.HEAVY_UP,
        methodology=geox.Methodology.TBR,geo_assignment_rule=geox.GeoAssignmentRule.STRATIFIED_SAMPLING,design_output_count=5)
    return geox.run_design(df,cfg,geox.Constraints(budget_constraint=geox.Budget(budget=budget)))
def main():
    p=argparse.ArgumentParser();p.add_argument("csv");p.add_argument("--budget",type=float,required=True);p.add_argument("--duration",type=int,default=28);p.add_argument("--confirm-authorized-aggregates",action="store_true");a=p.parse_args()
    if not a.confirm_authorized_aggregates:p.error("confirm authorized aggregates")
    result=design(load(a.csv),a.budget,a.duration)
    print(json.dumps({"design_ids":[str(k) for k in result.designs],"activation":False,"review_required":True},indent=2))
if __name__=="__main__":main()
