from surgery import Index
from defer import Deferred
from collections import Counter
from itertools import product
from random import Random
rng=Random(970)
B=(2,3,4,8,16,None)
D={b:Counter() for b in B}
C=Counter()
class Token:
    def __init__(self,x):self.x=x
    def __eq__(self,y):
        C['calls']+=1
        return self.x==y.x

def check(n,edges,data,operations):
    inds=Index(n,tuple(range(n)),tuple((i,i+1,r) for r,i in sorted(edges)),None)
    def answer():
        return min((r for r,i in edges if data[i]!=data[i+1]),default=None)
    views={}
    start=C['calls']
    for b in B:
        views[b]=Deferred(inds,map(Token,data),budget=b,work=D[b])
        assert views[b].earliest()==answer()
    bound=len(edges)
    for op in operations:
        C['batch' if len(op)>1 else 'point']+=1
        for i,x in op:data[i]=x
        v=answer()
        m=len(dict(op))
        bound+=2*m
        for b,h in views.items():
            old=C['calls']
            assert h.batch((i,Token(x)) for i,x in op)==v
            delta=C['calls']-old
            assert b is None or delta<=b*m
            if m==1:D[b]['pointmax']=max(D[b]['pointmax'],delta)
            C['edits']+=m
    assert C['calls']-start<=bound*len(B)
    C['instances']+=1
for p in product(range(2),repeat=4):
    for ranks in product(range(2),repeat=3):
        ops=[[(j,x)] for j in range(4) for x in range(3)]
        check(4,list(zip(ranks,range(3))),list(p),ops)
for _ in range(160):
    n=rng.randint(2,50)
    edges=[(rng.randrange(n),i) for i in range(n-1) if rng.randrange(5)]
    d=[rng.randrange(4) for _ in range(n)]
    ops=[[(rng.randrange(n),rng.randrange(4)) for _ in range(1 if rng.randrange(5) else 4)] for _ in range(60)]
    check(n,edges,d,ops)
print(C)
for b,w in D.items():print(b,w)
for b in B:
    n=256
    z=Index(n,tuple(range(n-1)),tuple((i,i+1,i) for i in range(n-1)),None)
    w=Counter()
    h=Deferred(z,[1]+[0]*(n-1),budget=b,work=w)
    before=w['comparisons']
    assert h.earliest()==0 and h.replace(0,0) is None
    print('spike',b,before,w['peak'])
