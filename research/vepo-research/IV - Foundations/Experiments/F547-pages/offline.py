from functools import cache
from itertools import product
def layouts(U):
    if not U:
        yield ()
        return
    for j in U[1:]:
        yield from (((U[0],j),)+q for q in layouts(tuple(k for k in U[1:] if k!=j)))
def cost(d,L,pages):
    def flag(t):
        return any(((t>>(2*L*h+i))&1) and ((t>>(2*L*h+L))&((2<<i)-1))
                   for h in range(d) for i in range(L))
    # Direct decision tree on negative continuations via forced and free sites.
    m=2*d*L
    allbits=(1<<m)-1
    masks=[(1<<a)|(1<<b) for a,b in pages]
    @cache
    def depth(unread,ones):
        if flag(ones) or not flag(ones|unread):return 0
        return 1+min(max(depth(unread^row,ones|t) for t in (0,1<<j,1<<i,row))
                     for (i,j),row in zip(pages,masks) if row&unread)
    D=depth(allbits,0)
    witnesses=[]
    for cuts in product((0,1),repeat=d):
        S=sum((((1<<L)-(1<<i))|(((2<<i)-1)<<L))<<(2*L*h)
              for h,i in enumerate(cuts))
        witnesses.append(sum(bool(p&S) for p in masks))
    assert D>=max(witnesses)>=d*(L//2+1)
    return D
# For four two-bit pages each of the 5^4 states tries a total
# of at most 4*4*5^3 branches across all states.
units=2*105*(5**4+4*4*5**3+4*4)
assert units<=750000
for d,L in ((1,4),(2,2)):
    costs=[cost(d,L,q) for q in layouts(tuple(range(8)))]
    assert min(costs)==d*(L//2+1)
    print(d,L,{v:costs.count(v) for v in sorted(set(costs))})
print("units",units)
