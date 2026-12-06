"""Startup-bound per-tenant database and credentials."""
import os,json,re
from pathlib import Path
from fastapi import FastAPI
from .api import create_app
from .registry import Registry
def create_tenant_app():
    config=json.loads(os.environ["GME_TENANTS_JSON"]);root=Path(os.environ.get("GME_TENANT_ROOT","/data/tenants")).resolve()
    if not isinstance(config,dict) or not 1<=len(config)<=20:raise ValueError("tenant count")
    root.mkdir(mode=0o700,parents=True,exist_ok=True)
    tokens=set();app=FastAPI(title="Tenant gateway",docs_url=None,redoc_url=None,openapi_url=None)
    for slug,v in config.items():
        if not re.fullmatch(r"[a-z0-9-]{1,32}",slug) or not isinstance(v,dict) or set(v)!={"reader","operator"}:raise ValueError("config")
        r,o=v["reader"],v["operator"]
        if not all(isinstance(t,str) and len(t)>=32 and t.isascii() for t in (r,o)) or r==o or r in tokens or o in tokens:raise ValueError("distinct credentials")
        tokens.update((r,o));path=root/(slug+".db")
        if path.is_symlink():raise ValueError("symlink forbidden")
        app.mount("/tenants/"+slug,create_app(Registry(path),r,o))
    @app.get("/healthz")
    def health():return {"status":"ok"}
    return app
