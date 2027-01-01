from round_plan import schedule
from pair_gate import optimize
from fractions import Fraction as Q
from functools import cache
from itertools import combinations
from random import Random
used=0
def charge(q=1):
    global used
    assert used+q<=880000
    used+=q
def optimal(n,P,limit,w):
    # Build round classes backwards from an unknown omitted root.
    full=(1<<n)-1
    bits=[1<<i for i in range(n)]
    @cache
    def dp(known,slots):
        if known==full:return 0
        outside=[b for b in bits if not b&known]
        if len(outside)>slots*P:return sum(w)+1
        least={v:min(w[v|j] for j in bits if j&known) for v in outside}
        res=sum(w)+1
        for size in range(max(1,len(outside)-(slots-1)*P),min(len(outside),P)+1):
            for group in combinations(outside,size):
                charge()
                res=min(res,sum(least[i] for i in group)+dp(known|sum(group),slots-1))
        return res
    return sum(w[b] for b in bits)+min(dp(b,limit)-w[b] for b in bits)

def verify(n,w,P,limit):
    counts=tuple((x,c) for x,c in enumerate(w) if c)
    p=schedule(n,counts,workers=P,limit=limit)
    base=optimize(n,counts)
    assert p.optimal_sequential_risk==base.risk<=p.risk<=base.fixed_risk
    if p.original_rounds<=limit:assert p.risk==base.risk
    assert len(p.batches)<=limit
    loss=0
    root=p.parent.index(None)
    for row,c in enumerate(w):
        charge(n)
        skip=root
        seen=0
        for group in p.batches:
            query=sum(1<<(root if i==skip else i) for i in group)
            assert 0<len(group)<=P and len(group)==query.bit_count() and seen&query==0
            was_empty=seen&row==0
            seen|=query
            if was_empty and (row&seen).bit_count()==1:
                skip=p.parent[(row&seen).bit_length()-1]
        assert seen==(1<<n)-1-(1<<skip)
        if (seen&row).bit_count()==1:loss+=c
    assert p.risk==Q(loss,sum(w))
    opt=optimal(n,P,limit,w)
    assert base.risk<=Q(opt,sum(w))<=p.risk
    return int(p.original_rounds>limit),loss-opt

rng=Random(348)
tested=repaired=gap=0
first=None
for n in range(2,9):
    for s in range(3):
        w=[rng.randrange(5) if x.bit_count()<=2 else 0 for x in range(1<<n)]
        if s==0:
            w=[int(x.bit_count()==2 and (x//(x&-x))!=3) for x in range(1<<n)]
            w[1]=n
        for P in range(1,n):
            for b in sorted({(n-2)//P+1,n-1}):
                a,d=verify(n,w,P,b)
                tested+=1
                repaired+=a
                gap+=int(d>0)
                if d>0 and first is None:first=(n,P,b,w,d)
    print(n,tested,repaired,gap,used)
print("first",first)
print("units",used)

