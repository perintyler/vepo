from itertools import combinations
from math import comb,sqrt,factorial,prod,exp
from functools import reduce
from operator import xor
ops=0
def step():
    global ops
    assert ops<315000
    ops+=1
def vectors(n,k):
    prior=[]
    cap=sum(comb(n-1,i) for i in range(k)).bit_length()
    while len(prior)<n:
        bad=set()
        for j in range(k):
            for s in combinations(prior,j):
                step()
                bad.add(reduce(xor,s,0))
        choice=next(i for i in range(1<<cap) if i not in bad)
        prior.append(choice)
    return prior
peak=0
for n in range(2,13):
    for k in range(2,n+1):
        v=vectors(n,k)
        h=k//2
        dim=max(v).bit_length()
        assert 2**dim>=sum(comb(n,j) for j in range(h+1))
        weights=[(i+1)/(n*(n+1)) for i in range(n)]
        a=max(weights)
        q=sum(weights)
        for d in range(1,n+1):
            lhs=0
            for S in combinations(range(n),d):
                step()
                if not reduce(xor,(v[i] for i in S),0):
                    assert d>k
                    lhs+=prod(weights[i] for i in S)
            if d>k:
                rhs=q**(d-h/2)*a**(h/2)*sqrt(factorial(h))/factorial(d)
                assert lhs<=rhs
                peak=max(peak,lhs/rhs)
            else:assert lhs==0
        if n==12:print(n,k,dim)
print('peak',round(peak,8),ops)
