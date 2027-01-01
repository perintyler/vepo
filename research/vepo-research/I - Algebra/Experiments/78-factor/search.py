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
            if i!=-1 and used>>i&1:continue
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

rng=Random(780)
C=Counter()
W=[''.join(s) for n in range(1,6) for s in product('ab',repeat=n)]
for j in range(6000):
    k=2 if j<4500 else 3
    p=[(i,*rng.sample(W,2)) for i in range(k)]
    h=1
    w=dict(a=rng.choice((1,3,8)),b=rng.choice((1,4,7)))
    c=Counter()
    try:
        q=optimize_linked(p,h,token_cost=w.get,strategy='complement',max_states=10000,work=c)
    except OverflowError:
        C['abstain']+=1
        continue
    C['checked']+=1
    names=[g[0] for g in q if len(g)==3]
    blocks=[x for i,x in enumerate(names) if i==0 or names[i-1]!=x]
    if len(set(blocks))<len(blocks):
        C['cross']+=1
        g=grouped(p,k,h,0,w)
        if g!=c['cost']:
            print('found',j,p,q,w,h,g,c,flush=True)
            break
print(C)
