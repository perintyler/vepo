"""Normalize multiplicities and check winner ties by ID."""
from historyaliases_roots_control import assignments
from historyacyclic_image_control import dags
from historyboth_entry_control import view
from math import gcd
from collections import Counter


def run(where,build=False):
    count=0
    for old,v,e in assignments():
        f=Counter(old)
        g=gcd(*f.values())
        for k in [1,2,3]:
            w=[x for x in f for _ in range(k*(f[x]//g))]
            for h in dags():
                assert view(h+e,v)[1]==view(h,w)[1]
                count+=1
    print(count,"winner comparisons at proportional multiplicities")
