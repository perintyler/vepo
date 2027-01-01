"""Separate shortfall, old capacity failure and a forbidden acquisition."""
from historycoldrepair_controls import execute
from ast import literal_eval


def run(where,build=False):
    code="""#eval do
  for g in [hidden,shown] do
    for b in [0,1,2] do
      let k : Pattern 1 → Nat := HistoryGroupPanel.pack
      let cap : Cap Nat := ⟨0,0,fun _ => 1⟩
      let m := some false
      let v := (conflict m tiny g k b).map k
      IO.println [(HistoryBranchRepair.solve m tiny b).1.toNat,
        (accept m tiny g k SingletonTrace.enough b).toNat,(accept m tiny g k cap b).toNat,
        Option.getD v 2]
"""
    rows=list(map(literal_eval,execute(where,code)))
    assert rows==[[0,0,0,1],[1,0,0,1],[1,0,0,1],[0,0,0,2],[1,1,0,2],[1,1,0,2]]
    print(rows)
