"""Scan only new hit sources and compare with graph marks."""
from historyviewindex_cuts_control import execute,small,setup,views


def support(t,u,d):
    return all(not hit or v in views(t,d) for v,(_,hit) in zip(views(u,d),u))


def run(where,build=False):
    code=setup()+"""#eval do
  for d in [:3] do
    for t in traces do
      for u in traces do
        IO.println ((marks [t] [u] id d).toNat)
"""
    ts=small()[0]
    rows=list(map(int,execute(where,code)))
    assert rows==[support(t,u,d) for d in range(3) for t in ts for u in ts]
    print(len(rows),"hit source checks")
