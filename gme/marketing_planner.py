"""Typed Gemini marketing plan: bounded strategies, no execution or arbitrary tool calls."""
import argparse,json,os
from .registry import Registry
from .core import Policy,plan,markets,evaluate,gate
from .gemini import Gemini
def propose(reg,gemini):
    baseline=reg.active();data=markets(581,60)
    candidate=gemini.propose(baseline,evaluate(baseline,data)[0])
    return {"synthetic":True,"baseline":baseline.id,"proposed_plan":plan(candidate),
        "evaluation":gate(baseline,candidate,markets(932,60)),"approved":False,"activation":False}
def main():
    p=argparse.ArgumentParser();p.add_argument("--db",default="gme.db");p.add_argument("--confirm-network",action="store_true");a=p.parse_args()
    if not a.confirm_network:p.error("confirm Gemini call")
    print(json.dumps(propose(Registry(a.db),Gemini()),indent=2))
if __name__=="__main__":main()
