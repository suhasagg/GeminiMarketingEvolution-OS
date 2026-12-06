"""Optional Google GenAI SDK, structured bounded proposals, no tools."""
import json,os,math
from dataclasses import asdict
from .core import Policy
class Gemini:
    def __init__(self):
        from google import genai
        from google.genai import types
        self.types=types
        self.client=genai.Client(http_options=types.HttpOptions(timeout=30000))
        self.model=os.environ["GME_GEMINI_MODEL"]
        self.embedding=os.environ.get("GME_EMBED_MODEL")
    def propose(self,baseline,metrics):
        schema={"type":"object","properties":{"allocation":{"type":"array","items":{"type":"integer"},"minItems":4,"maxItems":4},"creative":{"type":"string","enum":["benefit","education","comparison"]}},"required":["allocation","creative"]}
        evidence={k:metrics[k] for k in ("iroas","net_per_geo","n")}
        response=self.client.models.generate_content(model=self.model,contents=json.dumps({"baseline":asdict(baseline),"synthetic_training":evidence}),config=self.types.GenerateContentConfig(system_instruction="Propose one aggregate synthetic allocation. Channel units sum to ten and each is 1..5. No external actions.",response_mime_type="application/json",response_schema=schema,max_output_tokens=512))
        raw=response.text
        if not raw or len(raw)>4000:raise ValueError("invalid response length")
        obj=json.loads(raw)
        if set(obj)!={"allocation","creative"}:raise ValueError("invalid fields")
        return Policy(**obj)
    def embed(self,texts):
        if not self.embedding:raise ValueError("configure embedding model")
        if not 1<=len(texts)<=51 or any(not 1<=len(t)<=1200 for t in texts):raise ValueError("embedding bounds")
        result=self.client.models.embed_content(model=self.embedding,contents=texts)
        vectors=[list(x.values) for x in result.embeddings]
        if len(vectors)!=len(texts) or not vectors or not 1<=len(vectors[0])<=4096 or any(len(v)!=len(vectors[0]) or any(not math.isfinite(x) for x in v) for v in vectors):raise ValueError("invalid embeddings")
        return vectors
