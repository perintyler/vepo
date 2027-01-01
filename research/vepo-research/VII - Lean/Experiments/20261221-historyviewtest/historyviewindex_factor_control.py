"""Exhaust all one-resident choices and check the positive-depth factor."""
from itertools import product
from historyviewindex_cuts_control import execute,small,setup,views,literal_eval
from historyviewindex_marks_control import support


def works(t,u,d,keys):
    seen=set(views(t,d))
    def follows(y,p):
        seq=[p[len(q)] if (q,r) in seen else None for q,r in views(y,d)]
        return seq[0] is None and all((not hit or x is not None and x==seq[i])
            and seq[i+1] in (None,x,seq[i]) for i,(x,hit) in enumerate(y))
    return any(follows(t,p) and follows(u,p) for p in product([None,*keys],repeat=3) if p[0] is None)


def compare(where,a,b):
    code=setup(a,b)+"""#eval do
  for d in [1,2] do
    for t in traces do
      for u in traces do
        IO.println ((ViewIndex.valid [t] [u] id d clock SingletonTrace.enough).toNat)
"""
    rows=list(map(int,execute(where,code)))
    ts=small(a,b)[0]
    assert rows==[works(t,u,d,[a,b]) for d in (1,2) for t in ts for u in ts]
    return len(rows)


def run(where,build=False):
    assert list(map(literal_eval,execute(where,
        "#eval [1,2].map fun d => (results d).map Bool.toNat")))==[[[1]*4,[1,0,0,0]]]
    print(compare(where,0,1),"positive-depth policies")
