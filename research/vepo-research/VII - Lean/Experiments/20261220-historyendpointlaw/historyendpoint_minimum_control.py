"""Compare Lean's budget with exhaustive adversarial search."""
from itertools import product
from historylosses_search_control import possible
from historyendpoint_controls import execute


def run(where,build=False):
    cases=list(product(range(1,10),range(3),range(3)))
    src="#eval do\n"+"".join(f"  IO.println (HistoryEndpoint.minimum {c} {e} {d})\n" for c,e,d in cases)
    for (c,e,d),k in zip(cases,map(int,execute(where,src)),strict=True):
        assert possible(1,c,1,c,e,d,k)
        assert not k or not possible(1,c,1,c,e,d,k-1)
    print(len(cases),"minimum budgets independently validated")
