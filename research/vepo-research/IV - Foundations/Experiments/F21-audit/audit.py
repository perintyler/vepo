"""Deterministic checks of the pair audit law. No external packages."""
from fractions import Fraction as Q
from itertools import combinations, product
from collections import Counter
from math import comb

if not __debug__:
    raise RuntimeError
used=Counter()


def tick(kind):
    if used.total()>=100000:
        raise RuntimeError("aggregate cap")
    used[kind]+=1


def bits(mask):
    while mask:
        yield mask & -mask
        mask &= mask-1


def exhaustive():
    # All depth-two trees on three items, including arbitrary repeats and
    # empty probes. Multiple-positive branches do not affect singleton cost.
    # Return exactly observed positives to maximize pair success.
    pool=7
    for a,z in product(range(8),repeat=2):
        tick("skeleton")
        if a|z!=pool:
            continue
        for suffix in product(range(8),repeat=a.bit_count()):
            tick("policy")
            tails=dict(zip(bits(a),suffix))
            tails[0]=z

            def observe(f):
                tick("trace")
                last=tails.get(a&f,0)
                return a|last, a.bit_count()+last.bit_count()

            views={i:observe(i) for i in bits(pool)}
            failures=0
            for i,j in combinations(bits(pool),2):
                seen,_=observe(i|j)
                miss=bool((i|j)&~seen)
                assert int(miss)==(not views[i][0]&j)+(not views[j][0]&i)
                assert not miss or bool(a&i)!=bool(a&j)
                failures+=miss
            assert 9-sum(m.bit_count() for m,_ in views.values())==failures
            assert 9-sum(cost for _,cost in views.values())<=failures


def partitions(pool,k):
    tick("node")
    if not pool:
        yield ()
    elif k:
        sub=pool
        while sub:
            tick("subset")
            if sub & (pool & -pool):
                for rest in partitions(pool^sub,k-1):
                    yield (sub,)+rest
            sub=(sub-1)&pool


def balanced(n,k):
    q,r=divmod(n,k)
    return comb(n,2)-(k-r)*comb(q,2)-r*comb(q+1,2)


def layouts():
    for n in range(1,8):
        for k in range(1,n+1):
            blocks=[]
            best=-1
            for p in partitions((1<<n)-1,k):
                tick("partition")
                sep=sum(i.bit_count()*j.bit_count() for i,j in combinations(p,2))
                if sep>best:
                    best,blocks=sep,[]
                if sep==best:
                    blocks.append(p)
            assert best==balanced(n,k)
            for i,j in combinations(bits((1<<n)-1),2):
                tick("pair")
                count=sum(not any(m&i and m&j for m in p) for p in blocks)
                assert count*comb(n,2)==best*len(blocks)
    print("balanced n=1..7")


def audit(orders,epsilon):
    # Implement selective audits with ONE common uniform threshold. Enumerate
    # its intervals and run every input on that deterministic policy.
    pool=sum(orders[0])
    pairs=list(combinations(bits(pool),2))
    sep={i|j:Q(sum(not any(m&i and m&j for m in p) for p in orders),len(orders))
         for i,j in pairs}
    skip={ij:min(Q(1),epsilon/v) if v else Q(0) for ij,v in sep.items()}
    cuts=sorted(set(skip.values())|{Q(0),Q(1)})
    failure=Counter()
    cost=Q()
    for p in orders:
        assert sum(p)==pool and sum(x.bit_count() for x in p)==pool.bit_count()
        for l,r in zip(cuts,cuts[1:]):
            prob=(r-l)/len(orders)
            for f in [0,*bits(pool),*sep]:
                tick("run")
                seen=pos=0
                first=0
                for m in p:
                    tick("call-slot")
                    actual=m
                    if first:
                        actual=sum(j for j in bits(m) if l>=skip[first|j])
                    seen |= actual
                    pos |= actual&f
                    if not first and pos.bit_count()==1:
                        first=pos
                    if pos.bit_count()==2:
                        break
                if f.bit_count()<2:
                    assert pos==f
                    if f:
                        cost+=prob*seen.bit_count()
                elif pos!=f:
                    failure[f]+=prob
    for ij,v in sep.items():
        assert failure[ij]==min(v,epsilon)
    assert pool.bit_count()**2-cost==sum(failure.values())
    return cost


if __name__=="__main__":
    exhaustive()
    print("three paths",used)
    layouts()
    for e in [Q(0),Q(1,4),Q(1,2),Q(3,4),Q(1)]:
        c=audit([(3,12),(5,10)],e)
        assert c==16-2*e-4*min(e,Q(1,2))
        print("square",e,c)
    for b in range(2,7):
        eligible=[p for p in partitions(63,b) if all(m<8 or m%8==0 for m in p)]
        best=min(sum(comb(m.bit_count(),2) for m in p) for p in eligible)
        # Sample uniformly among all maximum-separation partitions.
        orders=[p for p in eligible if sum(comb(m.bit_count(),2) for m in p)==best]
        q=Q(6-best,6)
        assert q==[0,Q(1,3),Q(2,3),Q(5,6),1][b-2]
        for e in [Q(0),Q(1,4),Q(1,2),Q(3,4),Q(1)]:
            c=audit(orders,e)
            assert c==36-9*e-6*min(e,q)
            print("two triples",b,e,c)
    print(used,used.total())

