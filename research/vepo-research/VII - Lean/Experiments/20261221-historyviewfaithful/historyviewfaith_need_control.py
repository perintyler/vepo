"""Compare ordinary and faithful decisions on old, added and repair-only keys."""
from ast import literal_eval
from historyviewfaith_controls import execute


def run(where,build=False):
    code="""def keyF (i : Nat) (x : Fin 1 → Bool) := if x 0 then i else 0
#eval do
  for i in [0,1] do
    for m in [none,some false,some true] do
      for us in [[],[hotT],[fill],[hotT,fill]] do
        for b in [0,1] do
          let k := keyF i
          let c := SingletonTrace.enough
          IO.println [(wins m [coldT] us k coldT c b).toNat,
            (verify m [coldT] us k coldT c b).toNat]
"""
    rows=list(map(literal_eval,execute(where,code)))
    expected=[]
    for sep in (False,True):
        for _ in range(3):
            for hot,other in [(0,0),(1,0),(0,1),(1,1)]:
                for b in [0,1]:
                    ok=bool(not hot or other or b)
                    expected.append([ok,ok and (not hot or sep)])
    assert rows==expected
    print(len(rows),"repair and faithfulness pairs")
