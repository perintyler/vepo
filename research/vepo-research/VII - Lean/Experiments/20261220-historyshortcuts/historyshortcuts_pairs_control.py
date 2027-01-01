"""Verify rank gap enumeration under relabeling."""
from ast import literal_eval
from itertools import permutations
from historyshortcuts_controls import execute


def gaps(ids):
    return [(ids[i],ids[j]) for j in range(len(ids)) for i in range(j-1)]


def run(where,build=False):
    cases=[list(p) for n in range(5) for p in permutations(range(n))]
    src="""def trial (ids : List Nat) : IO Unit :=
  IO.println (HistoryShortcuts.schedule (fun i => ids[i]?.getD 999) ids.length)
#eval do
"""
    src+="".join(f"  trial {p}\n" for p in cases)
    for p,line in zip(cases,execute(where,src),strict=True):
        ps=literal_eval(line)
        assert ps==gaps(p) and len(ps)==max(len(p)-1,0)*max(len(p)-2,0)//2
    print(len(cases),"schedules including every labeling up to four sites")
