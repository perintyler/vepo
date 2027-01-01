from edge450 import *
from itertools import product
from types import SimpleNamespace
L=Work()
r=Random(450)
total=0
for n in range(1,6):
    p=list(map(bytes,product(b"ab",repeat=n)))
    for _ in range(10):
        a,b=[set(r.sample(p,r.randint(0,min(5,len(p))))) for _ in range(2)]
        C={s:r.randint(1,7) for s in p if r.randrange(2)}
        t=Dictionary(n,a,b,C,Work())
        for kind in [0,1]:
            D=Selector(L,t,kind)
            for y in subsets(t.optional):
                d=t.fixed|y
                if d:assert D.get(D.root,d)[0]==t.choose(d)[1]
                total+=1
for _ in range(40):
    F=[]
    for j in range(5):
        m=r.randint(0,255)
        F.append([(s,{b:r.randint(-3,3) for b in subsets(s)}) for s in (m,255^m) if r.randrange(4)])
    t=SimpleNamespace(optional=255,roots=F)
    for kind in [1,0]:
        D=Selector(L,t,kind)
        for x in range(256):
            assert D.get(D.root,x)[0]==min(range(len(F)),key=lambda j:sum(row[x&m] for m,row in F[j]))
            total+=1
print(total,dict(L))
