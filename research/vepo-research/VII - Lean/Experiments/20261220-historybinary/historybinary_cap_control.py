"""Caps below two and skew profiles at and above two."""
from historyinterface_cap_control import project


def run(where,build=False):
    trials=0
    for k in range(5):
        for n in range(1,18):
            q=project([[0]+[1]*n],k)
            assert bool(q)==(k>=2)
            if k>=2:
                assert max(map(sum,q))==n+1
            trials+=1
    print(trials,"capped skew examples")
