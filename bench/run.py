import json,time
from gme.core import markets,search,gate,Policy
start=time.perf_counter()
p=search(markets(11,100))
elapsed=time.perf_counter()-start
print(json.dumps({"search_seconds":elapsed,"holdout":gate(Policy(),p,markets(22,100))},indent=2))
