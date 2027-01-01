"""Check alternative capacities and a successful acquisition in place of an error."""
from historyviewshared_common_control import execute,literal_eval


def run(where,build=False):
    code="""#eval do
  for e in [err,a0,((.ok 1,false) : Event Nat Unit)] do
    let t := [a0,e,a1]
    let z := [a0,e]
    let g := select [t] id t cutOff
    IO.println ((List.range 5).map fun k =>
      (Compile.test [t,z] g id ⟨k,k,fun _ => 1⟩).toNat)
"""
    rows=list(map(literal_eval,execute(where,code)))
    assert rows==[[0]*5,[0,1,1,1,1],[0]*5]
    print("15 capacity decisions with failure, reacquisition and other key")
