from itertools import combinations
from math import comb
def classify(down):
    n=len(down)
    up=[sum(1<<j for j,t in enumerate(down) if t>>i&1) for i in range(n)]
    assert all(t>>i&1 and all(down[j]&t==down[j] for j in range(n) if t>>j&1) for i,t in enumerate(down))
    N=1<<(2*n)
    ng=[0]*N
    a=[z<<n for z in down]+up
    for s in range(1,N):
        ng[s]=ng[s&(s-1)]|a[(s&-s).bit_length()-1]
    def cost(q):
        mx=0
        t=q
        while True:
            if not t&ng[t]:
                force=ng[t]&~q
                rest=(N-1)&~(force|q)
                mx=max(mx,(force|(rest&ng[rest])).bit_count())
            if not t:
                return q.bit_count()+mx
            t=(t-1)&q
    moves=[s for s in range(1<<n) if s.bit_count()<=3]
    best=min((cost(l|(r<<n)),l,r) for l in moves for r in moves)
    print(down,best)
    assert best[0]<=n+3  # omitted moves cost at least n+4
    return best[0]
units=sum((sum(comb(n,k)*2**k for k in range(4)))**2+2**(2*n)+500 for n in (5,6,6,6))
assert units<=700000
assert classify([1,3,7,15,31])==7
assert classify([1,3,7,8,24,56])==8
assert classify([1,3,7,11,27,59])==9
assert classify([1,3,7,15,31,63])==8
print("units",units)
