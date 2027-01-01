from select449 import *
from itertools import product
r=Random(449)
L=Work()
total=0
for n in range(1,6):
    W=list(map(bytes,product(b"ab",repeat=n)))
    for _ in range(10):
        a,b=[set(r.sample(W,r.randrange(1+min(5,len(W))))) for j in range(2)]
        C={s:r.randrange(1,15) for s in W if r.randrange(2)}
        t=Dictionary(n,a,b,C,L)
        for kind in [1,0]:
            D=Decision(L,kind)
            root=D.make(polynomials(t,L))
            for x in subsets(t.optional):
                d=t.fixed|x
                if d:assert D.get(root,d)[0]==t.choose(d)[1]
                total+=1
for _ in range(40):
    F={i:{r.randrange(256):r.randrange(-10,11) for j in range(15)} for i in range(4)}
    for kind in range(2):
        D=Decision(L,kind)
        z=D.make(F)
        for d in range(256):
            assert D.get(z,d)[0]==min(F,key=lambda i:sum(c for m,c in F[i].items() if m&d==m))
            total+=1
print(total,dict(L))
for n in [6,9,12]:
    F={0:{},1:{1<<i | 1<<(i+n):-1 for i in range(n)}}
    D=Decision(Work(),0)
    z=D.make(F)
    assert len(D.nodes)>=2**n-1
    print("separated pairs",n,len(D.nodes))
