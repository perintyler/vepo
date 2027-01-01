from functools import lru_cache
from itertools import combinations_with_replacement
ops=0
def game(m,n,weighted):
    global ops
    words=list(combinations_with_replacement(range(n+1),m))
    tests=[(sum(1<<i for i,g in enumerate(words) if g[x]<j+1),
            n+3-x+j if weighted else 1) for x in range(m) for j in range(n)]
    @lru_cache(None)
    def solve(S):
        global ops
        assert ops<370000
        ops+=1
        if not S&(S-1):return 0
        best=10**9
        for A,c in tests:
            T=S&A
            if T and T!=S:
                best=min(best,c+max(solve(T),solve(S^T)))
        return best
    return solve((1<<len(words))-1)
for n in range(1,6):
    cost=game(n,n,True)
    tape=3*n*n+6*n-4
    print(n,cost,tape,ops)
    assert cost<=tape
for L in range(2,11):
    vals=[game(i,L-i,False) for i in range(L//2+1)]
    print('profile',L,vals,ops)
