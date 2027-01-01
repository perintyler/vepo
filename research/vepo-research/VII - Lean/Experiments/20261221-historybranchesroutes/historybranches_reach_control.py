"""Reachability stays fixed for every shortcut pattern."""
from historybranches_structure_control import families,distances


def run(where,build=False):
    count=0
    for n,bits,g in families(8):
        for x in range(n+2):
            r=distances(g,x)
            assert set(r)==({1} if x==1 else {x,0,1})
            if x>=2:
                assert r[1]==2-int(bits[x-2])
            count+=1
    print(count,"reachable sets")
