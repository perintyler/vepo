"""Compare loop checking to compilation of the full extension, including depth zero."""
from historyviewloops_controls import execute
from historyviewindex_factor_control import works,setup,small,literal_eval


def allchecks(where,a,b):
    code=setup(a,b)+"""#eval do
  for d in [:3] do
    for t in traces do
      for u in traces do
        let k := ViewLoop.run [t] [u] id d clock 0 SingletonTrace.enough
        let g := old id d (dispatch [t] id d clock 0)
        let w := Compile.test [t,u] g id SingletonTrace.enough
        IO.println [k.toNat,w.toNat]
"""
    rows=list(map(literal_eval,execute(where,code)))
    ts=small(a,b)[0]
    assert rows==[[works(t,u,d,[a,b])]*2 for d in range(3) for t in ts for u in ts]
    return len(rows)


def run(where,build=False):
    print(allchecks(where,0,1),"loop and direct compilations")
