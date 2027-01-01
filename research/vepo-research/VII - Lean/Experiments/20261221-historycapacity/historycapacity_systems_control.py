"""Check universal budget implication with independent finite assignments."""
from itertools import product
from historyobligations_graph_control import models,forced


def profile(case):
    n,g,starts=case
    z=forced(n,g)
    if any(k is None and h for s,k,h,t in g) or any(z[s] for s in starts):
        return None
    return z


def transfers(a,b):
    return a is None or (b is not None and all(not row or any(row<=s for s in a) for row in b))


def cases():
    yield 0,[],[]
    yield 1,[(0,None,True,0)],[]
    yield 1,[(0,1,True,0)],[0]
    for a,b in product(range(4),repeat=2):
        yield 2,[(s,k,True,s) for s,mask in enumerate((a,b)) for k in range(2)
                 if mask&(1<<k)],[]


def accepted(cap):
    return [next(models(*g,cap),None) is not None for g in cases()]


def run(where,build=False):
    ps=list(map(profile,cases()))
    signatures=[[] for _ in ps]
    for slots,size,w in product(range(3),range(3),product(range(2),repeat=2)):
        for row,bit in zip(signatures,accepted((slots,size,w)),strict=True):
            row.append(bit)
    for i,j in product(range(len(ps)),repeat=2):
        assert transfers(ps[i],ps[j])==all(not a or b for a,b in zip(signatures[i],signatures[j],strict=True))
    print(len(ps)**2,"directed comparisons using direct assignments")
