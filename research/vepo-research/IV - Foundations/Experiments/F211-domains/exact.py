from itertools import permutations
from functools import cache
ops=0
def step():
    global ops
    assert ops<250000
    ops+=1
for n in range(1,4):
    N=n*n
    W=[sum(1<<(n*i+j) for i,j in enumerate(p)) for p in permutations(range(n))]
    FULL=(1<<len(W))-1
    T=[sum(1<<i for i,p in enumerate(W) if p>>j&1) for j in range(N)]
    @cache
    def game(S):
        step()
        if S.bit_count()==1:return 0,0,0,0
        branches={(S&t,S&~t) for t in T}-{(S,0),(0,S)}
        v=[(game(y),game(z)) for y,z in branches]
        return (min(1+z[0] for y,z in v),
                max(min(1+z[0] for y,z in v),max(y[1] for y,z in v)),
                min(max(y[2],1+z[2]) for y,z in v),max(min(1+z[0] for y,z in v),max(max(y[3],z[3]) for y,z in v)))
    def obtain(G):
        return sum(1<<i for i,p in enumerate(W) if not p&~G)
    def full(F):
        step()
        answers={}
        for i,w in enumerate(W):
            M=F&w
            answers[M]=answers.get(M,0)|(1<<i)
        C=F.bit_count()+n
        return tuple(C+max(game(S)[k]-M.bit_count() for M,S in answers.items()) for k in range(4))
    masks=[sum(1<<v for v in range(1<<N) if v>>i&1) for i in range(N)]
    valid=sum(1<<w for w in W)
    @cache
    def direct(S):
        step()
        if not S&valid or S.bit_count()==1:return 0
        return 1+min(max(direct(X),direct(S^X)) for v in masks if 0<(X:=S&v)<S)
    realm={}
    for z in range(1<<N):
        R=[i for i in range(n) if sum(z>>(n*i+j)&1 for j in range(n))>1]
        C=[j for j in range(n) if sum(z>>(n*i+j)&1 for i in range(n))>1]
        if len(R)<=1 and len(C)<=1:
            realm[z]=R,C
    for F in range(1<<N):
        def feasible(A,B):
            return (not A and not B) or any(F>>(i*n+j)&1 for i in A or range(n) for j in B or range(n))
        S=sum(1<<z for z,(A,B) in realm.items() if feasible(A,B))
        assert direct(S)==full(F)[2]
    print(n,ops,flush=True)
