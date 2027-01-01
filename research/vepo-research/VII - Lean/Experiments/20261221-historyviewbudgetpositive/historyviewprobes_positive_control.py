"""Inspect the weights and dimensions of every scheduled pair."""
from historyviewprobes_suite_control import execute,literal_eval,keys3,intro


def run(where,build=False):
    code=intro+f"""def maps : List (List Nat) := {keys3}
def signatureOf (c : Cap Nat) := c.entries::c.bytes::(List.range 3).map c.weight
#eval do
  for f in maps do
    for m in [:8] do
      let ps := tests [1,0,1,2] (Nat.testBit m) (item f) Nat
      IO.println (ps.map fun p : Cap Nat × Cap Nat => (signatureOf p.1,signatureOf p.2))
"""
    rows=iter(map(literal_eval,execute(where,code)))
    n=0
    for f in keys3:
        for m in range(8):
            pairs=next(rows)
            keys={f[i] for i in range(3) if m>>i&1}
            if not keys:
                assert not pairs
                continue
            n+=len(pairs)
            single=[1]*5
            deny=[1,1,2,2,2]
            cheap=[[1,1]+[1 if i==k else 2 for i in range(3)] for k in sorted(keys)]
            assert pairs[0]==(single,single)
            assert pairs[1][0] in cheap and pairs[1][1]==single
            assert sorted(pairs[2:])==sorted((s,deny) for s in cheap)
    assert next(rows,None) is None
    print(n,"one-slot pairs with positive weights in {1,2}")
