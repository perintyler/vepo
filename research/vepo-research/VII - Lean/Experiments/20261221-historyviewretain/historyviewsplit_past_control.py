"""Check readiness on all length-three traces, including marked errors."""
from ast import literal_eval
from itertools import product
from historyviewsplit_controls import execute


def run(where,build=False):
    code="""def decode (x : Nat) : Event Nat Unit :=
  (if x/2==2 then .error () else .ok (x/2),x%2==1)
def space2 : Cap Nat := ⟨2,2,fun _ => 1⟩
#eval do
  for i in [:6] do
    for j in [:6] do
      for k in [:6] do
        let t := [i,j,k].map decode
        IO.println ((List.range 4).map fun d =>
          (ViewInterval.accepts [t] [] id t space2 d).toNat)
"""
    rows=list(map(literal_eval,execute(where,code)))
    def ready(t):
        return all(x%2==0 or (x<4 and x-1 in t[:j]) for j,x in enumerate(t))
    expected=[[ready(t)]*4 for t in product(range(6),repeat=3)]
    assert rows==expected
    print(len(rows)*4,"marked-event decisions")
