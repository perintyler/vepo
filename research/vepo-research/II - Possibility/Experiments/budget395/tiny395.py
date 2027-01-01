from budget395 import *
from random import Random
w=Counter({1:1,2:2,3:1,4:1})
G=[{1,2},{2,3}]
cost,occupied=pack(G,w)
assert cost==1 and not any(all({i}&g for g in G)for i in occupied if w[i]==1)
r=Random(395);n=0
for j in range(100):
    w=Counter({i:r.randint(1,4)for i in range(8)})
    G=[set(r.sample(range(8),r.randint(1,4)))for _ in range(j%8)]
    c,U=pack(G,w)
    for m in range(256):
        S={i for i in w if m>>i&1}
        if all(S&g for g in G):
            n+=1;pay=sum(w[i]for i in S)
            assert pay>=c and (pay>c or S<=U)
print("checked",n)
for W,k in [(1,1),(2,2)]:
    V=[1,2,3,4];H=[frozenset([1,2,3])]
    R=[(-1,2,4),(-2,3,4),(-3,1,4)]
    for t in [k,k-1]:
        result,_=run(V,R,H,{1:1,2:1,3:1,4:W},set(),set([1,2,3]),t,True,3)
        assert result==('sat' if t==k else 'unsat')
