from itertools import product, permutations
from functools import cache
from math import factorial
from collections import Counter,defaultdict
def amount(n,b):
    return factorial(n)*(3*n)+b*(1<<(n-1))*(3*n+2)+6*n*b
units=sum(t*amount(n,factorial(n)) for n,t in enumerate((0,1,2,9,96)) if n)+sum(amount(2*k+1,2**(k+1)) for k in (2,3))
assert units<=750000,units
def chain(p):
    x=0
    for a in p[:-1]:
        x|=1<<a
        yield x
@cache
def universe(n):return [tuple(chain(p)) for p in permutations(range(n))]
def test(y,limit):
    n=len(y)+1
    costs=[(sum(a!=b for a,b in zip(y,x)),x) for x in universe(n)]
    d=min(costs)[0]
    X=tuple(x for a,x in costs if a==d)
    assert len(X)<=limit
    R=range(n-1)
    @cache
    def game(A):
        if len(A)==1:return 0
        best=n
        for i in R:
            by=defaultdict(list)
            for x in A:by[x[i]].append(x)
            if len(by)>1:best=min(best,1+max(game(tuple(b)) for b in by.values()))
        return best
    adapt=game(X)
    panel=n-1
    for s in range(1<<(n-1)):
        if len({tuple(x[i] for i in R if s>>i&1) for x in X})==len(X):
            panel=min(panel,s.bit_count())
    assert d<=adapt<=panel<=2*d
    assert panel==sum(any(x[i]!=y[i] for x in X) for i in R)
    if d<n-1:
        T={x for a,x in costs if a<=d+1}
        x=X[0]
        assert all(any(x[i]!=w[i] and x[:i]+x[i+1:]==w[:i]+w[i+1:] for w in T) for i in R)
    return d,len(X),adapt,panel
for n in range(1,5):
    T=Counter(test(y,factorial(n)) for y in product(*[[x for x in range(1<<n) if x.bit_count()==i] for i in range(1,n)]))
    print(n,sorted(T.items()))
for k in (2,3):
    n=2*k+1
    y=tuple(((1<<i)-1)<<(0 if i%2 else n-i) for i in range(1,n))
    got=test(y,2**(k+1))
    assert got==(k,2**(k+1),k+1,2*k)
    print("alternating",n,got)
print("units",units)
