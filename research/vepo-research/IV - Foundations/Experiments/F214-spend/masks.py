from itertools import permutations
from functools import cache
ops=0
def step():
    global ops
    assert ops<160000
    ops+=1
for n in range(1,5):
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
    hi=lo=None
    import fractions
    for F in range(1<<N):
        m=N-F.bit_count()
        v=sum(any(not F>>(n*i+j)&1 for j in range(n)) for i in range(n))+sum(any(not F>>(n*i+j)&1 for i in range(n)) for j in range(n))
        nu=max((w&~F).bit_count() for w in W)
        saved=N-full(F)[2]
        assert 2*m-v<=2*(m-nu)<=4*saved<=4*(m-nu)<=4*(2*m-v)
        if 2*m>v:
            f=fractions.Fraction(saved,2*m-v)
            hi=f if hi is None else max(f,hi)
            lo=f if lo is None else min(f,lo)
    print(n,lo,hi,ops)
