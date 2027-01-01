"""Recoding both partitions preserves sample validation."""
from historyviewstatic_route_control import static,queries,product,subsets
from historyviewfocus_narrow_control import adequate


def run(where,build=False):
    a,b=map(static,[queries(True),queries(False)])
    count=0
    for f,g,m,xs in product(a,b,range(16),list(subsets(4))):
        r=tuple(x+9 for x in f)
        s=tuple(-3-x for x in g)
        assert adequate(xs,f,g,m)==adequate(xs,r,s,m)
        count+=1
    assert not adequate([1,3],(0,0,0,0),(0,1,1,1),2)
    assert adequate([1,3],(0,0,0,0),(0,0,0,0),2)
    print(count,"relabelings and a noninjective failure")
