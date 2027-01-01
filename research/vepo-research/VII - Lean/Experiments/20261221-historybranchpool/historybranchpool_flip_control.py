"""Read the optimum and compare the constructed menu with actual shortcuts."""
from ast import literal_eval
from itertools import product
from historybranchpool_controls import execute


def signature(s,groups):
    return tuple(not s&g for g in groups)


def recognizes(n,s,groups):
    return all(s==t or signature(s,groups)!=signature(t,groups) for t in range(2**n))


def local(n,s,groups):
    return all(signature(s,groups)!=signature(s^(1<<i),groups) for i in range(n))


def run(where,build=False):
    code="""#eval do
  for n in [:9] do
    for b in [:2^n] do
      let s : Pattern n := fun i => Nat.testBit b i.val
      IO.println ((menu s).map fun g => HistoryGroupPanel.pack g)
"""
    rows=iter(map(literal_eval,execute(where,code)))
    count=0
    for n in range(9):
        for s in range(2**n):
            gs=next(rows)
            assert len(gs)==s.bit_count()+(s+1<2**n)
            assert local(n,s,gs)
            count+=1
    assert not list(rows)
    print(count,"Lean menus")
