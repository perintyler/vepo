from functools import cache
from fractions import Fraction
from math import inf

from policy import plan
from portfolio import Refused

charge = 21000
def reserve(n=1):
    global charge
    if charge + n > 150000:
        raise RuntimeError("aggregate bound")
    charge += n


def compare(legal, weights, sparse, budgets):
    n=len(weights)-1
    # Any-history decision tree, including overlaps and repeated inspections.
    # Full mode has all possible arbitrary labels with a uniform prior.
    possible=tuple([0]+[1<<i for i in range(n)]) if sparse else tuple(range(1<<n))
    mass=dict(zip(possible,weights if sparse else [1]*len(possible)))

    @cache
    def oracle(states, slots):
        reserve()
        if len(states)==1:
            return 0
        if not slots:
            return inf
        best=inf
        for m in legal:
            if not m:
                continue
            classes={}
            for f in states:
                classes.setdefault(m&f,[]).append(f)
            price=2 if m in (1,2,4,8,16,32) else 3+bin(m).count("1")
            best=min(best,price*sum(mass[s] for s in states)
                     +sum(oracle(tuple(ss),slots-1) for ss in classes.values()))
        return best

    output=[]
    for b in budgets:
        reserve(1+(1<<n)*(b+1))
        truth=oracle(possible,b)
        try:
            p=plan(legal,b,weights,one_fault=sparse)
        except Refused:
            assert truth==inf
            output.append(None)
            continue
        assert truth!=inf and p.expected_calls==n+Fraction(truth,sum(mass.values()))
        assert len(p.probes)<=b
        output.append(int(p.expected_calls*sum(mass.values())))
    return output


if __name__=="__main__":
    assert __debug__
    cases=0
    for code in range(16):
        family=[0,1,2,4]+[m for i,m in enumerate([3,5,6,7]) if code & (1<<i)]
        if 7 in family and len(family)<8:
            continue
        for w in ([1]*4,[0,1,0,7],[5,0,0,0],[1,1,2,3]):
            compare(family,w,True,range(4))
            cases+=4
        compare(family,[1]*4,False,range(4))
        cases+=4
    print("n=3 matched",cases)
    groups=[m for m in range(64) if m<8 or m%8==0]
    for w in ([1]*7,[1,7,0,0,1,0,2],[1,0,0,0,0,0,0]):
        print("matched",w,compare(groups,w,True,range(2,7)))
    print("aggregate including reserves",charge)

