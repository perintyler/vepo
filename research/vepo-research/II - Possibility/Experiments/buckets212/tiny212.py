from factor212 import *
from test_routes import bfs
from random import Random
rng=Random(212)
total=fail=0
for i in range(96):
    n=rng.randrange(1,8) if i else 2
    g=Groups(list(range(n)),[(-a,b)for a in range(1,n+1)for b in range(1,a)if not i or rng.randrange(4)==0])
    gains=[rng.randrange(-2,3)for _ in range(n)]if i else [-1,1]
    d,h,(s,a,c,C,v)=local(g,gains,Work())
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
for star in (0,1):
    k=80
    n=2*k+star
    g=Groups(list(range(n)),[(-(2*i+2),2*i+1)for i in range(k)]+[(-(2*i+1),n)for i in range(k) if star])
    gains=[-1,1]*k+[1]*star
    for gates in ([False,True] if star else [True]):
        w=Work()
        try:
            d,h,z=local(g,gains,w,gates)
        except OverflowError as e:
            print("refused",star,gates,e,w)
            continue
        center=star<<(n-1)
        assert at(d,h,0)==star
        for i in range(k+1):
            x=center|sum(1<<(2*j) for j in range(i))
            assert at(d,h,x)==(min(i,2) if star else i)
        print("stress",star,gates,z[-1],w)
        assert len(z[3])==k
        if not star:assert w['width']==1
        print("route",route(d,h,g,x))
