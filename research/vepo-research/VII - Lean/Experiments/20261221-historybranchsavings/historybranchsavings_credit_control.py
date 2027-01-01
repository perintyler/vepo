"""Check exact credit at fixed hit sets, and the effect of changing hits."""
from historybranchhierarchy_hierarchy_control import cases,demands
from historybranchsize_cones_control import size


def run(where,build=False):
    count=0
    for d,a in cases(3):
        for b in [False,True]:
            old=demands(3,d,b)-d
            extra=demands(3,d,b)-a
            assert len(extra)+len(old&a)==len(old)
            if len(d)==1:
                assert len(old)==size(3,next(iter(d)).bit_count())
            count+=1
    a={1,2,3}
    assert demands(2,{1},False)-a=={0}
    assert not demands(2,{1,3},False)-a
    print(count,"acquisition credits")
