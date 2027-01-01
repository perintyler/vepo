"""Enumerate all one-resident policies on each single old path."""
from historyviewinterval_depth_control import execute,literal_eval
from historyviewindex_factor_control import works,setup,small


def check(where,a,b):
    code=setup(a,b)+"""#eval do
  for t in traces do
    for u in traces do
      IO.println (depths [t] [u] id t SingletonTrace.enough)
"""
    rows=list(map(literal_eval,execute(where,code)))
    ts=small(a,b)[0]
    # Along a single old path each length has exactly one old full label.
    for (t,u),ds in zip(((t,u) for t in ts for u in ts),rows,strict=True):
        assert all((min(d,len(t)) in ds)==works(t,u,d,[a,b]) for d in range(5))
        assert not ds or ds==list(range(ds[0],ds[-1]+1))
    return len(rows)


def run(where,build=False):
    print(check(where,0,1),"scans checked at five depths")
