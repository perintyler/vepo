"""Test the first matching occurrence and fallback numbering."""
from historycorpusnumber_controls import execute
from itertools import product
from ast import literal_eval


def run(where,build=False):
    code="""def entry (x : Nat) : Event Nat Unit :=
  (if x/2<3 then .ok (x/2) else .error (),x%2==1)
def agrees (x y : Nat) := x%2==y%2
#eval do
  for a in [:8] do
    for b in [:8] do
      for c in [:8] do
        let ts := [[entry a],[entry b,entry c]]
        IO.println (hits ts,(Support.entries ts).map (number ts agrees))
"""
    lines=execute(where,code)
    for t,line in zip(product(range(8),repeat=3),lines,strict=True):
        keys=[x//2 for x in t if x<6]
        hits=[x//2 for x in t if x<6 and x%2]
        r=[next((i for i,h in enumerate(hits) if h%2==x%2),len(hits)) for x in keys]
        assert literal_eval(line)==(hits,r)
    print(len(lines),"Lean numbering examples including errors and repeated keys")
