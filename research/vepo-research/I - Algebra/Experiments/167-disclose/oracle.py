from collections import Counter
from itertools import product
from disclose import *
from tiers import model
from locality import solve
from test_tiers import instance
for q in range(1,5):
    summaries=set();prices={};checks=0
    for bits in product(range(2),repeat=9):
        arcs={divmod(i,3):w for i,w in enumerate(bits) if w}
        s=summarize(3,q,arcs)
        answers=[]
        for h in product(range(q+1),repeat=3):
            z=sum(2-int(h[i]>h[j])+int(h[i]==0 and h[j]==q) for i,j in arcs)
            assert s.cost(h)==z
            answers.append(z)
            checks+=1
        key=tuple(answers)
        assert prices.setdefault(key,s)==s
        summaries.add(s)
        assert decode(3,q,[s.cost(h) for h in probes(3,q)])==s
    print(q,len(summaries),len(prices),checks,flush=True)
    if q>3:continue
    n=3;r=n+q+1
    arcs=Counter({(0,1):2,(1,2):1,(2,0):1,(1,1):1})
    answers=[]
    for h in probes(n,q):
        extra,base=pin(h,q,5)
        combined=arcs+Counter(extra)
        z,t=model(range(r),combined,q+1)
        assert tuple(t[:n])==h
        answers.append(z-base)
    assert decode(n,q,answers)==summarize(n,q,arcs)
    print('pinned',q,answers,flush=True)
    arc1=Counter({(0,1):1,(1,0):1});arc2=Counter({(0,0):2})
    if q==1:arc2=Counter({(0,1):2})
    if q==3:
        arc1=Counter({(0,1):1,(1,2):1,(2,0):1})
        arc2=Counter({(b,a):w for (a,b),w in arc1.items()})
    context=separate(summarize(n,q,arc1),summarize(n,q,arc2))
    before=[];after=[]
    for a in (arc1,arc2):
        for size,add,where in [(n,{},before),(r,context,after)]:
            p=instance(size,list((a+Counter(add)).elements())+[(i,i) for i in range(size)]*2)
            u=solve(p,4+3*q)
            assert u.exact
            where.append(u.lower)
    assert after[0]!=after[1]
    print('separate',before,after,flush=True)
