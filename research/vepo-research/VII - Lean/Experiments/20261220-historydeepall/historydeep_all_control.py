"""Repetitions cannot amplify a change that is always downstream of both sites."""
from itertools import product
from historydeep_distance_control import fork,schedules
from historyboth_entry_control import view
from range_order_control import answer


def run(where,build=False):
    n=costs=0
    h,g=fork(3)
    for fresh,edges in schedules(2):
        for x,y in product([0,1]+fresh,repeat=2):
            for copies in [1,3,19,101]:
                w=[x]+[y]*copies
                assert view(h+edges,w)==view(g+edges,w)
                costs+=int(answer(h+edges,w)!=answer(g+edges,w))
                n+=1
    assert costs
    print(n,"repeated observations stable,",costs,"cost changes")
