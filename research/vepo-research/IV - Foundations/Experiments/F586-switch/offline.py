from itertools import combinations
units=128*8*8*30+30000
assert units<=750000
def subsets(n):
    return range(1<<n)
def cost(n,rows,s):
    return len(rows)*s.bit_count()+5*n*sum(not (r&s) for r in rows)
def path(n,rows):
    dp=[0]
    for j in range(1,n+2):
        dp.append((j<=n)*len(rows)+min(dp[i]+5*n*sum(
                i< (r&-r).bit_length() and r.bit_length()<j for r in rows if r)
                for i in range(j)))
    return dp[-1]+rows.count(0)*5*n
bip=interval=0
for family in range(128):
    rows=[0]+[i for i in range(1,8) if family>>i-1&1]
    graph={(1<<i,1<<j) for i,j in combinations(range(3),2)
           if any(r>>i&1 and r>>j&1 for r in rows)}
    possible=False
    for c in subsets(3):
        proper=all(bool(c&i)!=bool(c&j) for i,j in graph)
        v=[cost(3,rows,s^c) for s in subsets(3)]
        submod=all(v[x]+v[y]>=v[x&y]+v[x|y] for x,y in combinations(subsets(3),2))
        assert proper==submod
        if proper:
            for y in subsets(3):
                cut=len(rows)*(y^c).bit_count()
                for r in rows:
                    if r.bit_count()<=1:cut+=15*int(not (r&(y^c)))
                    else:cut+=15*int(bool(y&r&c) and not (y&r&~c))
                assert cut==v[y]
            possible=True
    bip+=possible
    if 5 not in rows:
        interval+=1
        assert path(3,rows)==min(cost(3,rows,s) for s in subsets(3))
print(bip,interval)
# A star admits a strict bad single-flip local minimum.
rows=[3,5,9]
assert cost(4,rows,1)<cost(4,rows,14)<min(cost(4,rows,14^i) for i in (1,2,4,8))
print("star scaled",cost(4,rows,1),cost(4,rows,14),"units",units)
