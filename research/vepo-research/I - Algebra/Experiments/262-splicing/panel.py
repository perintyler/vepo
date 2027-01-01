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
for name,group in [(c[0],[r]) for c,r in zip(caps,roots)]+[('all',roots)]:
    f=factor(nodes,group)
    factors=[(a,b,k) for a,b,k in zip(f.cuts,f.cuts[1:],f.sizes) if k>1]
    print(name,f.nodes[f.root][0],f.unconstrained,len(f.states),len(f.nodes)-1,len(f.mandatory),len(f.cuts),max(map(len,f.states.values())),factors,flush=True)
    assert prod(f.sizes)==f.nodes[f.root][0]
from itertools import product
assert prod(f.sizes)<=25000
seen=set()
for choice in product(*map(range,f.sizes)):
    path=f.select(choice)
    assert path not in seen
    seen.add(path)
    times={}
    work=h=0
    for e in arcs(path):
        end=max((times.get(x,0) for x in _bits(m[e])),default=0)+weights[e]
        for x in _bits(m[e]):times[x]=end
        work+=weights[e]
        h=max(h,end)
    assert (work,h) in caps
print('checked',len(seen),flush=True)
