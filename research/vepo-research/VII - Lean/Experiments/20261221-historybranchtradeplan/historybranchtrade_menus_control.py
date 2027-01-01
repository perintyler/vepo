"""Extract the two minimum-length constructions directly from Lean."""
from ast import literal_eval
from historybranchtrade_controls import execute


def menus(where,limit):
    code=f"""#eval do
  for n in [:{limit+1}] do
    for m in [:2^n] do
      let s : Pattern n := fun i => Nat.testBit m i.val
      IO.println [HistoryBranchTest.plan s,red s]
"""
    rows=iter(map(literal_eval,execute(where,code)))
    for n in range(limit+1):
        for s in range(2**n):
            yield n,s,*next(rows)
    assert next(rows,None) is None


def run(where,build=False):
    count=0
    for n,s,a,b in menus(where,8):
        k=s.bit_count()
        assert len(a)==(k>0)+(k<n)
        assert len(b)==k+(k<n)
        assert sum(map(len,a))==sum(map(len,b))==n+len(b)
        count+=1
    print(count,"pairs of Lean plans")
