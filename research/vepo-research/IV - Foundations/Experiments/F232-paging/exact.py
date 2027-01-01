from functools import cache
from itertools import combinations,product
ops=0
def step():
    global ops
    assert ops<210000
    ops+=1
def words(m,prefix=(0,)):
    if len(prefix)==m:
        yield prefix
        return
    for j in range(min(max(prefix)+2,6)):
        yield from words(m,prefix+(j,))
def faults(word,R):
    @cache
    def opt(i,store):
        if i==len(word):return 0
        a=word[i]
        if a in store:return opt(i+1,store)
        if len(store)<R:return 1+opt(i+1,store|{a})
        return 1+min(opt(i+1,(store-{y})|{a}) for y in store)
    return opt(0,frozenset())
def formula(m,q,R):
    if q==1:return 1
    a,z=divmod(m-q,q-1)
    return m-a*(R-1)-min(R-1,z)
if __name__=='__main__':
    for m in range(1,9):
        peak={}
        for W in words(m):
            q=max(W)+1
            for R in range(1,q+1):
                step()
                f=faults(W,R)
                peak[q,R]=max(peak.get((q,R),0),f)
        for (q,R),cost in peak.items():
            assert cost==formula(m,q,R)==faults(tuple(i%q for i in range(m)),R)
        print(m,len(peak),ops)
