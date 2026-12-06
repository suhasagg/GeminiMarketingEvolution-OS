"""Single-trust-domain role-authenticated FastAPI service."""
import os
from dataclasses import asdict
from secrets import compare_digest
from threading import BoundedSemaphore
from fastapi import FastAPI,Depends,HTTPException
from fastapi.security import HTTPBearer,HTTPAuthorizationCredentials
from pydantic import BaseModel,Field
from .registry import Registry,Conflict
from .core import plan
from .evidence import Evidence
class Study(BaseModel):
    n:int=Field(60,ge=24,le=500,strict=True)
class Promote(BaseModel):
    expected:str=Field(pattern=r"^[0-9a-f]{64}$")
def create_app(registry=None,reader=None,operator=None):
    reg=registry or Registry(os.environ.get("GME_DB","gme.db"))
    reader=reader or os.environ.get("GME_READ_TOKEN","");operator=operator or os.environ.get("GME_OPERATOR_TOKEN","")
    if min(len(reader),len(operator))<32 or reader==operator or not reader.isascii() or not operator.isascii():raise RuntimeError("distinct ASCII tokens >=32 characters required")
    app=FastAPI(title="GeminiMarketingEvolution OS");bearer=HTTPBearer(auto_error=False);slots=BoundedSemaphore(1)
    def role(c:HTTPAuthorizationCredentials|None=Depends(bearer)):
        token=c.credentials if c else ""
        if token.isascii() and compare_digest(token,operator):return "operator"
        if token.isascii() and compare_digest(token,reader):return "reader"
        raise HTTPException(401,"unauthorized")
    def admin(r=Depends(role)):
        if r!="operator":raise HTTPException(403,"operator required")
    def call(fn,*args):
        try:return fn(*args)
        except Conflict as e:raise HTTPException(409,str(e))
        except KeyError:raise HTTPException(404,"not found")
        except ValueError as e:raise HTTPException(422,str(e))
    @app.get("/healthz")
    def health():return {"status":"ok"}
    @app.get("/v1/active",dependencies=[Depends(role)])
    def active():
        p=reg.active();return {"policy":asdict(p),"plan":plan(p)}
    @app.get("/v1/history",dependencies=[Depends(role)])
    def history():return reg.history()
    @app.get("/v1/studies/{eid}",dependencies=[Depends(role)])
    def get(eid:str):return call(reg.get,eid)
    @app.post("/v1/studies",dependencies=[Depends(admin)])
    def experiment(body:Study):
        if not slots.acquire(False):raise HTTPException(429,"study in progress")
        try:return call(reg.experiment,body.n)
        finally:slots.release()
    @app.post("/v1/studies/{eid}/promote",dependencies=[Depends(admin)])
    def promote(eid:str,body:Promote):return call(reg.promote,eid,body.expected)
    @app.post("/v1/studies/{eid}/rollback",dependencies=[Depends(admin)])
    def rollback(eid:str):return call(reg.rollback,eid)
    @app.get("/v1/evidence",dependencies=[Depends(role)])
    def evidence(root:str,question:str):return call(Evidence(reg).retrieve,root,question)
    @app.get("/v1/audit",dependencies=[Depends(admin)])
    def audit():return {"valid":reg.verify()}
    return app
