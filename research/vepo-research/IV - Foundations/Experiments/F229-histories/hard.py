from itertools import combinations,product,permutations
from collections import Counter
ops=0
def step(n=1):
    global ops
    assert ops+n<=155000
    ops+=n
for n in range(2,33):
    step(n*n)
    points=[(2*i,2*(n-i)) for i in range(n)]
    above=[(2*i-1,2*n+2) for i in range(n)]
    right=[(2*n+2,2*(n-i)-1) for i in range(n)]
    def below(x,y):return all(a<b for a,b in zip(x,y))
    for i in range(n):
        for j in range(n):
            assert below(points[i],above[j])==(i<j)
            assert below(points[i],right[j])==(i>j)
            assert not below(above[j],points[i]) and not below(right[j],points[i])
print('disjoint triples',ops)
for m in range(2,12):
    step(m*m)
    interior={(i,j) for i in range(1,m) for j in range(1,m)}
    levels=Counter(i+j for i,j in interior)
    assert max(levels.values())==m-1
    for i,j in interior:
        assert all(0<=a<m and 0<=b<m for a,b in product((i-1,i),(j-1,j)))
print('grid',ops)
for s in (1,2,3):
    for L in range(1,6):
        for d in range(1,5):
            all_rows=list(product(range(L),repeat=s))
            layer=Counter(map(sum,all_rows)).most_common(1)[0][0]
            fam=[tuple(zip(row,j)) for row in all_rows if sum(row)==layer for j in product(range(d),repeat=s)]
            step(len(fam))
            assert len(fam)*s*L>=(d*L)**s
            # Same layer sum gives incomparable layer vectors unless identical.
            # Different labels within one layer force incompatibility.
            if len(fam)>210:continue
            step(len(fam)*(len(fam)-1)//2)
            for u,v in combinations(fam,2):
                def forbidden(a,b):return any(x>y or (x==y and i!=j) for (x,i),(y,j) in zip(a,b))
                assert forbidden(u,v) and forbidden(v,u)
print('products',ops)
