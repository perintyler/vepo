"""Use disposable Vepo ranks to vary the identity of the acquired key."""
from historybranchraw_native_control import project
from historycoldguard_law_control import feasible,guard


def run(where,build=False):
    order,_=project()
    count=0
    for x in order[:5]:
        old=[((0,1,2),((x,False),(x,True)))]
        assert feasible(old,1)
        for y in [*order[:5],None]:
            for labels,ok in [((0,1),x==y),((0,3),True),((1,2),False)]:
                extra=[(labels,((y,False),))]
                assert guard(old,extra)==feasible(old+extra,1)==ok
                count+=1
    print(count,"rank-based singleton tests with synthetic labels")
