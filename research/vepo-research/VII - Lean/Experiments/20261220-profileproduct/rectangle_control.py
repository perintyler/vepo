"""Independent product rank, fixed-batch minima and a strict subadditivity check."""
from itertools import product
from profile_control import subs,rank

def family(rs):
    return {frozenset(r for r in rs if r>>j&1) for j in range(2)}|{rs}

def separated(rs,b):
    return len({tuple(x in u for u in b) for x in rs})==len(rs)

def least(rs,t):
    good=[b for b in subs(t) if separated(rs,b)]
    a=set(t).intersection(*good)
    return len(a) if separated(rs,a) else None

def check():
    batches=add=principal=0
    for x,y in product(subs(range(4)),repeat=2):
        if not x or not y:
            continue
        ts,vs=family(x),family(y)
        l=least(x,ts)
        r=least(y,vs)
        full=frozenset(product(x,y))
        both={frozenset(product(t,v)) for t,v in product(ts,vs)}
        assert rank(both,full)==rank(ts,x)*rank(vs,y)
        if all(i&j in a for a in [x,y] for i,j in product(a,repeat=2)):
            assert rank(both,full)==len(ts-{frozenset()})*len(vs-{frozenset()})
            principal+=1
        if l is not None and r is not None:
            candidates=subs(both)
            batches+=len(candidates)
            assert min(len(b) for b in candidates if separated(full,b))==l+r
            add+=1
    assert batches<1000000
    print("product batches",batches,"additive cases",add,"meet closed",principal)
    pairs=[(2*k+i,2*k+j) for k in range(3) for i,j in [(0,0),(0,1),(1,1)]]
    def bits(x,y):
        return tuple(x!=i and y!=j for i,j in pairs)
    assert len({bits(x,y) for x,y in product(range(6),repeat=2)})==36
    ss=frozenset(range(6))
    probes={ss-{i} for i in ss}|{ss}
    assert least(ss,probes) is None
    assert min(len(b) for b in subs(probes) if separated(ss,b))==5
    print("two minima 5+5, 9 joint tests suffice")
    synchronized=[(x,x) for x in range(6)]
    assert len({bits(*p) for p in synchronized})==6
    print("restricted synchronous domain",len(synchronized))

if __name__=="__main__":
    check()
