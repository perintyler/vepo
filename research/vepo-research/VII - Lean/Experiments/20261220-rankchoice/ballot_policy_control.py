"""Exhaust small tied candidate tables and arbitrary fresh precedence bits."""
from itertools import product
from pathlib import Path
import os
import tempfile


def wins(cost,c,precedence):
    return cost[c] is not None and all(d is None or cost[c]<d or
            (cost[c]==d and (c<=i if i<2 else precedence[i-2])) for i,d in enumerate(cost))


def run(where,build=True):
    cases=changes=0
    for cost in product([None,0,1,2],repeat=5):
        nominal=min(((v,i) for i,v in enumerate(cost) if v is not None),default=None)
        for c in range(2):
            for rule in product(range(2),repeat=3):
                tied=[i for i in range(2,5) if cost[i]==cost[c]]
                expected=nominal==(cost[c],c) and all(rule[i-2] for i in tied)
                assert wins(cost,c,rule)==expected
                changes+=int(wins(cost,c,rule)!=wins(cost,c,[1,1,1]))
                cases+=1
    # Equal fresh ranks beneath the old winner are a veto.
    assert not wins((0,1,0,0,1),0,[0,0,1])
    # A changed OLD order can already reverse a tie with no fresh candidate.
    costs=[2,2]
    assert min(range(2),key=lambda i:(costs[i],i))==0
    assert min(range(2),key=lambda i:(costs[i],1-i))==1
    print(cases,"candidate policies,",changes,"fresh vetoes, reversed old order control")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="ballot-1-") as folder:
        run(Path(folder))
