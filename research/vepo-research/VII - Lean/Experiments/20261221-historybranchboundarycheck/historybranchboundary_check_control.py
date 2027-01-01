"""Every nonempty missing set meets the acquired neighborhood."""
from historybranchhierarchy_hierarchy_control import cases
from historybranchhierarchy_repairs_control import expected


def border(n,a):
    return [s^1<<j for s in sorted(a) for j in range(n)]


def run(where,build=False):
    count=0
    for d,a in cases(3):
        xs=border(3,a)
        assert len(xs)==3*len(a)
        for miss in expected(3,d,a):
            assert bool(miss)==bool(miss.intersection(xs))
            count+=1
    assert not set(border(3,{1})) & expected(3,{1},{1,0,3,5})[1]
    assert expected(3,{1},{1,0,3,5})[1]
    print(count,"boundary checks")
