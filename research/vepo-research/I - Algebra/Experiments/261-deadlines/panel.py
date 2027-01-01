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
prior=None
for name,labels in [('grown',grown),('real',m)]:
    try:
        nodes,roots,stats=compile_caps(base,labels,weights,caps+holes)
        print(name,stats,flush=True)
        assert all(not x for x in roots[len(caps):])
        print("empty",len(holes),flush=True)
        rows=[frequency(nodes,r) for r in roots[:len(caps)]]
        print("total",sum(n for n,_ in rows),flush=True)
        if prior is not None:assert rows==prior
        prior=rows
        for pair,(n,freq) in zip(caps,rows):
            assert n and sum(weights[e]*v for e,v in freq.items())==n*pair[0]
            print(pair,n,len(freq),sum(v==n for v in freq.values()),sum(freq.values()),flush=True)
        print("common",len(set.intersection(*[{e for e,v in f.items() if v==n} for n,f in rows])),flush=True)
    except OverflowError as err:print(name,'capped',err,flush=True)
