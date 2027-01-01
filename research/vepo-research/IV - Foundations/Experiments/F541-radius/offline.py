def mask(n): return (1<<n)-1
def cost(m,X,Y,A,B):
    # zero-based coordinates, A/B restricted to first queries
    if A.bit_length()>(B&-B).bit_length()-1 and B: return (X.bit_count()+Y.bit_count())
    force_a=(mask(m)^((B&-B)-1))&~X if B else 0
    force_b=mask(A.bit_length())&~Y
    free_a=mask(m)&~(X|force_a)
    free_b=mask(m)&~(Y|force_b)
    live_a=free_a&-(free_b&-free_b)
    live_b=free_b&mask(free_a.bit_length())
    return (X|force_a|live_a).bit_count()+(Y|force_b|live_b).bit_count()
from itertools import combinations
from math import comb
cases=[(k,1) for k in range(1,23)]+[(10,2),(12,2)]
units=12*9*sum(sum(comb(6*k,j) for j in range(e+1)) for k,e in cases)
assert units<=750000
for k,e in cases:
    m=3*k
    s=e+1
    c=(k+2)//3
    p=min(k,c+2*s)
    X=mask(k)<<(2*k)
    Y=mask(k)
    if p<k:
        X|=(mask(s)<<(k-s))|(mask(c)<<(2*k-c))
        Y|=(mask(s)<<(2*k))|(mask(c)<<k)
    best=0
    for j in range(e+1):
        for flip in combinations(range(2*m),j):
            z=sum(1<<i for i in flip)
            for a in range(3):
                for b in range(3):
                    A=X&((mask(k)<<(a*k))^z)
                    B=Y&((mask(k)<<(b*k))^(z>>m))
                    best=max(best,cost(m,X,Y,A,B))
    assert best==m+p,(k,e,best,m+p)
    print(k,e,best,4*k)
print("units",units)
