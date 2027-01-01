"""With detour every unary continuation agrees. Two fresh tips can expose the score."""
from itertools import product
from historycut_reach_control import chains
from historyboth_entry_control import view,schedules
from range_order_control import answer


def probe(a,b):
    return [(9,a),(9,5),(10,b),(10,8),(8,7),(7,6),(6,5)]


def run(where,build=False):
    _,(hi,lo)=chains(where)
    assert [answer(g,[0,1]) for g in [hi,lo]]==[(3,1),(4,1)]
    cases=0
    for extra in schedules():
        for n in range(4):
            for w in product([0,1,5,6,7],repeat=n):
                assert view(hi+extra,w)==view(lo+extra,w)
                cases+=1
    extra=probe(0,1)
    assert [answer(g+extra,[9,10]) for g in (hi,lo)]==[(5,1),(5,5)]
    assert [view(g+extra,[9,10]) for g in (hi,lo)]==[([9,10],1,1),([9,10],5,5)]
    assert view(hi+extra[:-1],[9,10])==view(lo+extra[:-1],[9,10])
    print(cases,"unary comparisons, binary tie switched from 1 to 5, broken branch hid change")
