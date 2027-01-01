from face211 import *
from test_routes import bfs
from random import Random
rng=Random(211)
total=fail=0
for i in range(100):
    n=rng.randrange(1,8) if i else 2
    g=Groups(list(range(n)),[(-a,b)for a in range(1,n+1)for b in range(1,a)if not i or rng.randrange(4)==0])
    gains=[rng.randrange(-2,3)for _ in range(n)]if i else [-1,1]
    d,h,(s,a,c,C,v)=solve(g,gains,Work())
    scores={x:sum(gains[b.bit_length()-1] for b in bits(x))for x in bfs(g,0)}
    assert s==max(scores.values())
    for x,r in scores.items():
        pins=x&a==a and not x&c
        assert (r==s)==(pins and all(x&m in (0,m)for m in C))
        fail+=int(pins and r<s)
        ds=bfs(g,x)
        val=min(ds[y]for y,z in scores.items()if z==s)
        assert at(d,h,x)==val
        path,y=route(d,h,g,x)
        assert scores[y]==s and len(path)==val
        total+=1
print("tiny",total,"pins failures",fail)
n=128
g=Groups(list(range(n)),[(-i,i-1)for i in range(2,n+1)])
for a in (0,1):
    d,h,z=solve(g,[-a]+[0]*(n-2)+[a],Work())
    assert all(at(d,h,(1<<i)-1)==int(0<i<n)*a for i in range(n+1))
    print("chain",n,a,z,d.work)
