from random import Random
t=[0,0,0,0,0,1,0,1,0,0,0,0,0,0,1,1,0,1,-1,0,0,2,-1,1,0,0,-2,-1,-1,0,-2,0,0,0,0,0,-1,0,-1,0,0,1,-1,0,-1,1,-2,0,0,2,-1,1,-2,1,-3,0,0,3,-2,1,-2,2,-4,0]
rng=Random(257)
options=[(m,v,tuple(x for x in range(64) if x&m==v)) for m in range(1,64) for v in range(64) if v&m==v]
def attempt():
    h=[y-min(t) for y in t]
    cs=[]
    es=options
    while max(h):
        es=[(m,v,xs) for m,v,xs in es if all(h[x] for x in xs)]
        m,v,xs=max(es,key=lambda r:len(r[2])*(0.4+rng.random()))
        for x in xs:h[x]-=1
        cs.append([(i,not bool(v>>i&1)) for i in range(6) if m>>i&1])
    return cs
def score(cs):
    return sum(map(len,cs))+3*len(cs)
best=min((attempt() for _ in range(800)),key=score)
print(len(best),sum(map(len,best)),score(best))
print(str(best).replace("True","true").replace("False","false"))
