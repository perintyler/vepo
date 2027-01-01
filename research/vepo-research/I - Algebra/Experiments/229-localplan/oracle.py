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
    step(network(d,t,range(n),x),(),(),0)
for n in range(1,4):
    for d in product(*(range(1<<i,2<<i) for i in range(n))):
        if any(d[i]&~mask for mask in d for i in range(n) if mask>>i&1):continue
        for t in product(range(n),repeat=n):
            if all(v<=1+max(t[:j],default=-1) for j,v in enumerate(t)):test(d,t)
test([1,2,5,10],"AABB")
test([1,2,5,10,23],"AACBB")
test([1,2,5,9,23],"AACBB")
print(cases,states,done,sent,checks)
