from itertools import permutations,combinations
from collections import defaultdict,Counter
from functools import cache
units=90*(120*10+24*16*7+400)+sum((2*k+2)**2*4 for k in range(4,31))
assert units<=750000
def game(y):
    @cache
    def opt(X):
        if len(X)<2:return 0
        best=4
        for i in range(4):
            by=defaultdict(list)
            for x in X:by[x[i]].append(x)
            if len(by)>1:best=min(best,1+max(opt(tuple(v)) for v in by.values()))
        return best
    T=Counter()
    X=[]
    for p in permutations(range(5)):
        x=tuple(frozenset(p[:i]) for i in range(1,5))
        d=sum(a!=b for a,b in zip(y,x))
        T[d]+=1
        if d<=3:X.append(x)
    assert T=={3:24,4:96}
    assert all(len({x[:i]+x[i+1:] for x in X})<24 for i in range(4))
    return opt(tuple(X))
T=Counter()
for A in map(frozenset,combinations(range(5),2)):
    for B in map(frozenset,combinations(range(5),3)):
        if A<=B:continue
        c=game((frozenset(),A,B,frozenset()))
        assert c==3+len(A&B)
        T[len(A&B),c]+=1
print("overlap depth",sorted(T.items()))
for k in range(4,31):
    n=2*k+2
    a,b=[[(i,set(range(i)) if t==0 else set(range(n-i,n))) for j,i in enumerate(i for i in range(1,n) if i!=k+1) if j%2==t] for t in (0,1)]
    assert all(not (A<=B or B<=A) for _,A in a for _,B in b)
    A,B=[max((i,X) for i,X in track if i<k+1)[1] for track in (a,b)]
    assert len(A|B)>k+1
print("center disjoint",4,30)
print("units",units)
