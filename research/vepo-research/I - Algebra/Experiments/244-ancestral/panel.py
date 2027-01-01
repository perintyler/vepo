from source import *
from guards import apply,compose,Plan
from ancestral import *
from handoff import Problem
from consider import generators
from progress import _bits
from flexible import layers
from triangular import price
assert all(all(key not in paths for key in prefixes(p)) for p in paths)
idx={x:i for i,x in enumerate(sorted(paths))}
final=sum(1<<idx[p] for p in target)
touched={e:sum(1<<idx[p] for p,x,y in edits) for e,edits in scripts.items()}
cost={e:len(edits) for e,edits in scripts.items()}
tables,calls,states=catalog(base,touched,cost,final)
fp=first_path(base)
key=0
for e in arcs(fp):key|=touched[e]&~final
print(TIP,len(base),len(scripts),len(paths),len(target),sum(cost.values()))
print("classes",len(tables),sum(z.count for z in tables.values()),calls,states)
print("first",len(fp),sum(cost[e] for e in arcs(fp)),key.bit_count(),tables[key].cost)
def fold(seq):
    result=Plan()
    for j in seq:
        result=compose(result,j)
        assert result is not None
    return result
reference=fold(job(i,j) for i,j in arcs(fp))
for i,(mask,r) in enumerate(sorted(tables.items(), key=lambda t:(t[0]!=key,t[0]))):
    print('route',i,mask.bit_count(),r.count,r.cost,len(r.path),flush=True)
    if i>=12:continue
    jobs=[job(*e) for e in arcs(r.path)]
    z=fold(jobs)
    assert apply(z,{})==target and (z==reference)==(mask==key)
    assert sum(1<<idx[p] for p in z.roots)==mask|final
    if mask!=key:
        p=next(p for p in idx if (mask^key)>>idx[p]&1)
        tree={p:next(iter(target.values()))}
        assert (apply(z,tree) is None)!=(apply(reference,tree) is None)
    last={}
    edges=set()
    for j,e in enumerate(arcs(r.path)):
        for b in _bits(touched[e]):
            if b in last:edges.add((last[b],j))
            last[b]=j
    k=len(jobs)//2
    prob=Problem(len(jobs),list(range(k)),sorted(edges))
    bundle=prob.compile()
    prog=prob.check(bundle)
    rebuilt=fold(jobs[j] for w in layers(prog.order,()) for j in _bits(w))
    assert rebuilt==z
    print("handoff",i,prob.height,price(prob.base,prob.first).worst,prog.lower,prog.upper,len(bundle['extra']),flush=True)
    if mask==key:print("representative",r.path)
