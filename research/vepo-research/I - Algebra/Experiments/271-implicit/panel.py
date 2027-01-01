import json
from pathlib import Path
from portfolio import parse
from localchoice import dispatch
from crosscost import alternatives,dot
from tolls import conflicts,protocol,respond
from random import Random
folder=Path(__file__).parent.parent/'264-portfolio'
s,p=[json.loads((folder/(x+'.json')).read_text()) for x in ('workflow','program')]
ps,m,w,t=parse(s)
windows=dispatch(s,p,0)
a,b=windows[158,173],windows[239,281]
from progress import _bits
from implicit import Paths,recognize,dot
features=sorted(set.intersection(*({f for e in r.edges for f in _bits(m[e])} for r in (a,b))))
left,right=[Paths(r.start,r.stop,{e:tuple((m[e]>>i)&1 for i in features) for e in r.edges}) for r in (a,b)]
stats={}
terms=recognize(left,right,stats)
print(len(features),stats,terms)
assert terms
for _,x in alternatives(a,m):
    for _,y in alternatives(b,m):
        value=min(t.value(tuple(x[i] for i in features),tuple(y[i] for i in features)) for t in terms)
        assert value==sum(v*y[i] for i,v in x.items())

# Each side has 2^k+1 distinct normalized routes. Interior rows have x in
# [0,2^k), high row has x=2^(k+1)-1. Interior columns have y in [2^k,2^(k+1)).
def huge(k,row,broken):
    end=3*k+2
    edges={(0,end):(0,int(row),int(broken)),(0,1):(0,0,0) if row else (1,1<<k,0)}
    for i in range(k):
        u=3*i+1
        for j in (1,2):
            bit=(j-1)<<i
            edges[u,u+j]=(bit,0,0) if row else (0,bit,0)
            edges[u+j,u+3]=(0,0,0)
    edges[end-1,end]=(0,0,0)
    return Paths(0,end,edges)

for broken in (0,1,(1<<50)+1):
    k=50
    a,b=[huge(k,x,broken) for x in (True,False)]
    stats={}
    terms=recognize(a,b,stats)
    print(k,broken,stats,terms)
    assert (terms is None)==(broken>1)
    assert stats['retained']<500000
from stagger import factor
for k in (2,3,4):
    for change in (0,1,(1<<k)+1):
        terms=recognize(huge(k,True,change),huge(k,False,change))
        rows=[[0]+[i]*(1<<k) for i in range(1<<k)]+[[change]+list(range(1<<k,2<<k))]
        try:
            factor(rows)
        except ValueError:
            assert terms is None
        else:
            assert terms
        assert (terms is None)==(change>1)
print('tiny verified')
