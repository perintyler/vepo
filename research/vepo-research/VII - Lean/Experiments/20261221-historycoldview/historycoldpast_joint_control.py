"""Check that the policy test factors when the encoded prefix is visible."""
from ast import literal_eval
from historycoldpast_controls import execute


def run(where,build=False):
    code="""local instance : DecidableEq (Except Unit Nat) := by
  intro x y
  cases x <;> cases y <;> simp <;> infer_instance
#eval do
  for d in [:4] do
    let g : Label (HistoryBranchPool.Pattern 1) Unit (View Nat Unit) :=
      observe HistoryGroupPanel.pack d
    for b in [:3] do
      IO.println ([none,some false,some true].map fun m =>
        (HistoryColdRepair.accept m HistoryColdRepair.tiny g HistoryGroupPanel.pack
          SingletonTrace.enough b).toNat)
"""
    rows=list(map(literal_eval,execute(where,code)))
    assert rows==[[0]*3,[1]*3,[1]*3]*4
    print("36 policy decisions at four depths")
