"""Explicit test-account campaign status operation; validation default, no budget changes."""
import argparse,os,json
from .google_data import numeric
from .core import digest
def prepare(customer,campaign,status):
    customer=numeric(customer);campaign=numeric(campaign)
    if status not in ("PAUSED","ENABLED"):raise ValueError("status not allowed")
    plan={"customer":customer,"campaign":campaign,"status":status,"test_only":True}
    return {**plan,"approval_digest":digest(plan)}
def execute(plan,*,apply=False,approval=None,client=None):
    expected=prepare(plan["customer"],plan["campaign"],plan["status"])
    if plan!=expected:raise ValueError("invalid plan")
    if expected["customer"]!=numeric(os.environ["GME_ADS_CUSTOMER"]):raise PermissionError("configured test account mismatch")
    if apply and approval!=expected["approval_digest"]:raise PermissionError("explicit exact plan approval required")
    if client is None:
        from google.ads.googleads.client import GoogleAdsClient
        client=GoogleAdsClient.load_from_storage(os.environ["GME_ADS_CONFIG"])
    cid=expected["customer"];service=client.get_service("GoogleAdsService")
    check=list(service.search(customer_id=cid,query="SELECT customer.test_account FROM customer LIMIT 1",timeout=30))
    if len(check)!=1 or not check[0].customer.test_account:raise PermissionError("Google Ads test account required")
    # Verify target exists in this same account; IDs are numeric and validated.
    rows=list(service.search(customer_id=cid,query="SELECT campaign.id, campaign.status FROM campaign WHERE campaign.id = "+expected["campaign"]+" LIMIT 1",timeout=30))
    if len(rows)!=1:raise ValueError("campaign not found")
    svc=client.get_service("CampaignService");op=client.get_type("CampaignOperation")
    op.update.resource_name=svc.campaign_path(cid,expected["campaign"])
    op.update.status=getattr(client.enums.CampaignStatusEnum,expected["status"])
    op.update_mask.paths.append("status")
    req=client.get_type("MutateCampaignsRequest")
    req.customer_id=cid;req.operations.append(op);req.validate_only=True
    svc.mutate_campaigns(request=req,timeout=30)
    if apply:
        # Status assignment is naturally idempotent; no retries of ambiguous results.
        req.validate_only=False
        response=svc.mutate_campaigns(request=req,timeout=30)
        return {"test_only":True,"applied":True,"resource_names":[r.resource_name for r in response.results]}
    return {"test_only":True,"applied":False,"validated":True,"plan":expected}
def create_paused(name,budget_micros,*,apply=False,approval=None,client=None):
    """Atomically create a paused nonpolitical Search campaign and dedicated test budget."""
    import re
    if not re.fullmatch(r"GME-test-[A-Za-z0-9_-]{1,60}",name):raise ValueError("use unique GME-test- name")
    if type(budget_micros) is not int or not 1000000<=budget_micros<=10000000:raise ValueError("test daily budget 1..10 account currency units")
    cid=numeric(os.environ["GME_ADS_CUSTOMER"])
    plan={"customer":cid,"name":name,"budget_micros":budget_micros,"status":"PAUSED","test_only":True,"nonpolitical":True}
    key=digest(plan)
    if (apply or approval is not None) and approval!=key:raise PermissionError("exact plan approval required")
    if not apply and approval is None:return {**plan,"approval_digest":key}
    if client is None:
        from google.ads.googleads.client import GoogleAdsClient
        client=GoogleAdsClient.load_from_storage(os.environ["GME_ADS_CONFIG"])
    svc=client.get_service("GoogleAdsService")
    check=list(svc.search(customer_id=cid,query="SELECT customer.test_account FROM customer LIMIT 1",timeout=30))
    if len(check)!=1 or not check[0].customer.test_account:raise PermissionError("test account required")
    existing=list(svc.search(customer_id=cid,query="SELECT campaign.id FROM campaign WHERE campaign.name = '"+name+"' LIMIT 1",timeout=30))
    if existing:raise ValueError("name already exists; reconcile in test account")
    budget_op=client.get_type("MutateOperation");b=budget_op.campaign_budget_operation.create
    b.resource_name=client.get_service("CampaignBudgetService").campaign_budget_path(cid,-1)
    b.name=name+"-budget";b.amount_micros=budget_micros;b.explicitly_shared=False
    b.delivery_method=client.enums.BudgetDeliveryMethodEnum.STANDARD
    campaign_op=client.get_type("MutateOperation");c=campaign_op.campaign_operation.create
    c.name=name;c.campaign_budget=b.resource_name;c.status=client.enums.CampaignStatusEnum.PAUSED
    c.advertising_channel_type=client.enums.AdvertisingChannelTypeEnum.SEARCH
    c.manual_cpc.enhanced_cpc_enabled=False
    c.contains_eu_political_advertising=client.enums.EuPoliticalAdvertisingStatusEnum.DOES_NOT_CONTAIN_EU_POLITICAL_ADVERTISING
    c.network_settings.target_google_search=True;c.network_settings.target_search_network=False
    c.network_settings.target_content_network=False
    req=client.get_type("MutateGoogleAdsRequest")
    req.customer_id=cid;req.mutate_operations.extend([budget_op,campaign_op]);req.partial_failure=False;req.validate_only=True
    svc.mutate(request=req,timeout=30)
    if not apply:return {"validated":True,"applied":False,"test_only":True}
    req.validate_only=False
    response=svc.mutate(request=req,timeout=30)
    return {"test_only":True,"applied":True,"campaign_paused":True,"operation_results":len(response.mutate_operation_responses)}
def main():
    p=argparse.ArgumentParser();p.add_argument("campaign");p.add_argument("status",choices=("PAUSED","ENABLED"));p.add_argument("--validate",action="store_true")
    p.add_argument("--apply-test",action="store_true");p.add_argument("--approval");a=p.parse_args()
    plan=prepare(os.environ["GME_ADS_CUSTOMER"],a.campaign,a.status)
    if a.apply_test or a.validate:result=execute(plan,apply=a.apply_test,approval=a.approval)
    else:result=plan
    print(json.dumps(result,indent=2))
if __name__=="__main__":main()
