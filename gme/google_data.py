"""Fixed, read-only Google Ads test account, GA4 and BigQuery aggregate reads."""
import os,re
def numeric(value):
    if not re.fullmatch(r"[0-9]{1,20}",value):raise ValueError("invalid numeric account id")
    return value
def ads_test():
    from google.ads.googleads.client import GoogleAdsClient
    client=GoogleAdsClient.load_from_storage(os.environ["GME_ADS_CONFIG"])
    cid=numeric(os.environ["GME_ADS_CUSTOMER"])
    service=client.get_service("GoogleAdsService")
    check=list(service.search(customer_id=cid,query="SELECT customer.test_account FROM customer LIMIT 1",timeout=30))
    if len(check)!=1 or not check[0].customer.test_account:raise PermissionError("test account required")
    # Test accounts do not serve ads; metrics can be empty.
    rows=service.search(customer_id=cid,query="SELECT campaign.id, campaign.status FROM campaign LIMIT 50",timeout=30)
    return [{"id":str(r.campaign.id),"status":str(r.campaign.status)} for r in rows]
def ga4():
    from google.analytics.data_v1beta import BetaAnalyticsDataClient
    from google.analytics.data_v1beta.types import RunReportRequest,DateRange,Metric
    prop=numeric(os.environ["GME_GA4_PROPERTY"])
    client=BetaAnalyticsDataClient()
    result=client.run_report(RunReportRequest(property="properties/"+prop,date_ranges=[DateRange(start_date="7daysAgo",end_date="yesterday")],metrics=[Metric(name="sessions"),Metric(name="keyEvents")],limit=1),timeout=30)
    return {"metrics":["sessions","keyEvents"],"rows":[[v.value for v in r.metric_values] for r in result.rows]}
def bigquery_aggregate():
    from google.cloud import bigquery
    table=os.environ["GME_BQ_TABLE"]
    if not re.fullmatch(r"[a-zA-Z0-9_-]+\.[a-zA-Z0-9_]+\.[a-zA-Z0-9_]+",table):raise ValueError("invalid table name")
    client=bigquery.Client()
    # Trusted pre-aggregated table with channel, spend, revenue; no raw GA4 identifiers.
    query="SELECT channel, SUM(spend) AS spend, SUM(revenue) AS revenue FROM "+chr(96)+table+chr(96)+" WHERE channel IN ('search','youtube','display','shopping') GROUP BY channel"
    job=client.query(query,job_config=bigquery.QueryJobConfig(maximum_bytes_billed=100_000_000,use_query_cache=False))
    try:return [{"channel":r.channel,"spend":float(r.spend),"revenue":float(r.revenue)} for r in job.result(timeout=30)]
    except Exception:
        job.cancel();raise
