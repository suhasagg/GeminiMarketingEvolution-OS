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
    if client is None:client=genai.Client(http_options=types.HttpOptions(timeout=60000))
    prompt=_prompt(brief)
    if kind=="image":
        response=client.models.generate_content(model=os.environ["GME_IMAGE_MODEL"],contents=prompt,
            config=types.GenerateContentConfig(response_modalities=["TEXT","IMAGE"]))
        for part in response.parts or []:
            if part.inline_data and part.inline_data.mime_type in ("image/png","image/jpeg","image/webp"):
                data=part.inline_data.data
                if not data or len(data)>8000000:raise ValueError("image size")
                name={"image/png":"creative.png","image/jpeg":"creative.jpg","image/webp":"creative.webp"}[part.inline_data.mime_type]
                path=out/name;path.write_bytes(data);break
        else:raise RuntimeError("no generated image")
    else:
        op=client.models.generate_videos(model=os.environ["GME_VEO_MODEL"],prompt=prompt,config=types.GenerateVideosConfig(number_of_videos=1))
        deadline=time.monotonic()+600
        (out/"operation.json").write_text(json.dumps({"name":op.name,"status":"submitted"}))
        while not op.done:
            if time.monotonic()>=deadline:raise TimeoutError("video operation still pending; inspect saved operation")
            time.sleep(10);op=client.operations.get(op)
        if op.error or not op.response or not op.response.generated_videos:raise RuntimeError("video generation failed")
        video=op.response.generated_videos[0].video
        client.files.download(file=video)
        path=out/"creative.mp4";video.save(str(path))
        if path.stat().st_size>8000000:
            # Keep generated asset; evaluation adapter has a stricter inline input limit.
            return {"file":str(path),"sha256":hashlib.file_digest(path.open("rb"),"sha256").hexdigest(),"evaluation":"manual: asset exceeds inline rubric limit","published":False}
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
