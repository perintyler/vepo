"""Compare uniform residents with depth-specific recompilation."""
from historyviewshared_common_control import execute,literal_eval


def run(where,build=False):
    code="""#eval do
  let ts := [mainTrace,[a0,err]]
  let p := joint ts [] id mainTrace SingletonTrace.enough
  for d in [:5] do
    let g := select ts id mainTrace (fun _ _ => d)
    let fresh := Compile.policy ts g id
    IO.println [p (g [a0,err] []),fresh (g [a0,err] [])]
"""
    rows=list(map(literal_eval,execute(where,code)))
    assert rows==[[[0],[0]]]+[[[0],[]]]*4
    print("five policy probes including four strict retentions")
