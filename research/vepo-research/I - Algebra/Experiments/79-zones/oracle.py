from split import optimize_linked
from once import _emit
from collections import Counter
from itertools import product,permutations
from functools import cache
from random import Random

def grouped(p,k,h,e,w):
    cases=list(product(range(2),repeat=k))
    rows=tuple(_emit(p,{i for i,x in enumerate(c) if x}) for c in cases)
    @cache
    def best(rows,last,used):
        if not any(rows):return 0
        score=10**9
        for i in range(-1,k):
            if i!=-1 and i<last[0]:continue
            for bit in range(1+(i!=-1)):
                group=[j for j,x in enumerate(cases) if i==-1 or x[i]==bit]
                g=rows[group[0]]
                if not g or any(not rows[j] or rows[j][0]!=g[0] for j in group):continue
                nxt=tuple(a[1:] if j in group else a for j,a in enumerate(rows))
                prev,fixed=last
                new=used|(1<<prev) if i!=-1 and prev!=-1 and i!=prev else used
                cost=w[g[0]]+(0 if (i==-1 and fixed) or (i==prev and i!=-1 and not fixed) else h+(e if i!=-1 else 0))
                state=(prev,True) if i==-1 else (i,False)
                score=min(score,cost+best(nxt,state,new))
        return score
    return best(rows,(-1,False),0)

from zones import optimize_zones
rng=Random(791)
C=Counter()
def check(p,h,e,w,oracle):
    q=optimize_zones(p,h,extra=e,token_cost=w.get,work=C)
    k=len(p)
    ix=[g[0] for g in q if len(g)==3]
    assert sorted(ix)==ix
    for bits in product(range(2),repeat=k):
        s={i for i,v in enumerate(bits) if v}
        assert _emit(p,s)==_emit(q,s),(s,p,q)
    cost=sum(h+e*(len(g)==3)+sum(w[t] for v in (g if len(g)==1 else g[1:]) for t in v) for g in q)
    C['cases']+=1
    if oracle:
        exact=grouped(p,k,h,e,w)
        assert cost==exact,(cost,exact,p,q,h,e,w)
        C['ordered']+=1
    full=Counter()
    try:
        r=optimize_linked(p,h,extra=e,token_cost=w.get,strategy='complement',max_states=10000,work=full)
    except OverflowError:
        C['abstain']+=1
        return
    C['full']+=1
    C['expanded']+=full['expanded']
    C['cells']+=full['cells']
    if cost!=full['cost']:
        print('gap',p,q,r,cost,full,h,e,w,flush=True)
        C['gap']+=1
        assert cost>full['cost']
for row in product(['','a','b'],repeat=6):
    check([(i,row[2*i],row[2*i+1]) for i in range(3)],1,0,dict(a=2,b=4),True)
print(C,flush=True)
for j in range(4250):
    k=3 if j<3750 else 4
    p=[(i,*[''.join(rng.choices('ab',k=rng.randint(0,4 if j<250 else 7))) for _ in range(2)]) for i in range(k)]
    check(p,rng.randint(1,4),rng.randint(0,3),dict(a=rng.randint(1,9),b=rng.randint(1,9)),j<250)
    if C['gap']:break
print(C)
D=Counter()
q=optimize_zones([(i,((i,0),i,(i,0)),((i,1),i,(i,1))) for i in range(1024)],token_cost=lambda t:5,work=D)
print(len(q),D)
assert len(q)==3072
