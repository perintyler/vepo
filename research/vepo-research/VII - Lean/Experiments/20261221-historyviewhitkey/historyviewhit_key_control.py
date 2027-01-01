"""A new hit requires an old acquisition, and at positive depth an old hit."""
from ast import literal_eval
from historyviewhit_controls import execute
from historyviewindex_factor_control import setup,small


def witness(where,a,b):
    code="open Cache.ViewReset\n"+setup(a,b)+"""#eval do
  for d in [:3] do
    for t in traces do
      for u in traces do
        IO.println (ViewInterval.accepts [t] [u] id t SingletonTrace.enough d).toNat
"""
    rows=iter(map(int,execute(where,code)))
    ts=small(a,b)[0]
    count=0
    for d in range(3):
        for t in ts:
            legacy={x for x,h in t if x is not None and (d==0 or h)}
            for u in ts:
                if next(rows):
                    assert all(x in legacy for x,h in u if h)
                    count+=1
    assert next(rows,None) is None and count
    return count


def run(where,build=False):
    print(witness(where,0,1),"accepted extensions with old witnesses out of 5547")
