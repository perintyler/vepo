from transform210 import *
from test_routes import bfs
from random import Random
rng=Random(210)
total=0
for i in range(64):
    n=rng.randrange(1,8)
    g=Groups(list(range(n)),[(-a,b)for a in range(1,n+1)for b in range(1,a) if rng.randrange(4)==0])
    S=n+1
    fees={b:(rng.randrange(2)*S,rng.randrange(2)*S)for b in g.pred}
    cert=Preparation(g).certificate()
    w=Work()
    states=bfs(g,0)
    primary={y:sum(f[int(bool(y&b))] for b,f in fees.items()) for y in states}
    m=min(primary.values())
    starts=[0,g.universe,cert['mask']]
    a,rows,counts,_=run(g,fees,S,dict.fromkeys(g.pred,1),starts,cert,w)
    assert a*S==m
    d,h=transform(g,fees,w)
    oracle={}
    for x in states:
        ds=bfs(g,x)
        vals=[ds[y] for y in states if primary[y]==m]
        v=min(vals)
        assert at(d,h,x)==m+v
        oracle[x]=(v,vals.count(v))
        total+=1
    for l,k,x,y,path in rows:
        assert oracle[x]==(l,k)
    p=cert['mask']
    for row,group in zip(counts,[states,[x for x in states if x.bit_count()==p.bit_count()],[x for x in states if max(bfs(g,x)[y]for y in [0,g.universe])==int(cert['regret'][0])]]):
        vals=[oracle[x][0]for x in group]
        assert row==[len(group),min(vals),max(vals),sum(vals),sum(v<oracle[p][0]for v in vals),vals.count(oracle[p][0])]
print("orders",64,"states",total)
