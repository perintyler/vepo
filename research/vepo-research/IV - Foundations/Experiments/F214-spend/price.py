from itertools import combinations
from math import comb as choose
def B(n):return choose(n,2)
def C(t):return B(n)-B(n-t)
ops=0
def step():
    global ops
    assert ops<185000
    ops+=1
for K in range(20,501):
    n=(3*K*K-4*K+4)//4
    c=(C(B(K))-1)//K
    N=K+K//12
    assert n>B(N) and C(B(K)-1)<=K*c<C(B(K))
    for s in range(N+1):
        step()
        assert (C(B(s))>s*c)==(s==K)
print('thresholds',ops)
for N in range(1,6):
    edges=list(combinations(range(N),2))
    yes=no=0
    U=12*(N+1)
    for graph in range(1<<len(edges)):
        for k in range(1,N+1):
            K=U+k
            n=(3*K*K-4*K+4)//4
            c=(C(B(K))-1)//K
            best=False
            clique=False
            for S in range(1<<N):
                step()
                j=S.bit_count()
                t=sum(1 for i,(x,y) in enumerate(edges) if (graph>>i)&(S>>x)&(S>>y)&1)
                clique |= j>=k and t==B(j)
                if j>=k and j<=K:
                    h=K-j
                    best|=C(t+h*j+B(h))>K*c
            assert best==clique
            yes+=best
            no+=not best
    print(N,yes,no,ops,flush=True)
