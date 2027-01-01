from itertools import combinations,product
from random import Random
rng=Random(285)
count=0
def tick(n=1):
    global count
    assert count+n<=1600000
    count+=n
def gap(x,y,w):
    q,r=divmod(sum(y)-sum(x),w)
    v=[b-a for a,b in zip(x,y)]
    return min(v)>=q and v.count(q)<=w-r
def fill(P,w,reverse=False):
    m=len(P[0])
    out=[]
    while len(P)>1:
        x=P[0]
        tick()
        good=[]
        for i in range(m):
            y=tuple(a+(i==j) for j,a in enumerate(x))
            if all(gap(z,y,w) for z in out[-w:]) and all(gap(y,z,w) for z in P[1:]):
                good.append(y)
        assert good,(out,P,w)
        y=good[-1 if reverse else 0]
        out.append(x)
        if sum(P[1])==sum(y):
            assert y==P[1]
            P=P[1:]
        else:P=(y,)+P[1:]
    out.append(P[0])
    assert all(all(v>u for u,v in zip(x,y)) for x,y in zip(out,out[w:]))
    return tuple(out)
def path(z,m):
    p=[0]*m
    P=[tuple(p)]
    for i in z:
        p[i]+=1
        P.append(tuple(p))
    return tuple(P)
def legal(z,m,w):return all(len(set(z[i:i+w]))==m for i in range(len(z)-w+1))
def suite(n,m):
    for w in range(m,n+1):
        panels={}
        for z in product(range(m),repeat=n):
            tick()
            p=path(z,m)
            if p[-1][-1]==0 or p[-1]!=tuple(sorted(p[-1],reverse=True)):continue
            yes=legal(z,m,w)
            for mask in range(1<<(n-1)):
                tick()
                P=(p[0],)+tuple(p[j] for j in range(1,n) if mask>>(j-1)&1)+(p[-1],)
                panels[P]=panels.get(P,False) or yes
        for P,truth in panels.items():
            tick()
            test=all(gap(x,y,w) for x,y in combinations(P,2))
            assert test==truth,(P,w,truth)
            if test:
                out=fill(P,w)
                assert set(P)<=set(out)
        print(n,m,w,len(panels),sum(panels.values()),count,flush=True)
for n,m in [(7,2),(6,3),(5,4),(6,4)]:
    suite(n,m)
for m in [3,5,9,17]:
    for trial in range(30):
        w=rng.randint(m,3*m)
        h=rng.randint(1,min(w-m+1,m))
        base=list(range(m))
        rng.shuffle(base)
        z=[]
        for j in range(6):
            for s in range(0,m,h):
                q=base[s:s+h]
                z+=rng.sample(q,len(q))
        tick()
        assert legal(z,m,w)
        P=path(z,m)
        sub=tuple(p for j,p in enumerate(P) if j in (0,len(z)) or rng.random()<0.21)
        assert all(gap(x,y,w) for x,y in combinations(sub,2))
        for rev in (True,False):
            assert set(sub)<=set(fill(sub,w,rev))
    print('sample',m,count)
