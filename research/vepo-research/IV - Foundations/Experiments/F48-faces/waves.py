from functools import cache
from itertools import product,combinations
from collections import Counter
if not __debug__:raise RuntimeError
events=Counter(prior=54156)
def tick(key):
    if events.total()>=190000:raise RuntimeError(events)
    events[key]+=1

# List possible unanswered sibling regions after a batch, or None for collision.
@cache
def visit(X,B):
    tick("visit")
    if not B:return {(X,)}
    ans={() if len(B)==1 else None}
    for j in range(max(X).bit_length()):
        L=tuple(x for x in X if not x>>j&1)
        R=tuple(x for x in X if x>>j&1)
        if not L or not R:continue
        for a,b in product(visit(L,tuple(x for x in B if x in L)),
                           visit(R,tuple(x for x in B if x in R))):
            # If repeated hits, #distinct observed cells also needed for consistency.
            if a is not None and b is not None:
                ans.add(tuple(sorted(a+b)))
    return ans

@cache
def partitions(X):
    tick("parts")
    ans={(X,)}
    for j in range(max(X).bit_length()):
        L=tuple(x for x in X if not x>>j&1)
        R=tuple(x for x in X if x>>j&1)
        if L and R:
            for a,b in product(partitions(L),partitions(R)):
                ans.add(tuple(sorted(a+b)))
    return ans

@cache
def opt(front,k):
    tick("state")
    if k<=1:return k
    points=tuple(x for C in front for x in C)
    if len(points)==k:return 1
    bad=set()
    for C in front:
        for p in partitions(C):
            if not len(front)-1<=k-len(p)<=len(points)-len(C):continue
            for c in p:bad.update(combinations(c,2))
    best=k
    for num in range(1,k+1):
        for B in combinations(sorted(points),num):
            tick("batch")
            if any(pair in bad for pair in combinations(B,2)):continue
            worst=0
            for child in product(*(visit(C,tuple(x for x in B if x in C)) for C in front)):
                if None in child:continue
                nxt=tuple(sorted(C for group in child for C in group))
                if len(nxt)<=k-num<=sum(map(len,nxt)):
                    tick("child")
                    worst=max(worst,opt(nxt,k-num))
            best=min(best,worst+1)
    return best

for X in [(1,2,4),(1,2,4,8),(1,2,4,8,16),(8,4,2,7),(0,1,3,7,15),(0,1,2,3,4,5)]:
    v=[opt((tuple(sorted(X)),),k) for k in range(1,len(X)+1)]
    if all(x.bit_count()==1 for x in X):
        assert v==list(range(1,len(X)))+[1]
    else:
        assert all(x<=(k+2)//2 for k,x in enumerate(v))
    print(X,v,events.total(),flush=True)
print(events)

