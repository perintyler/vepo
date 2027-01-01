"""A shortfall certificate need not build the full repair."""
from historybranchbudgetrepair_controls import execute
from ast import literal_eval


def run(where,build=False):
    code="""#eval do
  for n in [3,16,32,64] do
    let s : Pattern n := fun i => decide (i.val = 0)
    let ts := HistoryBranchSize.sample s
    for mode in [none,some false,some true] do
      let p := preview mode ts 1
      IO.println (p.1.toNat :: p.2)
"""
    rows=list(map(literal_eval,execute(where,code)))
    assert rows==[[0,0,3]]*12
    print(len(rows),"two-witness shortfalls through width 64")
