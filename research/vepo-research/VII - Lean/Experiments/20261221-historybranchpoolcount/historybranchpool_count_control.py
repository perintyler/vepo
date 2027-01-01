"""Enumerate all groups and test minimum answer counts."""
from historybranchpool_flip_control import recognizes
from historybranchreduced_law_control import subsets


def run(where,build=False):
    count=0
    for n in range(5):
        menus=subsets(range(1,2**n))
        for s in range(2**n):
            m=next(len(gs) for gs in menus if recognizes(n,s,gs))
            assert m==s.bit_count()+(s!=2**n-1)
            count+=1
    print(count,"target minima")
