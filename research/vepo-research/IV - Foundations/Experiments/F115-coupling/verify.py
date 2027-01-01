from functools import cache
from itertools import product
from math import prod
from random import Random
rng=Random(115)
used=0
def charge(n=1):
    global used
    assert used+n<=120000
    used+=n
def test(w,m):
    def join(a,b):
        return sum(x*y*min(u,v) for x,u in zip(a,w) for y,v in zip(b,w))
    @cache
    def best(counts):
        if sum(counts)==1:
            return 1,counts.index(1)
        ans=None
        for a in product(*(range(t+1) for t in counts)):
            b=tuple(y-x for x,y in zip(a,counts))
            if a>b or not any(a): continue
            charge()
            x,f=best(a)
            y,g=best(b)
            c=x*y*join(a,b)
            if ans is None or c<ans[0]:ans=c,(f,g)
        return ans
    def interleave(t):
        if len(t)==1:return 1
        l,r=t[::2],t[1::2]
        a=tuple(l.count(i) for i in range(len(w)))
        b=tuple(r.count(i) for i in range(len(w)))
        charge()
        return interleave(l)*interleave(r)*join(a,b)
    marks=[i for i,x in enumerate(m) for _ in range(x)]
    v=interleave(marks)
    c,tree=best(tuple(m))
    assert c<=v
    if c<v:print('counterexample',w,m,v,c,tree)
    return c<v
for n in [4,8,16,32]:
    for i in range(1,n):
        if test([1,100],(i,n-i)): break
    print('binary finished',n,used)
    if n==16:break
for _ in range(14):
    w=sorted(rng.sample(range(1,101),8))
    if test(w,(1,)*8): break
print('charged',used)
