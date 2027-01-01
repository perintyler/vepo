from source import *
from guards import apply,compose,Plan
from git_replay import Index
from ancestral import first_path,arcs
from conditional import frontier
from depthroute import frontier as unit
from progress import _bits
assert all(all(key not in paths for key in prefixes(p)) for p in paths)
idx={x:i for i,x in enumerate(sorted(paths))}
m={e:sum(1<<idx[p] for p,x,y in edits) for e,edits in scripts.items()}
def cost(p,x,y):
    depth=p.count(b'/')+1
    return 2+(depth if y is None else 0) if x else 1+2*depth
weights={e:sum(cost(*x) for x in edits) for e,edits in scripts.items()}
fp=first_path(base)
key=0
for e in arcs(fp):key|=m[e]
import json
print(json.dumps({"jobs":[[[i,weights[i,j],[p.decode() for p,x,y in scripts[i,j]]] for i in row] for j,row in enumerate(base)],"target":[p.decode() for p in sorted(paths) if key>>idx[p]&1]},separators=(',',':')))
