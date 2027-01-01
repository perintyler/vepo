"""Check single-path scans against exhaustive residents, including infeasible old traces."""
from historyviewfirst_controls import execute
from historyviewindex_factor_control import setup,works,small


def compare(where,a,b):
    code=setup(a,b)+"""#eval do
  for t in traces do
    for u in traces do
      IO.println (testAny [t] [u] id t SingletonTrace.enough).toNat
"""
    rows=list(map(int,execute(where,code)))
    ts=small(a,b)[0]
    assert rows==[any(works(t,u,d,[a,b]) for d in range(len(t)+1)) for t in ts for u in ts]
    return len(rows)


def run(where,build=False):
    print(compare(where,0,1),"any-depth decisions")
