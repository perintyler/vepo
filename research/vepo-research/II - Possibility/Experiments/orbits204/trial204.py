from table204 import *
from pathlib import Path
from modules202 import spec,files
from bridge202 import transition
from atomic_groups import Groups
import json
def bridge(n,m):
    expected=Counter({0:1})
    for k in range(n+1):
        a=comb(n,k)
        expected[1]+=a
        expected[transition(n,-1,k,0)]+=a
        for j in range(n+1):
            expected[min(j,1+max(1,k),1+max(1,n-k))]+=a*choose(n)[j]
        W.charge('special',n+1)
        for u in range(m+1):
            expected[transition(n,n+1+u,k,0)]+=a*comb(m,u)
            expected[transition(n,k,n+1+u,0)]+=a*comb(m,u)
    for x in range(1<<m):
        s=n+1+x.bit_count()
        expected[1]+=1
        expected[transition(n,-1,s,0)]+=1
        for y in range(1<<m):expected[transition(n,s,n+1+y.bit_count(),(x&y).bit_count())]+=1
    return expected
for n in (6,225,512):
    m=2
    if n<=225:
        old,new=files(spec(n,m,False)[0])
        p=Groups.compile(old,new).pred
    else:
        h=1<<(n+1)
        p={1:0,h:h-1,2*h:2*h-1,4*h:2*h-1}
        p.update({b:1 for b in bits(h-2)})
    before=W.copy()
    H,stats=compute(p)
    assert H==bridge(n,m)
    print(n,stats,max(H),dict(W-before),flush=True)
truth={}
for l in (Path(__file__).parent.parent/'square194'/'first.log').read_text().splitlines():
    if l.startswith('graph'):
        _,t,_,value=l.split()
        truth[t]=Counter({int(j):v for j,v in json.loads(value)[0].items()})
for t,p,r in inputs():
    before=W.copy()
    try:
        h,stats=compute(p,True)
        assert truth[t]==h
        print(t,stats,'ok',dict(W-before),flush=True)
    except OverflowError as e:print(t,'cap',e,flush=True)
print(W)
