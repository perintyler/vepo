from source import *
from guards import apply,compose,Plan
from ancestral import first_path,arcs
from depthroute import frontier
from progress import _bits
from flexible import layers
from consider import insert
assert all(all(key not in paths for key in prefixes(p)) for p in paths)
idx={x:i for i,x in enumerate(sorted(paths))}
w={e:sum(1<<idx[p] for p,x,y in edits) for e,edits in scripts.items()}
fp=first_path(base)
key=0
for e in arcs(fp):key|=w[e]
f,m,t,peak=frontier(base,w,key)
print(TIP,len(f),m,t,peak,flush=True)
def fold(seq):
    result=Plan()
    for j in seq:
        result=compose(result,j)
        assert result is not None
    return result
reference=fold(job(i,j) for i,j in arcs(fp))
for k,z in enumerate(f):
    print(k,z.cost,z.height,len(z.path),flush=True)
    if k>=12:continue
    edges=set()
    prior={}
    for j,e in enumerate(arcs(z.path)):
        for i in _bits(w[e]):
            if i in prior:edges.add((prior[i],j))
            prior[i]=j
    q=insert(tuple(1<<i for i in range(len(z.path))),sorted(edges))
    ls=layers(q,())
    assert len(ls)==z.height
    jobs=[job(*e) for e in arcs(z.path)]
    rebuilt=fold(jobs[i] for x in ls for i in _bits(x))
    assert rebuilt==reference and apply(rebuilt,{})==target
    print("path",k,z.path)
