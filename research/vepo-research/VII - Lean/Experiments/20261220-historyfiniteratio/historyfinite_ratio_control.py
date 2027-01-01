"""Canonical relabeling and shortened proportional words."""
from itertools import product
from math import gcd
from collections import Counter
from historyfinite_controls import execute


def tiny(w):
    c=Counter(w)
    g=gcd(*c.values())
    return [j for j,n in c.items() for _ in range(n//g)]


def run(where,build=False):
    src="""#eval encode [71,403,71,9,9]
#eval (table 3 3).length
#eval (table 0 0).length
"""
    assert execute(where,src)==["[0, 1, 0, 3, 3]","40","1"]
    total=0
    for n in range(2,8):
        for w in product([3,98,590],repeat=n):
            v=tiny(w)
            z=[v.index(x) for x in v]
            assert all(0<=i<len(v) for i in z) and [v[i] for i in z]==v
            assert len(v)>0 and all(w.count(i)*len(v)==v.count(i)*n for i in set(w))
            assert not any(all(w.count(i)*k%n==0 for i in set(w)) for k in range(1,len(v)))
            total+=1
    assert len(tiny([0,1]*11))==2
    assert len(tiny([0]*21+[1]))==22
    print(total,"proportional representatives, checked all smaller lengths")
