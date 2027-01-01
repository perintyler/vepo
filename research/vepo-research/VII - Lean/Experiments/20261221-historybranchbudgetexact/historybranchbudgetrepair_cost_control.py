"""Independently test the decision against every possible extension at width two."""
from itertools import combinations
from historybranchbudgetrepair_steps_control import outputs
from historybranchsupport_support_control import failures
from historybranchcorpus_raw_control import support


def accepts(d,a,i):
    return not failures(2,d,a) if i==0 else support(2,d,a,i==2)


def run(where,build=False):
    count=0
    for n,d,a,rows in outputs(where,2,[0,1,2,3,4]):
        if n!=2:
            continue
        free=set(range(4))-a
        for b,row in enumerate(rows):
            for i,(ok,*xs) in enumerate(row):
                valid=[set(y) for k in range(5) for y in combinations(free,k)
                       if accepts(d,a.union(y),i)]
                assert bool(valid) and all(set(xs)<=y for y in valid)
                assert ok==any(len(y)<=b for y in valid)
                if ok:
                    assert set(xs) in valid and len(xs)<=b
                else:
                    assert len(set(xs))==b+1
                count+=1
    print(count,"exhaustive feasibility and minimality checks")
