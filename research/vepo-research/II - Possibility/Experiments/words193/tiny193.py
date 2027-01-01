from solver193 import *
from random import Random
from types import SimpleNamespace
from collections import deque
def poset(edges):
    pred={}
    for i,m in enumerate(edges):
        pred[1<<i]=m|union(pred[b] for b in bits(m))
    return SimpleNamespace(pred=pred,succ={b:sum(c for c,r in pred.items() if b&r) for b in pred},universe=sum(pred))
def bfs(a,x):
    q=deque([x])
    dist={x:0}
    while q:
        t=q.popleft()
        for b in a.pred:
            w.charge('actions',2,4000000)
            for v in (t|b|a.pred[b],t&~(b|a.succ[b])):
                if v not in dist:dist[v]=dist[t]+1;q.append(v)
    return dist
w=Work()
for e,y in (([0,0,0,0,8,8,8,119],15),([0,0,0,7],7),([0]*8,255)):
    a=poset(e)
    d=bfs(a,0)
    p=solve(a,0,y,a.universe,w)
    assert len(p)==d[y] and replay(a,0,p)==y
    print(e,y,p)
rng=Random(193)
for i in range(253):
    n=rng.randint(2,8)
    a=poset([rng.getrandbits(i)&rng.getrandbits(i) for i in range(n)])
    x=rng.getrandbits(n)
    x|=union(a.pred[b] for b in bits(x))
    d=bfs(a,x)
    lst=list(d)
    for j in range(64):
        y=rng.choice(lst)
        m=a.universe if j%2 else rng.getrandbits(n)
        p=solve(a,x,y,m,w)
        z=solve(a,x,y,m,w,True)
        assert not (replay(a,x,p)^y)&m and not (replay(a,x,z)^y)&m
        assert len(p)==min(v for t,v in d.items() if not (t^y)&m)<=len(z)
        w.charge('goals',1)
print(w)
