"""Verify inclusion minimality on all failed inputs in a small list family."""
from historyviewcore_sequence_control import allrows,good


def run(where,build=False):
    n=0
    for x,_,r in allrows(where):
        if good(x):
            continue
        assert not good(r) and len(r)==len(set(r))
        assert all(good(r[:i]+r[i+1:]) for i in range(len(r)))
        n+=1
    print(n,"irreducible failures")
