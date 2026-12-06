"""Typed experience graph; lexical and opt-in semantic neighborhood ranking."""
from collections import defaultdict,deque
import math,re,json
from .core import digest
class Evidence:
    def __init__(self,registry):
        self.nodes={};self.edges=defaultdict(set)
        for row in registry.history():
            e="study:"+row["id"];report=registry.get(row["id"])["report"]
            self.nodes[e]=f"synthetic experiment {row['status']} mean delta {report['mean_delta']:.3f} reasons {report['reasons']}"[:1200]
            for role in ("baseline","candidate"):
                p="policy:"+row[role];self.nodes[p]="policy "+json.dumps(report[role+"_policy"],sort_keys=True)
                self.edges[e].add((role,p));self.edges[p].add(("study",e))
    def retrieve(self,root,question,model=None,limit=10):
        if len(question)>1000 or not question.strip() or type(limit) is not int or not 1<=limit<=20:raise ValueError("retrieval bounds")
        if root not in self.nodes:return []
        queue=deque([(root,0)]);seen={root};rows=[];terms=set(re.findall(r"\w+",question.lower()))
        while queue and len(rows)<50:
            n,d=queue.popleft();t=self.nodes[n]
            rows.append({"id":n,"text":t,"hops":d,"score":len(terms&set(re.findall(r"\w+",t.lower()))),"hash":digest([n,t])})
            if d<3:
                for _,neighbor in sorted(self.edges[n]):
                    if neighbor not in seen:seen.add(neighbor);queue.append((neighbor,d+1))
        if model:
            vectors=model.embed([question]+[r["text"] for r in rows])
            for row,v in zip(rows,vectors[1:]):
                q=vectors[0];den=math.sqrt(sum(x*x for x in q)*sum(x*x for x in v))
                row["score"]=sum(a*b for a,b in zip(q,v))/den if den else 0.
        return sorted(rows,key=lambda x:(-x["score"],x["hops"],x["id"]))[:limit]
