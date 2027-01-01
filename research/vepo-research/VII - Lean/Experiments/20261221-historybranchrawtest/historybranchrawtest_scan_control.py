"""Read the actual Lean plans and verify their component queries."""
from ast import literal_eval
from historybranchrawtest_controls import execute
from historybranchraw_charge_control import model,view,words,test


def plans(where,nmax):
    code=f"""#eval do
  for n in [:{nmax+1}] do
    for m in [:2^n] do
      let s : Pattern n := fun i => Nat.testBit m i.val
      IO.println (plan s)
"""
    rows=iter(map(literal_eval,execute(where,code)))
    for n in range(nmax+1):
        for s in range(2**n):
            yield n,s,next(rows)
    assert next(rows,None) is None


def run(where,build=False):
    count=0
    for n,s,ws in plans(where,8):
        yes=[i+2 for i in range(n) if s>>i&1]
        no=[i+2 for i in range(n) if not s>>i&1]
        assert ws==([yes+[n+3]*len(yes)] if yes else [])+([no+[n+3]] if no else [])
        count+=1
    print(count,"complete plans from Lean")
