"""Separate recomputation of residents from rejection."""
from historyviewloops_controls import execute
from ast import literal_eval


def run(where,build=False):
    code="""#eval do
  IO.println (Compile.policy previous (old id 0 clock) id 1)
  IO.println (resident previous records id 0 clock 0 1)
  IO.println [(ViewLoop.run previous records id 0 blur () SingletonTrace.enough).toNat,
    (ViewLoop.run previous records id 0 clock 0 SingletonTrace.enough).toNat,
    (ViewLoop.run previous [[(.error (),true)]] id 0 clock 0 SingletonTrace.enough).toNat]
"""
    rows=list(map(literal_eval,execute(where,code)))
    assert rows==[[],[0],[0,1,0]]
    print("zero-preview change, collision and failed hit",rows)
