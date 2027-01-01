"""Test simultaneous changes and all single flips on the same menu."""
from historybranchpool_flip_control import product,recognizes,local
from historybranchreduced_law_control import subsets


def run(where,build=False):
    count=0
    for n in range(4):
        for s,gs in product(range(2**n),subsets(range(2**n))):
            assert local(n,s,gs)==recognizes(n,s,gs)
            count+=1
    print(count,"recognition equivalences")
