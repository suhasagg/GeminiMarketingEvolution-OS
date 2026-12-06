"""Explicit Vertex custom job submission and separately reviewed model registration."""
import argparse,os,re,json,hashlib
from .core import digest
def _config():
    from google.cloud import aiplatform
    project=os.environ["GME_GCP_PROJECT"];region=os.environ["GME_GCP_REGION"]
    staging=os.environ["GME_VERTEX_STAGING"]
    if not staging.startswith("gs://"):raise ValueError("staging bucket")
    aiplatform.init(project=project,location=region,staging_bucket=staging)
    return aiplatform
def submit(output,confirmed=False):
    if not confirmed:raise PermissionError("explicit cloud cost approval required")
    image=os.environ["GME_TRAIN_IMAGE"]
    if not re.fullmatch(r"[a-zA-Z0-9._/-]+@sha256:[0-9a-f]{64}",image):raise ValueError("pin training image digest")
    if not output.startswith("gs://") or not output[5:].partition("/")[2]:raise ValueError("dedicated output prefix")
    ai=_config()
    job=ai.CustomJob(display_name="gme-synthetic-training",worker_pool_specs=[{"machine_spec":{"machine_type":"n1-standard-4"},
        "replica_count":1,"container_spec":{"image_uri":image,"args":["--gcs",output]}}])
    job.run(service_account=os.environ["GME_VERTEX_SERVICE_ACCOUNT"],sync=True,timeout=1800)
    return {"job":job.resource_name,"artifacts":output,"deployed":False}
def register(output,approval):
    from google.cloud import storage
    if not output.startswith("gs://") or not output[5:].partition("/")[2]:raise ValueError("artifact prefix")
    bucket,_,prefix=output[5:].partition("/");client=storage.Client()
    b=client.bucket(bucket);p=prefix.rstrip("/")
    report_blob=b.blob(p+"/evaluation.json");report_blob.reload(timeout=20)
    if not report_blob.size or report_blob.size>100_000:raise ValueError("report size")
    report=json.loads(report_blob.download_as_bytes(if_generation_match=report_blob.generation,timeout=30))
    expected=report.pop("report_digest")
    if expected!=digest(report) or approval!=expected or report.get("passed") is not True or report.get("synthetic") is not True:raise PermissionError("review exact passing report")
    model=b.blob(p+"/model.joblib");model.reload(timeout=20)
    if not model.size or model.size>100_000_000:raise ValueError("artifact size")
    data=model.download_as_bytes(if_generation_match=model.generation,timeout=60)
    if hashlib.sha256(data).hexdigest()!=report["model_sha256"]:raise ValueError("artifact mismatch")
    # Operator must use a write-restricted, immutable reviewed artifact prefix.
    image=os.environ["GME_VERTEX_SERVING_IMAGE"]
    if not re.fullmatch(r"[a-zA-Z0-9._/-]+@sha256:[0-9a-f]{64}",image):raise ValueError("pin serving image digest")
    ai=_config()
    resource=ai.Model.upload(display_name="gme-reviewed-synthetic-regressor",artifact_uri=output,serving_container_image_uri=image,sync=True)
    return {"model":resource.resource_name,"deployed":False}
def main():
    p=argparse.ArgumentParser();s=p.add_subparsers(dest="action",required=True)
    t=s.add_parser("train");t.add_argument("output");t.add_argument("--confirm-cloud-cost",action="store_true")
    r=s.add_parser("register");r.add_argument("output");r.add_argument("--approval",required=True)
    a=p.parse_args();print(json.dumps(submit(a.output,a.confirm_cloud_cost) if a.action=="train" else register(a.output,a.approval),indent=2))
if __name__=="__main__":main()
