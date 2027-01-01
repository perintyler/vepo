"""Hit closure exactly detects new concrete demands under positive support."""
from historyviewhit_key_control import execute


def run(where,build=False):
    code="""def pathT (x : Nat) : List (Event Nat Unit) := [(.ok x,false),(.ok x,true)]
#eval do
  for m in [1,2,3] do
    for x in [:4] do
      for y in [:4] do
        let f := fun k : Nat => k%m
        IO.println (ViewInterval.accepts [pathT x] [pathT y] f (pathT x) SingletonTrace.enough 1).toNat
"""
    rows=list(map(int,execute(where,code)))
    cases=[(m,x,y) for m in [1,2,3] for x in range(4) for y in range(4)]
    assert rows==[x%m==y%m for m,x,y in cases]
    assert all((x%m!=y%m or y==x)==(x==y) for yes,(m,x,y) in zip(rows,cases) if yes)
    print(len(rows),"key classes with",sum(bool(yes) and x!=y for yes,(_,x,y) in zip(rows,cases)),"accepted aliases")
