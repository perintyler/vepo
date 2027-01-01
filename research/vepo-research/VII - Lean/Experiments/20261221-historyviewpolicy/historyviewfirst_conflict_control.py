"""Vary both capacity bounds in a common-prefix collision."""
from historyviewfirst_early_control import execute,literal_eval


def run(where,build=False):
    code="""#eval do
  for m in [:3] do
    for b in [:4] do
      let c : Cap Nat := ⟨m,b,fun k => k+1⟩
      let test := fun us => (testAny [ViewFirst.pair] us id ViewFirst.pair c).toNat
      IO.println [test [extra 0],test [extra 1],test [extra 0,extra 1]]
"""
    rows=list(map(literal_eval,execute(where,code)))
    assert rows==[[m>0 and b>0,m>0 and b>=2,m>=2 and b>=3] for m in range(3) for b in range(4)]
    print(len(rows),"capacity triples")
