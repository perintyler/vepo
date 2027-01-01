"""Check fixed observations, including failures on coarser grouped keys."""
from historycorpusgroupcache_width_control import labels,menus,faithful,product
from historycorpusrecode_demand_control import graph
from historycapacity_systems_control import profile,transfers


def run(where,build=False):
    count=lost=0
    for t in product(product(range(3),[False,True]),repeat=3):
        def test(f):
            a=[profile(graph([t],f,n)) for n in (2,3,4)]
            return [transfers(x,y) for x in a for y in a]
        expected=test(range(3))
        for gs in menus([1,2],2):
            r=labels(range(3),gs)
            if faithful(t,range(3),r):
                assert test(r)==expected
                count+=1
            else:
                lost+=test(r)!=expected
    assert lost>0
    print(count,"faithful transfers,",lost,"disagreements after dropping faithfulness")
