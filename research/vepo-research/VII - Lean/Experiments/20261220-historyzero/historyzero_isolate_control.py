"""Enumerate padded words and check both absence conditions."""
from itertools import product
from historyboth_entry_control import view,short,double


def run(where,build=False):
    n=single=0
    for g in [short,double,[(0,1)],[],[(1,0)]]:
        for w in product([0,1,5,6],repeat=4):
            fresh=set(w)-{0,1}
            if not fresh or len(set(w))<2:
                continue
            top,a,b=view(g,w)
            assert a is None and b is None and fresh<=set(top)
            n+=1
        assert view(g,[5,5])==([5],5,None)
        single+=1
    print(n,"mixed absences,",single,"unmixed raw fresh winners")
