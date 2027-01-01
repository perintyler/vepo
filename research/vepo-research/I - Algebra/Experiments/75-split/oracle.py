from itertools import product
from random import Random
from collections import Counter
from functools import cache
from split import optimize_linked

def weight(x):return 1 if x=='a' else 3
def cost(plan,h,e):
    return sum(h+(e if len(g)==3 else 0)+sum(weight(t) for w in (g if len(g)==1 else g[1:]) for t in w) for g in plan)
def outputs(plan):
    return tuple(''.join(''.join(g[0] if len(g)==1 else g[1+x[g[0]]]) for g in plan) for x in masks)
masks=list(product(range(2),repeat=3))
def oracle(Y,h,e):
    @cache
    def solve(rows):
        if not any(rows):return 0
        best=10**6
        def prefixes(i,v):
            group=[w for w,x in zip(rows,masks) if i==3 or x[i]==v]
            for j in range(1,min(map(len,group))+1):
                w=group[0][:j]
                if not all(s.startswith(w) for s in group):break
                yield w
        for w in prefixes(3,0):
            best=min(best,h+sum(map(weight,w))+solve(tuple(z[len(w):] for z in rows)))
        for i in range(3):
            for a,b in product(['',*prefixes(i,0)],['',*prefixes(i,1)]):
                if not a and not b:continue
                trial=tuple(w[len((a,b)[x[i]]):] for w,x in zip(rows,masks))
                best=min(best,h+e+sum(map(weight,a+b))+solve(trial))
        return best
    return solve(Y)

S=[(i,x,y) for i in range(3) for w in 'ab' for x,y in [(w,''),('',w)]]+[(x,) for x in 'ab']
modes=['both','zero','edges','complement']
totals={m:Counter() for m in modes}
def trial(plan,h,e):
    Y=outputs(plan)
    optimum=oracle(Y,h,e)
    for mode in modes:
        C=Counter()
        q=optimize_linked(plan,h,extra=e,token_cost=weight,strategy=mode,work=C)
        assert outputs(q)==Y and cost(q,h,e)==C['cost']==optimum,(plan,q,Y,C,optimum)
        assert C['initial_bound_twice']<=2*optimum
        C['tight']=C['initial_bound_twice']==2*optimum
        C['cases']=1
        totals[mode].update(C)
for d in range(4):
    for p in product(S,repeat=d):
        trial(p,2,1)
rng=Random(750)
for _ in range(300):
    p=[(rng.randrange(3),*rng.choices(['','a','b'],k=2)) for i in range(5)]
    trial(p,rng.randrange(1,8),rng.randrange(8))
for m,c in totals.items():print(m,c)
