from itertools import permutations
from functools import cache
ops=0
def step():
    global ops
    assert ops<430000
    ops+=1
for n in range(2,7):
    N=n*n
    W=[sum(1<<(n*i+j) for i,j in enumerate(p)) for p in permutations(range(n))]
    FULL=(1<<len(W))-1
    T=[sum(1<<i for i,p in enumerate(W) if p>>j&1) for j in range(N)]
    @cache
    def game(S):
        step()
        if S.bit_count()==1:return 0,0,0
        branches={(S&t,S&~t) for t in T}-{(S,0),(0,S)}
        v=[(game(y),game(z)) for y,z in branches]
        return (min(1+z[0] for y,z in v),
                max(min(1+z[0] for y,z in v),max(y[1] for y,z in v)),
                min(max(y[2],1+z[2]) for y,z in v))
    def obtain(G):
        return sum(1<<i for i,p in enumerate(W) if not p&~G)
    U=sum(1<<(n*i+j) for i in range(n) for j in range(i,n)) | (1<<(n*n-n))
    print('wrap',n,game(obtain(U)),ops,flush=True)
    if n>4:continue
    count=bad=strong=0
    for G in range(1<<N):
        step()
        S=obtain(G)
        if not S:continue
        count+=1
        a,b,c=game(S)
        assert a<=b<=c
        if a<c:
            if not bad:print('small',n,G,a,b,c,flush=True)
            bad+=1
        if b<c:
            if not strong:print('strong',n,G,a,b,c,flush=True)
            strong+=1
    print('total',n,count,bad,strong,ops,flush=True)
