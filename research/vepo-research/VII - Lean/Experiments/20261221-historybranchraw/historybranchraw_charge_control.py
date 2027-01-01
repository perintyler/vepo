"""Check per-site contributions against direct reachability and distance."""
from ast import literal_eval
from historybranchraw_controls import execute
from historybranchclass_quiet_control import model,view,words,group
from historybranchclass_express_control import partition
from range_order_control import distances,answer


def loss(n,s,x):
    return int(x in (0,n+2) or 2<=x<n+2 and s>>(x-2)&1)


def test(n,s,w):
    return bool(group(n,w)) and 1 not in w and sum(loss(n,s,x) for x in w)<w.count(n+3)


def run(where,build=False):
    code="""#eval do
  for n in [:7] do
    for m in [:2^n] do
      let s : Pattern n := fun i => Nat.testBit m i.val
      for x in [:n+4] do
        IO.println [charge s x,hub n x,HistoryBranchRaw.penalty s x]
"""
    rows=iter(map(literal_eval,execute(where,code)))
    count=0
    for n in range(7):
        for s in range(2**n):
            h=model(n,s)
            for x in range(n+4):
                a,b,c=next(rows)
                ds=distances(h,x)
                assert a==ds[1] and c==loss(n,s,x)
                if x!=1:
                    assert b==ds[0]
                else:
                    assert 0 not in ds
                count+=1
    assert next(rows,None) is None
    print(count,"site contribution checks")
