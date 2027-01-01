"""Run first-match numbering on selected query comparisons."""
from historycorpusqueries_controls import execute
from ast import literal_eval


def run(where,build=False):
    code="""def oneHit : List (List (Event Nat Unit)) :=
  [[(.ok 0,false),(.ok 0,true),(.ok 1,false),(.ok 2,false)]]
def obs (x q : Nat) := x==q+1
def same (x y q : Nat) := obs x q==obs y q
#eval do
  for qs in [[],[0],[1],[0,1],[1,0,0]] do
    IO.println ((Support.entries oneHit).map (number oneHit (reads obs qs same)))
"""
    lines=execute(where,code)
    assert list(map(literal_eval,lines))==[[0,0,0,0],[0,0,1,0],[0,0,0,1],[0,0,1,1],[0,0,1,1]]
    print("five selected query lists, both coordinates required")
