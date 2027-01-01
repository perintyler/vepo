from divide import *
from guards import *
from itertools import product,combinations
from collections import Counter
from random import Random
from realize import realize
K=Leaf(7,b'a')
P=Guard.PRESENT
def universe():
    R=(b'a',b'b')
    for n in range(3):
        for names in combinations(R,n):
            for tests in product([None,K,P,Guard.ANY],repeat=n):
                ins=tuple((p,v) for p,v in zip(names,tests) if v)
                vars=[Original(p) for p,v in ins if v is P]
                for terms in product([None,K]+vars,repeat=n):
                    if all(terms.count(v)<=1 for v in vars):
                        yield Plan(names,ins,tuple((p,v) for p,v in zip(names,terms) if v))
U=list(universe())
assert len(U)==len(set(U))
V=set(U)
from uniform import solve
from itertools import combinations_with_replacement
A=Leaf(7,b'b')
V=[Plan(),Plan((b'a',),((b'a',P),),((b'a',Original(b'a')),))]
for v,w in product([P,K,A,Guard.ANY,None],[None,K,A]):
    V.append(Plan((b'a',),((b'a',v),) if v else (),((b'a',w),) if w else ()))
c=Counter()
rng=Random(171)
for rows in (V,U):
    sol={}
    for p,x in product(rows,repeat=2):
        t=compose(p,x)
        if t is not None:
            assert t in rows
            sol.setdefault((p,t),set()).add(x)
    cases=list(sol)
    pairs=(combinations_with_replacement(cases,2) if rows is V else
           (rng.sample(cases,2) for _ in range(6000)))
    for a,b in pairs:
        w=solve([a,b])
        assert bool(w)==bool(sol[a]&sol[b]),(a,b,w,sol[a]&sol[b])
        c[len(rows),bool(w)]+=1
    print(c,flush=True)
paths=(b'a',b'a/x',b'a/y',b'b',b'b/z',b'b/z/0')
atoms=([put(p,K,t) for t in [*Guard,K] for p in paths]+[delete(p) for p in paths]+
       [move(p,q) for p in paths for q in paths if p!=q])
for _ in range(3000):
    word=compile_edits(rng.choices(atoms,k=rng.randrange(1,4)))
    if word is None:continue
    cases=[]
    for p in rng.sample(atoms,12):
        t=compose(p,word)
        if t:cases.append((p,t))
    if len(cases)<2:continue
    z=solve(cases[:3])
    assert z and realize(z) is not None,(word,cases)
    c['nested']+=1
print(c,flush=True)
