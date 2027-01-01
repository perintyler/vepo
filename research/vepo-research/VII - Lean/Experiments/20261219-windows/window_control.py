"""Independent packing and deletion search on small ordered time sets."""
from itertools import product, combinations_with_replacement

SLOTS = range(3)
MASKS = range(8)
def subset(a,b):
    return (a&b)==a

def interval(m):
    return m!=5  # only 101 has a hole

def price(w,m):
    return sum(w[i] for i in SLOTS if m&(1<<i))

def labels(w,g):
    a = [0]*g
    j = 0
    if g:
        for i,x in enumerate(w):
            for _ in range(x):
                a[j%g] |= 1<<i
                j += 1
    return a

def systems():
    count = failures = 0
    for fam in range(256):
        bad = {i for i in MASKS if fam&(1<<i)}
        if any(subset(i,j) and j not in bad for i in bad for j in MASKS):
            continue
        base = {i for i in bad if not any(j!=i and subset(j,i) for j in bad)}
        ok = True
        for w in product(range(4),repeat=3):
            for g in range(5):
                if all(price(w,m)>=g for m in bad):
                    if any(7^a in bad for a in labels(w,g)):
                        if g==2:
                            ok = False
                        assert not all(map(interval,base))
                count += 1
        assert ok==all(map(interval,base))
        failures += int(not ok)
    print("systems, weights and quotas",count,"systems failing at two",failures)
    # One task can use slot zero or two. Two single-slot plans exist.
    assert labels((1,1,1),2)==[5,2]
    assert all(m&5 for m in (1,4)) and not (1&4)

def packs(plans,w,g):
    for group in combinations_with_replacement(plans,g):
        if all(sum(bool(x&(1<<i)) for x in group)<=w[i] for i in SLOTS):
            return True
    return False

def test():
    count = 0
    for eq,p,q in product((False,True),MASKS,MASKS):
        if not interval(p) or not interval(q):
            continue
        plans = {(1<<i)|(1<<j) for i,j in product(SLOTS,repeat=2)
                 if i<=j and (i==j or not eq) and p&(1<<i) and q&(1<<j)}
        def bridge(a,b):
            return sum(1<<i for i in SLOTS if a&((2<<i)-1) and b>>i)
        cuts = {p,q,bridge(p,q)}
        if eq:
            cuts.add(bridge(q,p))
        loss = {e for e in MASKS if all(m&e for m in plans)}
        for w in product(range(3),repeat=3):
            stop = min(price(w,e) for e in loss)
            assert stop==min(price(w,e) for e in cuts)
            for g in range(4):
                assert (stop>=g)==packs(plans,w,g)
                assert (stop>=g)==all(any(subset(m,c) for m in plans) for c in labels(w,g))
                count += 1
    print("window instances",count)

if __name__=="__main__":
    systems()
    test()
