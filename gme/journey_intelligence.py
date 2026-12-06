"""GA4 native aggregate funnel reporting and bounded BigQuery warehouse read."""
import argparse,json,os,re
from .google_data import numeric
from .google_extended import _read
EVENTS=("session_start","view_item","add_to_cart","begin_checkout","purchase")
def funnel():
    prop=numeric(os.environ["GME_GA4_PROPERTY"])
    body={"dateRanges":[{"startDate":"30daysAgo","endDate":"yesterday"}],
        "funnel":{"isOpenFunnel":False,"steps":[{"name":e,"filterExpression":{"funnelEventFilter":{"eventName":e}}} for e in EVENTS]},
        "limit":"50"}
    result=_read("https://analyticsdata.googleapis.com/v1alpha/properties/"+prop+":runFunnelReport",os.environ["GME_GA4_TOKEN"],body)
    table=result.get("funnelTable",{})
    return {"scope":"aggregate closed funnel","dimensions":[x.get("name") for x in table.get("dimensionHeaders",[])],
        "metrics":[x.get("name") for x in table.get("metricHeaders",[])],"rows":table.get("rows",[])[:50],
        "causal":False,"individual_profiles":False}
def warehouse(days=30):
    from google.cloud import bigquery
    if type(days) is not int or not 1<=days<=90:raise ValueError("days bound")
    table=os.environ["GME_BQ_DAILY_TABLE"]
    if not re.fullmatch(r"[a-zA-Z0-9_-]+\.[a-zA-Z0-9_]+\.[a-zA-Z0-9_]+",table):raise ValueError("invalid table")
    query="SELECT event_date, channel, SUM(spend) AS spend, SUM(revenue) AS revenue, SUM(conversions) AS conversions FROM "+chr(96)+table+chr(96)+" WHERE event_date BETWEEN DATE_SUB(CURRENT_DATE(), INTERVAL @days DAY) AND DATE_SUB(CURRENT_DATE(), INTERVAL 1 DAY) AND channel IN ('search','youtube','display','shopping') GROUP BY event_date, channel ORDER BY event_date, channel LIMIT 360"
    cfg=bigquery.QueryJobConfig(maximum_bytes_billed=500_000_000,query_parameters=[bigquery.ScalarQueryParameter("days","INT64",days)])
    job=bigquery.Client().query(query,job_config=cfg)
    try:
        return [{"date":str(r.event_date),"channel":r.channel,"spend":float(r.spend),"revenue":float(r.revenue),"conversions":int(r.conversions)} for r in job.result(timeout=30)]
    except Exception:job.cancel();raise
def main():
    p=argparse.ArgumentParser();p.add_argument("resource",choices=("funnel","warehouse"));p.add_argument("--days",type=int,default=30);p.add_argument("--confirm-authorized-read",action="store_true");a=p.parse_args()
    if not a.confirm_authorized_read:p.error("confirm authorized aggregate read")
    print(json.dumps(funnel() if a.resource=="funnel" else warehouse(a.days),indent=2))
if __name__=="__main__":main()
