from itertools import combinations
from functools import cache
from math import factorial
units=0
def charge(k):
    global units
    assert units+k<=750000
    units+=k
def partitions(s,k):
    if not s:
        yield ()
        return
    for subset in combinations(s[1:],k-1):
        b=(s[0],*subset)
        for rest in partitions(tuple(x for x in s if x not in b),k):
            yield (b,*rest)
def test(m,depth):
    S=tuple(range(3*m))
    H=list(partitions(S,3))
    color=list(partitions(S,m))
    charge(len(H)*(len(color)+len(S)**2))
    queries=[]
    for i,j in combinations(S,2):
        queries.append(sum(1<<l for l,h in enumerate(H) if any(i in b and j in b for b in h)))
    covers=[]
    for z in color:
        good=(l for l,h in enumerate(H) if all(len(set(a)&set(b))==1 for a in h for b in z))
        covers.append(sum(1<<l for l in good))
    @cache
    def dp(mask,k):
        if not mask:return 0
        if not k:
            charge(len(covers))
            return max((mask&x).bit_count() for x in covers)
        charge(len(queries))
        return max(dp(mask&x,k-1)+dp(mask&~x,k-1) for x in queries)
    full=(1<<len(H))-1
    ans=[dp(full,k) for k in range(depth+1)]
    assert ans[0]==factorial(m)**2
    assert all(x<=y<=2*x for x,y in zip(ans,ans[1:]))
    print(m,len(H),ans)
test(2,5)
test(3,2)
print('with replay',2*units)
