"""Lean versus direct selected coordinate sets on repeated words."""
from ast import literal_eval
from historybranchsymbols_controls import execute
from historybranchjoint_pair_control import model,joint,words,bits,group
from historybranchraw_charge_control import loss


def run(where,build=False):
    ws=[list(w) for w in words(3,3)]
    rows=iter(map(literal_eval,execute(where,f"""#eval do
  let ws : List (List Nat) := {ws}
  for m in [:8] do
    let s : Pattern 3 := fun i => Nat.testBit m i.val
    for w in ws do
      IO.println ((selected s w).map Fin.val)
""")))
    count=0
    for s in range(8):
        for w in ws:
            js=next(rows)
            assert js==[i for i in range(3) if group(3,w)&s&(1<<i)]
            assert len(js)<=sum(loss(3,s,x) for x in w)
            count+=1
    assert next(rows,None) is None
    print(count,"selected sets from Lean")
