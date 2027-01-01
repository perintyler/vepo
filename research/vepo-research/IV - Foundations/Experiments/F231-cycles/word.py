from itertools import product
from functools import cache
ops=0
def step(n=1):
    global ops
    assert ops+n<=121000
    ops+=n
def words(n,prefix=(0,)):
    if len(prefix)==n:
        yield prefix
        return
    for i in range(min(4,max(prefix)+2)):
        if i!=prefix[-1]:yield from words(n,prefix+(i,))
def test(W,R):
    @cache
    def assign(i,ends):
        if i==len(W):return 0
        return min((W[i]!=x)+assign(i+1,tuple(sorted(ends[:j]+(W[i],)+ends[j+1:]))) for j,x in enumerate(ends))
    @cache
    def paging(i,store):
        if i==len(W):return 0
        x=W[i]
        if x in store:return paging(i+1,store)
        if len(store)<R:return 1+paging(i+1,store|{x})
        return 1+min(paging(i+1,(store-{y})|{x}) for y in store)
    value=paging(0,frozenset())
    assert value==assign(0,(-1,)*R)
    return value
for n in range(2,9):
    peak={}
    for W in words(n):
        q=max(W)+1
        for R in range(1,q+1):
            step()
            cost=test(W,R)
            peak[q,R]=max(cost,peak.get((q,R),0))
    print(n,sorted(peak.items()),ops)
