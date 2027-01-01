from itertools import product
units=sum((n+1)*4**n*((n+2)*2**(n-1)+100) for n in range(1,5))+73000
assert units<=750000
def subsets(m):
    x=m
    while True:
        yield x
        if not x:break
        x=(x-1)&m

def formula(n,d,f):
    m=(1<<n)-1
    a,b=f&m,f>>n
    def scores():
        for l in range(n+1):
            for u in range(l,n+1):
                z=(1<<u)-(1<<l)
                if (a&z).bit_count()>d or (b&z).bit_count()>d:continue
                if z and (a>>(u-1)&1 or b>>l&1):continue
                yield u-l+(a&((1<<l)-1)).bit_count()+(b>>u).bit_count()
    return n+max(scores())
def study(n):
    m=(1<<n)-1
    full=m+(m<<n)
    def hit(t):
        a,b=t&m,t>>n
        return a>=b&-b if b else False
    good=[not hit(t) for t in range(full+1)]
    # All safe assignments can be completed to a cut. Distance is count of 00.
    neg={t:sum(1<<i for i in range(2*n) if not good[t|1<<i])
         for t in range(full+1) if good[t]}
    assert len(neg)==(n+2)*2**(n-1)
    for d in range(n+1):
        best=2*n
        support={t:flags for t,flags in neg.items() if t.bit_count()>=n-d}
        for f in range(full+1):
            forced={}
            for t,flags in support.items():
                forced[t&f]=forced.get(t&f,f)|flags
            # If filling all unobserved positions with ones still leaves
            # every legal negative safe, mandatory flip probes suffice.
            assert all(good[t|(full^forced[t&f])] for t in support)
            cost=max(z.bit_count() for z in forced.values())
            assert cost==formula(n,d,f),(n,d,f,cost,formula(n,d,f))
            best=min(best,cost)
        print(n,d,best)
for n in range(1,5):study(n)
assert formula(3,1,2)==6
print("counterexample 5 vs",formula(3,1,2))
print("units",units)
