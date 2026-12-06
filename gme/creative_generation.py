"""Explicitly authorized Gemini image and Veo video generation, with bounded iteration."""
import argparse,json,os,time,hashlib
from pathlib import Path
from .multimodal import assess
def _prompt(text):
    if not isinstance(text,str) or not 1<=len(text)<=1800:raise ValueError("creative brief length")
    return "Create an original advertising concept based on this approved brief. Do not use unauthorized likenesses or brands, deceptive claims, or personal targeting. Brief: "+text
def generate(kind,brief,out,client=None):
    from google import genai
    from google.genai import types
    if kind not in ("image","video"):raise ValueError("kind")
    out=Path(out);out.mkdir(mode=0o700,parents=True,exist_ok=False)
    prompt=_prompt(brief)
    if kind=="image":
        import base64
        if client is None:client=genai.Client(http_options=types.HttpOptions(timeout=60000))
        # Current Nano Banana interactions path, configurable entitled model.
        response=client.interactions.create(model=os.environ.get("GME_IMAGE_MODEL","gemini-nano-banana-2.1"),input=prompt)
        image=response.output_image
        if not image or not image.data:raise RuntimeError("no generated image")
        if len(image.data)>11_000_000:raise ValueError("image size")
        data=base64.b64decode(image.data,validate=True)
        if not data or len(data)>8_000_000:raise ValueError("image size")
        if data.startswith(b"\x89PNG\r\n\x1a\n"):name="creative.png"
        elif data.startswith(b"\xff\xd8\xff"):name="creative.jpg"
        elif data.startswith(b"RIFF") and data[8:12]==b"WEBP":name="creative.webp"
        else:raise ValueError("unsupported image encoding")
        path=out/name;path.write_bytes(data)
    else:
        from google.cloud import storage
        import uuid
        # Veo Developer API preview retired; use a GA Cloud model.
        if client is None:
            client=genai.Client(vertexai=True,project=os.environ["GME_GCP_PROJECT"],location=os.environ["GME_GCP_REGION"],http_options=types.HttpOptions(timeout=60000))
        model=os.environ.get("GME_VEO_MODEL","veo-3.1-generate-001")
        if model not in ("veo-3.1-generate-001","veo-3.1-fast-generate-001"):raise ValueError("configure supported GA Veo model")
        prefix=os.environ["GME_VEO_GCS_PREFIX"].rstrip("/")
        if not prefix.startswith("gs://") or not prefix[5:].partition("/")[2]:raise ValueError("dedicated GCS prefix")
        prefix+="/"+uuid.uuid4().hex+"/"
        op=client.models.generate_videos(model=model,prompt=prompt,config=types.GenerateVideosConfig(number_of_videos=1,output_gcs_uri=prefix))
        deadline=time.monotonic()+600
        (out/"operation.json").write_text(json.dumps({"name":op.name,"gcs_prefix":prefix,"status":"submitted"}))
        while not op.done:
            if time.monotonic()>=deadline:raise TimeoutError("operation pending; inspect saved operation")
            time.sleep(10);op=client.operations.get(op)
        if op.error or not op.response or not op.response.generated_videos:raise RuntimeError("video generation failed")
        uri=op.response.generated_videos[0].video.uri
        if not uri or not uri.startswith(prefix):raise ValueError("unexpected video location")
        bucket,_,key=uri[5:].partition("/")
        blob=storage.Client().bucket(bucket).blob(key);blob.reload(timeout=30)
        if not blob.size or blob.size>100_000_000:raise ValueError("video size")
        path=out/"creative.mp4";blob.download_to_filename(str(path),if_generation_match=blob.generation,timeout=90)
        if path.stat().st_size>8_000_000:
            with path.open("rb") as src:sha=hashlib.file_digest(src,"sha256").hexdigest()
            return {"file":str(path),"sha256":sha,"evaluation":"manual: asset exceeds inline rubric limit","published":False}
    with path.open("rb") as src:sha=hashlib.file_digest(src,"sha256").hexdigest()
    return {"file":str(path),"sha256":sha,"published":False}
def iterate(kind,brief,out,rounds=2):
    if type(rounds) is not int or not 1<=rounds<=2:raise ValueError("one or two rounds")
    root=Path(out);root.mkdir(mode=0o700,parents=True,exist_ok=False);results=[];prompt=brief
    for i in range(rounds):
        asset=generate(kind,prompt,root/f"round-{i+1}")
        if "evaluation" not in asset:
            asset["evaluation"]=assess(asset["file"],brief)
        results.append(asset)
        (root/"manifest.json").write_text(json.dumps(results,indent=2),encoding="utf-8")
        rubric=asset["evaluation"]
        if isinstance(rubric,str):break
        # Fixed feedback summary only; model-generated free text never becomes instructions.
        low=[k for k,v in rubric["rubric"].items() if type(v) is int and v<4]
        prompt=brief+" Improve these rubric dimensions: "+", ".join(low)
    return {"candidates":results,"human_review_required":True,"actual_ad_lift_measured":False,"published":False}
def main():
    p=argparse.ArgumentParser();p.add_argument("kind",choices=("image","video"));p.add_argument("brief");p.add_argument("out")
    p.add_argument("--rounds",type=int,default=1);p.add_argument("--confirm-authorized-generation",action="store_true");a=p.parse_args()
    if not a.confirm_authorized_generation:p.error("confirm rights, provider charges and authorized generation")
    print(json.dumps(iterate(a.kind,a.brief,a.out,a.rounds),indent=2))
if __name__=="__main__":main()
