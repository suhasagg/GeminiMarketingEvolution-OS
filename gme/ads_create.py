"""Operator-only CLI for a paused sandbox campaign."""
import argparse,json
from .ads_execution import create_paused
def main():
    p=argparse.ArgumentParser();p.add_argument("name");p.add_argument("budget_micros",type=int);p.add_argument("--validate",action="store_true");p.add_argument("--apply-test",action="store_true");p.add_argument("--approval")
    a=p.parse_args()
    if (a.validate or a.apply_test) and not a.approval:p.error("provide the reviewed plan digest")
    print(json.dumps(create_paused(a.name,a.budget_micros,apply=a.apply_test,approval=a.approval if a.validate or a.apply_test else None),indent=2))
if __name__=="__main__":main()
