"""Check the disjoint departure argument on all small schedules."""
from historylong_distance_control import schedules
from itertools import product
from range_order_control import answer


def roots(k):
    left=[0,*range(3,k+2),2]
    right=[1,*range(40,40+k-1),2]
    h=list(zip(left,left[1:]))+list(zip(right,right[1:]))
    return h,h+[(0,left[2])]


def run(where,build=False):
    n=tight=0
    h,_=roots(3)
    for fresh,edges in schedules(3):
        for w in product([0,1]+fresh,repeat=2):
            win=answer(h+edges,list(w))
            if win is None:
                continue
            s,c=win
            if c in fresh+[0,1]:
                assert s<=3
                tight+=int(s==3)
                n+=1
    assert tight
    print(n,"rival winners,",tight,"at the full fresh count")
