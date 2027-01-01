from rob560 import *
from random import Random
rng=Random(560)
w=Work()
def verify(A,jump,P):
    rows=[(u+2*P*max(0,jump-h),abs(h-jump),x) for h,u,x in A]
    T={}
    for h,u,x in A:
        if h not in T or T[h][0]>u:T[h]=(u,1,x)
        elif T[h][0]==u:T[h]=(u,T[h][1]+1,min(x,T[h][2]))
    S=tail(T,jump,P)
    for i,(t,a,b,x,n) in enumerate(S):
        end=S[i+1][0] if i+1<len(S) else t+2
        for h in [t,end]:
            assert a+b*h==min(v+h*d for v,d,y in rows)
        h=(t+end)/2
        assert n==sum(v+h*d==a+b*h for v,d,y in rows)
        assert (a,b,x) in rows
    assert S[-1][2]==0
    return S,T
for _ in range(300):
    G=[]
    for j in range(rng.randint(2,6)):
        G.append([(0,0,0)]+[(rng.randint(-9,13),rng.randrange(8),(h+1)<<(j*2)) for h in range(rng.randint(1,3))])
    A=[tuple(map(sum,zip(*X))) for X in product(*G)]
    S,T=verify(A,rng.choice(A)[0],rng.randint(1,9))
    assert allweights(G,100,w)==T
A=[(d,U+d-14,j) for j,(d,U) in enumerate([(6,8),(2,12),(3,11),(4,16)])]
S,T=verify(A,4,1)
assert min(S,key=lambda r:r[1]+3*r[2])[3]==2
print(S,dict(w))
