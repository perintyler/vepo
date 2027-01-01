from itertools import chain
from random import Random
from math import exp
from collections import Counter
events=Counter(reserve=7000)
if not __debug__:raise RuntimeError
def tick(key,n=1):
    if events.total()+n>190000:raise RuntimeError(events)
    events[key]+=n
def sample(m,static,proposals):
    N=1<<m
    ball=[sum(1<<j for j in range(N) if j&i==j and (i^j).bit_count()<=1) for i in range(N)]
    rand=Random(4600+m)
    best=0
    for j in range(proposals):
        tick("proposal")
        if j%2000==0:
            chosen={N-1}
            gain=m-1
        if rand.random()<.5 or len(chosen)==1:
            k=rand.randrange(1,N-1)
            trial=chosen^{k}
        else:
            i=rand.choice(sorted(chosen-{N-1}))
            k=i^(1<<rand.randrange(m)) if rand.random()<.5 else rand.randrange(1,N-1)
            trial=chosen-{i}|{k}
        cover=0
        for a in trial:cover|=ball[a]
        g=cover.bit_count()-2*len(trial)
        if g>=gain or rand.random()<exp((g-gain)/(.71-.68*(j%2000)/2000)):
            chosen,gain=trial,g
        if g>best:
            best=g
            centers=sorted(trial)
            pairs=[i for i in range(N) if not cover>>i&1]
            if (N-best+1)//2<static:break
    result=len(centers)+(len(pairs)+1)//2
    assert result==(N-best+1)//2
    print("patch",m,static,result,centers,pairs,flush=True)
for args in [(4,6,5000),(5,10,15000),(6,18,48000),(7,31,30000),(8,58,24000)]:sample(*args)
print(events,events.total())

