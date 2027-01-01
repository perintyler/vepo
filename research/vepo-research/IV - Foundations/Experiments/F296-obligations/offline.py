from obligations import Obligations
from random import Random
from itertools import product
from collections import Counter
rng=Random(296)
cases=[]
for _ in range(26):
    n=4
    groups=[tuple(i for i in range(n) if mask>>i&1) for mask in range(1,1<<n)]
    clauses=tuple(tuple(rng.choices(groups,k=rng.randint(1,4))) for c in range(rng.randint(0,4)))
    cases.append((n,clauses,[tuple(i for i in range(n) if m>>i&1) for m in range(16)]))
for n in (2,12,37,128):
    clauses=(tuple((i,) for i in range(n)),)
    full=tuple(range(n))
    cases.append((n,clauses,[full,full[:-1],full[1:],()]))
def length(n,C):return 12*(9*n+sum(7+max(2,len(row)) for row in C))
reserve=sum((len(masks)+1)*(length(n,C)+1) for n,C,masks in cases)
print('reserve',reserve,flush=True)
assert reserve<=750000
yes=no=cost=0
for n,C,masks in cases:
    model=Obligations(n,C)
    L=length(n,C)
    cost+=L+1
    assert sum(model.lengths)==L
    assert len(model.failures)==7*(L//12-len(C)-n)
    assert len(dict(model.failures))==len(model.failures)
    assert set(dict(model.failures)).isdisjoint(set(model.fixed).union(*model.requests))
    def ok(S):
        return all(any(set(S).isdisjoint(g) for g in row) for row in C)
    for selected in masks:
        cost+=1
        res=model.solve(selected)
        if not ok(selected):
            no+=1
            assert res.word is None
            c=set(res.conflict)
            assert c<=set(selected) and not ok(c)
            assert all(ok(c-{i}) for i in c)
        else:
            yes+=1
            cost+=L
            z=res.word
            assert res.conflict is None and model.accepts(selected,z)
            assert all(len(set(z[j:j+14]))==7 for j in range(L-13))
            names='ABCMDFG'
            prefix=Counter()
            actual=set()
            positions={}
            for t,c in enumerate(z):
                prefix[c]+=1
                positions[c,prefix[c]]=t
                actual.add(tuple(prefix[x] for x in names))
            assert set(model.fixed).union(*(model.requests[i] for i in selected))<=actual
            for q,(x,y) in model.failures:
                assert q not in actual
                assert x[1]>q[names.index(x[0])] and y[1]<=q[names.index(y[0])]
                assert 0<positions[y]-positions[x]<=14
            assert not model.accepts(selected,'A'*L)
    if n!=4:print(n,L,yes,no,cost,flush=True)
assert cost<=reserve
