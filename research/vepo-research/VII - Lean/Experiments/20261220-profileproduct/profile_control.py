"""All response domains with up to three labeled tests. Exact rational rank."""
from itertools import combinations
from fractions import Fraction
from collections import Counter

def subs(s):
    return [frozenset(t) for n in range(len(s)+1) for t in combinations(s,n)]

def rank(cols,rows):
    piv={}
    for u in cols:
        v=[Fraction(int(x in u)) for x in rows]
        for i in range(len(v)):
            if v[i]:
                if i not in piv:
                    piv[i]=[c/v[i] for c in v]
                    break
                v=[a-v[i]*b for a,b in zip(v,piv[i])]
    return len(piv)

def verify(rs,m,tally):
    tests={frozenset(r for r in rs if r>>j&1) for j in range(m)}
    live=tests-{frozenset()}
    closed=all(x&y in rs for x in rs for y in rs)
    principal=all(any(all(t<=u for u in tests if x in u) for x in t) for t in live)
    def inter(us):
        out=rs
        for u in us:
            out=out&u
        return out
    core={t for t in live if t!=inter(u for u in tests if t<u)}
    private={t for t in live if any(all((x in u)==(y in u) for u in tests-{t})
                                    for x in t for y in rs-t)}
    assert private<=core
    batches=subs(tests)
    def separates(b):
        return all(any((x in u)!=(y in u) for u in b) for x,y in combinations(rs,2))
    separating=[b for b in batches if separates(b)]
    assert all((core<=b)==all(t==inter(u for u in b if t<=u) for t in live) for b in batches)
    assert all(core<=b for b in separating)==(core==private)
    assert set(tests).intersection(*separating)==private
    assert separates(private)==any(all(b<=c for c in separating) for b in separating)
    if closed:
        assert principal and core==private
    iso=all(not s or any(sum(x in t for t in s)==1 for x in rs) for s in subs(live))
    if principal:
        assert iso
    r=rank(tests,rs)
    if iso:
        assert r==len(live)
    if rs:
        affine=rank(tests|{rs},rs)-1
        if closed:
            assert affine==len(live-{rs})
    tally["families"]+=1
    tally["closed"]+=closed
    tally["batches"]+=len(batches)
    tally["strict"]+=separates(private) and private!=core
    tally["independent without isolation"]+=not iso and r==len(live)
    tally["private without closure"]+=not closed and core==private

if __name__=="__main__":
    tally=Counter()
    for m in range(4):
        for rs in subs(range(1<<m)):
            verify(rs,m,tally)
    assert tally["strict"] and tally["independent without isolation"]
    print(sorted(tally.items()))
