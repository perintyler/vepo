"""A cyclic unit graph realizing the two visible costs."""
from itertools import permutations
from historylong_distance_control import schedules
from historyboth_entry_control import view
from forkexit_family_control import observe


def loops():
    back=[(1,4),(4,5),(5,0)]
    return [(0,2),(2,3),(3,1)]+back,[(0,2),(2,1)]+back


def run(where,build=False):
    a,b=loops()
    assert observe(a,[0,1])==([],(3,0),None)
    assert observe(b,[0,1])==([],(2,1),None)
    count=0
    for d in range(2):
        for fresh,edges in schedules(d):
            if len(edges)>1:
                continue
            for x,y in permutations([0,1]+fresh,2):
                w=[x,x,y]
                lo=view(a+edges,w)
                assert lo==view(b+edges,w) and lo[2] is None
                count+=1
    e=[(100,0),(101,1)]
    assert view(a+e,[100,100,101])==([100,101],0,0)
    assert view(b+e,[100,100,101])==([100,101],0,1)
    print(count,"agreements, pair raw change and two-child maximal change")
