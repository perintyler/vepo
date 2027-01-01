from history import n,pairs
from functools import cache
F=(1<<n)-1
A=[1<<i for i in range(n)]
D=A.copy()
for i,j in sorted(pairs): A[j]|=A[i]
for i,j in sorted(pairs,reverse=True): D[i]|=D[j]
def bits(s):
    while s:
        a=s&-s
        yield a.bit_length()-1
        s-=a
def connected(s):
    while s:
        a=s&-s
        bag=0
        while a:
            bag |= a
            for i in bits(a):
                a |= (A[i]|D[i])&s
            a &= ~bag
        yield bag
        s-=bag
@cache
def ideals(s):
    if not s: return 1
    assert ideals.cache_info().currsize<100000
    cs=list(connected(s))
    if len(cs)>1:
        p=1
        for t in cs:p*=ideals(t)
        return p
    i=max(bits(s),key=lambda j:(A[j]&s).bit_count()*(D[j]&s).bit_count())
    return ideals(s&~A[i])+ideals(s&~D[i])
print([(c.bit_count(),ideals(c)) for c in connected(F)])
print(ideals(F),ideals.cache_info())
print(sorted([((F&~(A[i]|D[i])).bit_count(),i,A[i].bit_count(),D[i].bit_count()) for i in range(n)])[:20])
