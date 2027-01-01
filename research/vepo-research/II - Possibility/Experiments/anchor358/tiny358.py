from anchor358 import *
from random import Random
def graph(V,C,L,k):
    W=sorted(V)
    states=[frozenset(y for j,y in enumerate(W)if i>>j&1)for i in range(2**len(W))]
    models=[S for S in states if all(any((abs(x)in S)==(x>0)for x in c)for c in C)]
    parts={}
    for S in models:
        if S in parts:continue
        stack=[S]
        parts[S]=S
        while stack:
            T=stack.pop()
            for U in models:
                if U not in parts and breadth(T^U,L)<=k:
                    stack.append(U);parts[U]=S
    return parts
def trial(L,C,k):
    w=Work();U,Q,T=eliminate(L,C,k,(1,-1),w)
    assert replay(L,C,k,T,w)==(U,Q)
    A=graph(L,C,L,k);B=graph(U,Q,L,k)
    assert {s&U for s in A}==set(B)
    assert all((A[a]==A[b])==(B[a&U]==B[b&U])for a in A for b in A)
    return len(set(A.values())),len(A)**2
rng=Random(358);n=m=0
for i in range(120):
    L={j:{rng.randrange(4)for _ in range(1+rng.randrange(2))}for j in range(1,3+i%6)}
    C=[]
    for _ in range(i%13):
        V=rng.sample(sorted(L),rng.randint(2,len(L)))
        C.append(tuple(x*rng.choice([-1,1])for x in V))
    a,b=trial(L,C,1+i%2);n+=b;m+=int(a>1)
print(120,n,m)
L={i:{i}for i in [1,2,3]}
for C in [[(1,-2,3),(1,2,-3)],[(-1,2),(-2,3),(-3,1)]]:
    print([trial(L,C,k)for k in [1,2]])
