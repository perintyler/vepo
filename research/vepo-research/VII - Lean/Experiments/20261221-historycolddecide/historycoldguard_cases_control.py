"""Probe pre and post conflicts, failed observations and key aliases."""
from ast import literal_eval
from historycoldguard_controls import execute


def run(where,build=False):
    code="""#eval do
  for g in [SingletonTrace.left,SingletonTrace.right] do
    for f in [id,(fun _ : Nat => 0)] do
      let rs : List (Except Unit Nat) := [.ok 0,.ok 1,.error ()]
      IO.println (rs.map fun r => (allows source [r] g f).toNat)
      IO.println (rs.map fun r => (Compile.test (augmented source [r]) g f enough).toNat)
"""
    rows=list(map(literal_eval,execute(where,code)))
    assert rows==[[0,0,0]]*4+[[1,0,0]]*2+[[1,1,0]]*2
    print("initial, terminal, failed and alias decisions",rows)
