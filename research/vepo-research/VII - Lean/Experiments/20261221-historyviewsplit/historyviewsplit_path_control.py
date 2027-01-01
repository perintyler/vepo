"""Recompute the three-event substitution table at generous target capacity."""
from historyviewsplit_past_control import literal_eval,execute,product


def table(where,keys):
    code=f"""def keyRows : List (List Nat) := {keys}
def cap8 : Cap Nat := ⟨8,8,fun _ => 1⟩
#eval do
  for key in keyRows do
    for a in [:(key : List Nat).length] do
      for i in [:(key : List Nat).length] do
        for j in [:(key : List Nat).length] do
          let t := path Unit a i
          let u := path Unit a j
          let f := fun z : Nat => (key : List Nat)[z]?.getD 0
          IO.println [(ViewInterval.accepts [t] [u] f t cap8 0).toNat,
            (ViewInterval.accepts [t] [u] f t cap8 3).toNat,
            (ViewFirst.testAny [t] [u] f t cap8).toNat]
"""
    rows=list(map(literal_eval,execute(where,code)))
    expected=[[key[i]==key[j]]*3 for key in keys for a,i,j in product(range(len(key)),repeat=3)]
    assert rows==expected
    print(len(rows),"substitution triples")
    return rows


def run(where,build=False):
    table(where,[[0,0,0],[0,0,1],[0,1,0],[0,1,1],[0,1,2]])
