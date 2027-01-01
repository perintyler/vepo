from itertools import permutations
from permutation import _cuts
ops=0
for p in permutations(range(8)):
    assert ops<50000
    ops+=1
    P=p
    m=(0,)*8
    history=[]
    while C:=_cuts(m):
        M=[max([x]+[c for c in C if c<=i]) for i,x in enumerate(m)]
        hits=[(i,j) for i,j in enumerate(p) if j<M[i]]
        def idx(x):
            return x-sum(j<x for i,j in hits)
        history.append((p,m,C,M,hits))
        m=tuple(idx(x) for i,x in enumerate(M) if p[i]>=x)
        p=tuple(idx(j) for i,j in enumerate(p) if j>=M[i])
    if len(history)>3:
        print(ops,*history,sep='\n')
        break
