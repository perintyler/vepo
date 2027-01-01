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
from deadlines import compile_caps,frequency
from synclabel import synthesize
from enrich import compatible,extend
from pathlib import Path
from ast import literal_eval
caps=literal_eval(next(x for x in (Path(__file__).parent.parent/'248-conditional'/'panel.txt').read_text().splitlines() if x.startswith("True 11")).split(") ",1)[1])
may={-1:0}
must={-1:0}
for j,row in enumerate(base):
    must[j],may[j]=(1<<len(idx))-1,0
    for i in row:
        must[j]&=must[i]|m[i,j]
        may[j]|=may[i]|m[i,j]
assert must[j]==may[j]
print(TIP,len(base),len(caps),flush=True)
grown=extend(*compatible(base,m),synthesize(base,m)[0])
ceiling=sum(weights.values())
holes=[(caps[0][0]-1,ceiling)]+[(u-1,h-1) for (_,h),(u,_) in zip(caps,caps[1:])]+[(ceiling,caps[-1][1]-1)]
from splicing import factor
from math import prod
nodes,roots,stats=compile_caps(base,grown,weights,caps)
from modes import partition,packing,prepare,safe
f=prepare(factor(nodes,roots))
bundles=[set(frequency(nodes,r)[1]) for r in roots]
ans,possible,steps=partition(f,bundles)
print("modes",steps,sum(possible),[list(_bits(s)) for s in ans],flush=True)
for s in ans:assert safe(f,set().union(*(bundles[i] for i in _bits(s))))
examples=[]
for r in roots:
    a=factor(nodes,[r])
    for rank in [0,1,2]:
        examples.append(set(arcs(a.select([min(rank,k-1) for k in a.sizes]))))
low,effort=packing(f,examples)
print("lower",low,[i//3 for i in low],effort,flush=True)
print("maximal",[list(_bits(s)) for s,x in enumerate(possible) if x and not any(possible[s|1<<i] for i in range(len(caps)) if not s>>i&1)])
