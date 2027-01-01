from functools import cache
from math import comb
from itertools import combinations
from fractions import Fraction as Q
used=0
def reserve(n):
    global used
    assert used+n<=1600000
    used+=n
n=4
full=15
table=[[] for _ in range(5)]
for x in range(16):table[x.bit_count()].append(x)
def ideals(prefix):
    if len(prefix)==16:
        yield tuple(prefix)
        return
    j=len(prefix)
    if not any(prefix[j^(1<<i)] for i in range(n) if j>>i&1):
        yield from ideals(prefix+[0])
    yield from ideals(prefix+[1])
func=list(ideals([]))
assert len(func)==168
for s in range(5):
    X=table[s]
    for b in range(5):
        k=n-b
        window=[sum(int((x & ((1<<b)-1)).bit_count()<t<=(x & ((1<<b)-1)).bit_count()+k) for x in X)
                for t in range(1,n+1)]
        opt=0
        for f in func:
            reserve(len(X)*len(table[b])+3**n)
            layer=[Q(sum(f[x] for x in z),len(z)) for z in table]
            mixed=sum((layer[i+1]-layer[i])*window[i] for i in range(n))
            direct=Q(sum(f[x|m]-f[x&~m] for x in X for m in table[k]),len(table[k]))
            assert mixed==direct
            @cache
            def best(m,v):
                if m.bit_count()==k:
                    return (f[m|v]-f[v])*sum(x&~m==v for x in X)
                return min(best(m^t,v)+best(m^t,v|t) for t in (1,2,4,8) if m&t)
            val=best(full,0)
            assert val<=mixed
            opt=max(opt,val)
        assert opt==max(window)
    print("count layer",s,"sharp")
for t in (1,2,3):
    print(t,[sum(w for u,w in ((4-t,9),(t,1)) if u>=r) for r in (2,3)])
print("units",used)

