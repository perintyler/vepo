from functools import cache
from itertools import permutations
from math import comb
ops=0
def step():
    global ops
    assert ops<440000
    ops+=1
for n in range(1,4):
    B=comb(n,2)
    N=n*n
    P={sum(1<<(i*n+j) for i,j in enumerate(p)) for p in permutations(range(n))}
    A=set(range(1<<N))
    rows=[sum(1<<(i*n+j) for j in range(n)) for i in range(n)]
    cols=[sum(1<<(i*n+j) for i in range(n)) for j in range(n)]
    valid=sum(1<<z for z in P)
    bits=[sum(1<<z for z in A if z>>i&1) for i in range(N)]
    @cache
    def opt(S):
        step()
        if not S&valid or S.bit_count()==1:return 0
        return 1+min(max(opt(T),opt(S^T)) for b in bits if (T:=S&b) and T!=S)
    def cost(sets):
        assert P<=sets
        return opt(sum(1<<z for z in sets))
    assert cost(A)==N
    for a in range(n+1):
        for b in range(a,n+1):
            M=rows[:a]+cols[:b]
            atmost=cost({z for z in A if all((z&m).bit_count()<=1 for m in M)})
            exactly=cost({z for z in A if all((z&m).bit_count()==1 for m in M)})
            r=max(0,n-a-b)
            assert atmost==B+n+comb(r,2)
            if r:assert exactly==atmost
            if b==n and a==0:assert exactly==B+n-1
            print(n,a,b,atmost,exactly,'save',atmost-exactly,ops,flush=True)
    cases=[cost({z for z in A if lo<=z.bit_count()<=hi}) for lo,hi in [(n,n),(0,n),(n,N),(n-1,n+1)]]
    print('totals',n,cases,ops,flush=True)
    assert cases==[min(n*(n-1),B+n),B+n,n*(n-1),N]
