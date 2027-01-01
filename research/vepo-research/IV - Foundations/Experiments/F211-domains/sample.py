from itertools import permutations
from functools import cache
ops=0
def step():
    global ops
    assert ops<330000
    ops+=1
for n in range(5,7):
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
    from random import Random
    r=Random(211)
    total=0
    try:
        for i in range(15000):
            step()
            G=sum(1<<(n*j+k) for j in range(n) for k in range(n) if j==k or r.randrange(100)<(32 if n==5 else 20))
            v=game(obtain(G))
            total+=1
            if v[2]>v[1]:
                print('counter',n,G,v,[bin((G>>(n*j))%2**n) for j in range(n)],total,ops,flush=True)
                break
    except AssertionError:
        print('guard',n,total,ops,flush=True)
        break
    print('sample',n,total,ops,flush=True)
