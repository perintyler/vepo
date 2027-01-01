"""Depth-dependent support at ample capacity, with a zero-only extra request."""
from historyviewsplit_past_control import literal_eval,execute,product


def run(where,build=False):
    code="""def two : Cap Nat := ⟨2,2,fun _ => 1⟩
def record (i j : Nat) : List (Event Nat Unit) := [(.ok i,false),(.ok j,false)]
#eval do
  for i in [:2] do
    for j in [:2] do
      for k in [:2] do
        for l in [:2] do
          for x in [:2] do
            let t := record i j
            let u : List (Event Nat Unit) := record k l ++ [((Except.ok x : Except Unit Nat),true)]
            for f in [id,fun _ : Nat => 0] do
              IO.println ((List.range 4).map fun d =>
                (ViewInterval.accepts [t] [u] f t two d).toNat)
"""
    rows=list(map(literal_eval,execute(where,code)))
    expected=[]
    for i,j,k,l,x in product(range(2),repeat=5):
        expected.extend([[(i,j)==(k,l) and x in (k,l),0,0,0],[1,0,0,0]])
    assert rows==expected
    print(len(rows)*4,"ample-room extension tests")
