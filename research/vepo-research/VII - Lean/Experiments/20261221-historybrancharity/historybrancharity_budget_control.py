"""Evaluate the binary witness and parent list bounds from Lean."""
from ast import literal_eval
from historybrancharity_controls import execute


def run(where,build=False):
    code="""#eval do
  for n in [1:10] do
    IO.println [n,((add (n+1)).parents (n+3)).length,(readWord (⟨0,Nat.zero_lt_succ n⟩ : Fin (n+1))).length]
"""
    assert list(map(literal_eval,execute(where,code)))==[[n,2,4] for n in range(1,10)]
    print("nine binary parent and word lengths")
