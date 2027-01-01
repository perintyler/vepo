"""Splitting an optional supplier from a required key can break replay."""
from historycorpusrecode_controls import execute


def run(where,build=False):
    script="""def ts : List (List (Event Nat Unit)) := [[(.ok 0,false),(.ok 1,true)]]
def atTime : Obligation.Label Nat Unit Nat := fun q _ => q.length
def one : Cap Nat := ⟨1,1,fun _ => 1⟩
#eval Compile.test ts atTime (fun _ => 0) one
#eval Compile.test ts atTime id one
#eval Compile.test ts atTime (fun _ => 1) one
"""
    assert execute(where,script)==["true","false","true"]
    print("optional supplier split loses feasibility, renumbering works")
