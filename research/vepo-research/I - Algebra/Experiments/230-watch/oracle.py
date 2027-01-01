from itertools import permutations
from fractions import Fraction
from functools import partial
from localplan import network
from watch import Watch

class Order:
    def __init__(self,items):self.items=items
    def shuffle(self,x):
        if x:x[:]=self.items
calls=cases=0
for n in range(1,6):
    d=[1<<i for i in range(n)]+[(2<<n)-1]
    h=sum(Fraction(1,i+1) for i in range(n))
    orders=list(permutations(range(n)))
    cols=[0]*len(orders)
    for w in orders:
        total=0
        for k,seq in enumerate(orders):
            actor,=network(d,'a'*(n+1),range(n+1),factory=partial(Watch,rng=Order(w))).values()
            for i,j in enumerate(seq):
                assert actor.enabled==set(seq[i:])
                actor.complete(j)
                calls+=1
            assert actor.enabled=={n} and actor.inspected==n
            total+=actor.wakes
            cols[k]+=actor.wakes
            cases+=1
        assert total==len(orders)*h
    assert all(v==h*len(orders) for v in cols)
    print(n,h,cases,calls)
from watch import Watch
from functools import partial
from random import Random
from localplan import network,design
from itertools import product
from copy import deepcopy
cases=states=done=sent=checks=0
def test(d,t):
    global cases
    cases+=1
    n=len(d)
    assert all(not d[i]&~mask for mask in d for i in range(n) if mask>>i&1)
    price,x=design(d,t,range(n))
    seen=set()
    def step(actors,seq,pending,count):
        global states,done,sent,checks
        key=(seq,tuple(sorted(pending)),tuple(tuple(a.veto.values()) for a in actors.values()))
        if key in seen:return
        seen.add(key)
        states+=1
        prefix=sum(1<<i for i in seq)
        more=False
        for j in range(n):
            a=actors[t[j]]
            checks+=1
            assert checks<990000
            ok=not prefix>>j&1 and not d[j]&~(prefix|1<<j)
            assert not a.approved(j) or ok
            if not pending:assert a.approved(j)==ok
            assert a.ready(j)==(a.approved(j) and all(i in seq for i,v in x if v==j))
            if not a.ready(j):continue
            assert ok and all(i in seq for i,v in x if v==j)
            more=True
            b=dict(actors)
            b[t[j]]=deepcopy(a)
            m=tuple(b[t[j]].complete(j).items())
            sent+=len(m)
            step(b,seq+(j,),pending+m+m,count+len(m))
        for i,(ch,mask) in enumerate(pending):
            if pending.index((ch,mask))!=i:continue
            b=dict(actors)
            b[ch[1]]=deepcopy(b[ch[1]])
            b[ch[1]].receive(ch,mask)
            step(b,seq,pending[:i]+pending[i+1:],count)
        if not pending and not more:
            assert len(seq)==n and price==count
            done+=1
    step(network(d,t,range(n),x,partial(Watch,rng=Random(230))),(),(),0)
for n in range(1,4):
    for d in product(*(range(1<<i,2<<i) for i in range(n))):
        if any(d[i]&~mask for mask in d for i in range(n) if mask>>i&1):continue
        for t in product(range(n),repeat=n):
            if all(v<=1+max(t[:j],default=-1) for j,v in enumerate(t)):test(d,t)
test([1,2,5,10],"AABB")
test([1,2,5,10,23],"AACBB")
test([1,2,5,9,23],"AACBB")
print(cases,states,done,sent,checks)
