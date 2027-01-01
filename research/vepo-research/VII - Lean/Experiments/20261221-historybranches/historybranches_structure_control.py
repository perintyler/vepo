"""Generate bounded rooted leaves and compare actual scores with Lean."""
from ast import literal_eval
from itertools import product
from historybranches_controls import execute
from range_order_control import answer,distances


def branches(n,bits):
    return [(0,1)]+[(i,0) for i in range(2,n+2)]+[(i+2,1) for i,v in enumerate(bits) if v]


def families(limit):
    for n in range(limit+1):
        for bits in product([False,True],repeat=n):
            yield n,bits,branches(n,bits)


def run(where,build=False):
    code="""#eval do
  for n in [:8] do
    for b in [:2^n] do
      IO.println ((List.finRange n).map (price (fun q => b.testBit q.val)))
"""
    rows=list(map(literal_eval,execute(where,code)))
    expected=[]
    for n in range(8):
        for b in range(2**n):
            g=branches(n,[(b>>i)&1 for i in range(n)])
            assert all(1 in distances(g,i) and sum(x==i for x,y in g)<=2 for i in range(n+2))
            expected.append([answer(g,[i,1])[0] for i in range(2,n+2)])
    assert rows==expected
    print(len(rows),"rooted graphs")
