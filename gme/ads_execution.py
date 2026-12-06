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
def main():
    p=argparse.ArgumentParser();p.add_argument("campaign");p.add_argument("status",choices=("PAUSED","ENABLED"));p.add_argument("--validate",action="store_true")
    p.add_argument("--apply-test",action="store_true");p.add_argument("--approval");a=p.parse_args()
    plan=prepare(os.environ["GME_ADS_CUSTOMER"],a.campaign,a.status)
    if a.apply_test or a.validate:result=execute(plan,apply=a.apply_test,approval=a.approval)
    else:result=plan
    print(json.dumps(result,indent=2))
if __name__=="__main__":main()
