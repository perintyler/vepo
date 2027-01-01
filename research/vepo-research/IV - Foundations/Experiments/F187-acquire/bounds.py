from itertools import product,combinations
from functools import cache
from math import comb
X=tuple(product(range(2),repeat=4))
def f(x):return (x[0]*x[1]) or (x[2]*x[3])
steps=0
def tick():
    global steps
    assert steps<400000
    steps+=1
@cache
def value(domain,actual,left):
    tick()
    if len(set(map(f,domain)))==1:return 0
    def children(i):
        for b in (0,1):
            prior=tuple(x for x in actual if x[i]==b)
            if prior:
                yield value(tuple(x for x in domain if x[i]==b),prior,tuple(j for j in left if j!=i))
    return 1+min(max(children(i)) for i in left)
for k in range(5):
    for S in combinations(range(4),k):
        v=max(value(X,tuple(x for x in X if tuple(x[i] for i in S)==w),tuple(range(4))) for w in product(range(2),repeat=k))
        assert v==[4,3,3,2,2][k]
        print(S,v)
for t in range(1,31):
    for s,u,g in product(range(t+1),repeat=3):
        tick()
        if s+u+g>t or g<u:continue
        n=s+2*g
        if n==0:continue
        # For the fixed placement with no >2 entries per task g=0.
        tail=sum(comb(n,j) for j in range(g-u+1))
        if not g:
            assert u==0 and (1<<n)//tail==1<<s
        assert (s+2*u)**2<=n*n
print('units',steps)
