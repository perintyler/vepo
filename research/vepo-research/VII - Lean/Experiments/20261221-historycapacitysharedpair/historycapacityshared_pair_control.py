"""Evaluate both the proof labels and ordinary preview on the same corpus."""
from historycapacityshared_controls import execute
from ast import literal_eval


def run(where,build=False):
    script="""open Cache.Compile
#eval do
  let cs : List (Cap Nat) := [⟨2,0,fun _ => 0⟩,⟨1,0,fun _ => 0⟩,splitCost]
  for c in cs do
    for fine in [false,true] do
      IO.println [(Compile.test sample (label fine) id c).toNat,
        (Compile.preview sample id fine.toNat c).toNat]
"""
    rows=list(map(literal_eval,execute(where,script)))
    assert rows==[[i,i] for i in [1,1,0,0,0,1]]
    print(len(rows),"paired label and preview examples")
