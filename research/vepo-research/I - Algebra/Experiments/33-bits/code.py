"""Exact small dispatch and bit length checks. Natural logs in asymptotic formulas."""
from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import comb, log


def iid(h, support):
    # Final probabilities by sequential transitions on visited sets.
    counts=Counter({0:1})
    for _ in range(h):
        nxt=Counter()
        for mask,c in counts.items():
            for i in range(h):
                if support>>i&1:
                    nxt[mask|1<<i]+=c
        counts=nxt
    return counts


def conditional(h, support, missing):
    if missing & ~support:
        return Fraction(0)
    d,k=support.bit_count(),missing.bit_count()
    return Fraction(sum((-1)**j*comb(k,j)*(d-j)**h for j in range(k+1)),d**h)


def test(h):
    full=(1<<h)-1
    first=iid(h,full)
    need={full^seen:c for seen,c in first.items()}
    arm={}
    for s in range(1,full+1):
        second=iid(h,s)
        denom=sum(second.values())
        records=[]
        for mask,count in need.items():
            p=conditional(h,s,mask)
            assert p==Fraction(sum(c for seen,c in second.items() if seen&mask==mask),denom)
            records.append(p*Fraction(count,h**h))
        arm[s]=records
    # Sum over missing sets. The encoder selects the better arm on each.
    baseline=max(map(sum,arm.values()))
    assert baseline==sum(arm[full])
    ideal=sum(map(max,zip(*arm.values())))
    assert ideal==sum(Fraction(count,h**h)*conditional(h,m or full,m) for m,count in need.items())
    best,x,y=max((sum(map(max,zip(arm[x],arm[y]))),x,y) for x,y in combinations(arm,2))
    assert baseline<=best<=ideal
    print(h,comb(full,2),str(baseline),str(best),str(ideal),bin(x),bin(y))
    return comb(full,2)


def code_bound(h,cap):
    # One overflow message and one label per subset of size at most cap.
    ways=total=1
    for k in range(1,cap+1):
        ways=ways*(h-k+1)//k
        total+=ways
    assert ways==comb(h,cap)
    return total.bit_length()


if __name__=='__main__':
    total=sum(test(h) for h in range(2,8))
    assert total<=12000
    print('binary books',total)
    for h in (100,1000,10000,100000):
        L=log(h)
        for a in (0.5,1.0):
            k=int(h*a/L)
            B=code_bound(h,k)
            formula=h*a/L*(log(L)+1-log(a))/log(2)
            print(h,a,k,B,round(formula,2))
