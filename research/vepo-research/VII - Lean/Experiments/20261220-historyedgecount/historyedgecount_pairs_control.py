"""Enumerate directed pairs from Lean, including empty and sparse inputs."""
from ast import literal_eval
from itertools import permutations
from historyedgecount_controls import execute


def run(where,build=False):
    cases=[list(range(n)) for n in range(13)]+[[5,1,17,4]]
    src="#eval do\n"+"".join(f"  IO.println (HistoryEdgeCount.pairs {ids})\n" for ids in cases)
    for ids,line in zip(cases,execute(where,src),strict=True):
        ps=literal_eval(line)
        assert ps==list(permutations(ids,2))
    print(len(cases),"directed schedules")
