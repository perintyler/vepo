from split import optimize_linked
from two_regions import optimize_two
from once import _emit
from itertools import product
from collections import Counter
from random import Random
C=Counter()
def check(a,b,c,d,h,e,w):
    p=[(0,a,b),(1,c,d)]
    full=Counter()
    r=optimize_linked(p,h,extra=e,token_cost=w.get,work=full)
    q=optimize_two(*p,h,extra=e,token_cost=w.get,work=C)
    assert all(_emit(p,s)==_emit(q,s) for s in [(),(0,),(1,),(0,1)])
    z=sum(h+e*(len(g)==3)+sum(w[t] for v in (g if len(g)==1 else g[1:]) for t in v) for g in q)
    assert z==full['cost'],(p,q,r,h,e,w,z,full)
    C.update(cases=1,repeated=sum(len(g)==3 for g in q)>2)
words=[''.join(w) for n in range(3) for w in product('ab',repeat=n)]
for row in product(words,repeat=4):
    check(*row,1,0,dict(a=2,b=3))
print(C)
rng=Random(782)
for _ in range(2000):
    ws=[''.join(rng.choices('abc',k=rng.randint(0,9))) for _ in range(4)]
    check(*ws,rng.randint(1,4),rng.randint(0,3),dict(a=1,b=3,c=7))
print(C)
