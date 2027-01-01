"""Check directed transfer with strict witness sharing."""
from historybranchsupport_support_control import failures,faithful,local,signature,subsets
from historycorpusrecode_demand_control import graph
from historycapacity_systems_control import profile,transfers


def run(where,build=False):
    d={0,7}
    a={0,3,5,6,7}
    assert not failures(3,d,a) and 1 not in a
    t=[(i,False) for i in sorted(a)]+[(i,True) for i in sorted(d)]
    def test(f):
        rows=[profile(graph([t],f,k)) for k in [2,4,6,8]]
        return [transfers(x,y) for x in rows for y in rows]
    answers=test(range(8))
    count=0
    for gs in subsets(range(8)):
        ok=faithful(d,a,gs)
        assert ok==all(local(3,s,gs) for s in d)
        if ok:
            keys=[signature(s,gs) for s in range(8)]
            assert test([keys.index(k) for k in keys])==answers
            count+=1
    print(count,"transfers through sparse observations")
