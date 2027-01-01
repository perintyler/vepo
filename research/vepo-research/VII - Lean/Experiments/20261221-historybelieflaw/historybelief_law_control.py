"""Changing the error alphabet changes the optimum preview."""
from historybelief_union_control import language,game


def run(where,build=False):
    cap=(1,0,(0,0))
    total=0
    for n in range(7):
        with_errors=language(cap,(0,1),n)
        successes=language(cap,(0,1),n,False)
        for d in range(n+2):
            assert game(with_errors,d,cap)==(n<=d+2)
            assert game(successes,d,cap)==(n<=2 or d>=1)
            total+=2
    print(total,"paired alphabet and preview checks")
