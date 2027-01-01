"""Compute complete leaf tradeoffs without assuming which components matter."""
from functools import cache
from itertools import product
from math import prod

def verify(panel):
    n = 0
    edges = []
    for m,w in panel:
        edges.extend((n+i,n+(i+1)%m,w) for i in range(m))
        n += m
    b = sum(w for _,w in panel)
    bit = lambda x,i: x>>i&1
    score = lambda s,x: sum(w for i,j,w in edges
                   if bit(s,i) and bit(s,j) and bit(x,i)==bit(x,j))
    assert min(score((1<<n)-1,x) for x in range(1<<n))==b
    impossible = (1<<n)+1
    @cache
    def solve(s,x):
        v = score(s,x)
        if v>=b:
            return [1]*(b+1)
        ans = [1]*(v+1)+[impossible]*(b-v)
        for i in range(n):
            if not bit(s,i):
                a = solve(s|(1<<i),x)
                c = solve(s|(1<<i),x|(1<<i))
                for r in range(v+1,b+1):
                    ans[r] = min(ans[r],a[r]+c[r])
        return ans
    actual = solve(0,0)
    choices = [(sum(w for p,(_,w) in zip(mask,panel) if p),
                prod(2*m for p,(m,_) in zip(mask,panel) if p))
                for mask in product((0,1),repeat=len(panel))]
    expected = [min(c for v,c in choices if v>=r) for r in range(b+1)]
    assert actual==expected
    print(panel,actual,solve.cache_info().currsize)
    return solve.cache_info().currsize

if __name__=="__main__":
    total = sum(verify(panel) for panel in [
        [],[(3,0)],[(3,1),(5,2)],[(3,4),(5,3)],[(3,0),(3,2)],
        [(3,2),(3,3),(3,5)],[(3,1)]*3])
    assert total<50000
    print("pin states",total)
