"""Violating the sparse promise can fool the five-attempt strategy."""
from historytwoparents_strategy_control import check
from historytwoparents_game_control import answer


def run(where,build=False):
    ids=[4,3,2,1,0]
    a,b,c,d,e=ids
    g=list(zip(ids,ids[1:]))+[(a,e)]
    h=g+[(a,c)]
    assert answer(g,[a,c])!=answer(h,[a,c])
    assert [y for x,y in h if x==a]==[b,e,c]
    assert check(where,ids,[g,h],True)==[5]*4
    print("Third outgoing parent hides a changed edge under the restricted tester")
