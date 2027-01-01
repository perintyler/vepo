from trial_parts import *
from itertools import product
def screen(A,s):
    n=len(A)
    live=[0]*n;classes=[set() for i in A];known=[set() for i in A]
    cost=files=spent=visits=0
    def ask(g,i,q):
        nonlocal cost,files,visits
        visits+=1
        assert visits<=9*n and q and set(q)<=set(E[i])
        if not A[g]>>i&1:return False
        live[g]|=1<<i
        known[g].update(E[i]);classes[g].update(q)
        files+=len(q);cost+=sum(W[x] for x in q)-(len(q)-1)*D[i]
        return True
    for j in (2,4):
        for g in range(n):
            middle=E[j][1]
            a=ask(g,j,[middle])
            accept=spent<s and a
            b=ask(g,j+1,[middle] if accept or not a else [2])
            if accept and b:spent+=1
    for g in range(n):
        for i in [0,1]:ask(g,i,[x for x in E[i] if x not in classes[g]])
        for x in sorted(known[g]-classes[g]):
            ask(g,next(i for i in range(6) if live[g]>>i&1 and x in E[i]),[x])
        assert classes[g]==known[g]
    assert tuple(live)==tuple(A)
    assert files<=sum(z.bit_count()+seen[z][0] for z in A)+s
    return cost,files,visits
def goal(A,s):
    return sum(seen[L][1] for L in A)-sum(sorted((x for L in A for x in seen[L][2]),reverse=True)[:s])
support=[3|(l<<2)|(r<<4) for l in (1,2,3) for r in (1,2,3) if l!=3 or r!=3]
cnt=Counter()
for s in range(3):
    for A in product(range(64),repeat=2):
        v,f,n=screen(A,s)
        cnt['all']+=1;cnt['visits']+=n;cnt['revisit']+=n>12
        if all(z in support for z in A):
            assert v==goal(A,s) and n==12
for A in product(support,repeat=4):
    for s in range(5):
        v,f,n=screen(A,s)
        assert v==goal(A,s) and n==24
        cnt['support']+=1;cnt['visits']+=n
print(cnt)

