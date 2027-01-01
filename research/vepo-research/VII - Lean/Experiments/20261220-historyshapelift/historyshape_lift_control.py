"""A repeated old entry can be needed even for a distinct input pattern."""
from itertools import permutations
from historycaps_lift_control import winner


def run(where,build=False):
    worlds=[{2:{2:0,0:3,1:1},3:{3:0,0:1,1:t},4:{4:0}} for t in [3,5]]
    a,b=worlds
    for k in (2,3):
        for w in permutations([2,3,4],k):
            assert winner(a,w)==winner(b,w)
    for h in worlds:
        for i,x in enumerate([2,2,3],5):
            h[i]={i:0}|{c:t+1 for c,t in h[x].items()}
    assert [winner(h,[5,6,7]) for h in worlds]==[(8,1),(10,0)]
    print("12 injective tests agree, three distinct children yield different winners")
