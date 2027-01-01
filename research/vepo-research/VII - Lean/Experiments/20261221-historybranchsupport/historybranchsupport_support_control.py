"""Test missing neighbor coverage and read Lean's counterexample generator."""
from ast import literal_eval
from historybranchsupport_controls import execute
from historybranchpool_flip_control import signature,product,local
from historybranchreduced_law_control import subsets


def cases(n):
    for r in product(range(3),repeat=2**n):
        yield {x for x,b in enumerate(r) if b==2},{x for x,b in enumerate(r) if b}


def failures(n,d,a):
    return [(s,i) for s in d for i in range(n) if not any(
           x^(1<<i) in a and not s & ~(x|1<<i) for x in d)]


def faithful(d,a,gs):
    return all(x==y or signature(x,gs)!=signature(y,gs) for x in d for y in a)


def sparse(n,s,i):
    return [1<<j for j in range(n) if i!=j]+[
        (1<<i)|(1<<j) for j in range(n) if i!=j and s>>j&1]


def run(where,build=False):
    code="""#eval do
  for n in [:7] do
    for b in [:2^n] do
      let s : Pattern n := fun q => Nat.testBit b q.val
      for q in List.finRange n do
        IO.println ((sparse s q).map (fun g => HistoryGroupPanel.pack g))
"""
    rows=list(map(literal_eval,execute(where,code)))
    assert rows==[sparse(n,s,i) for n in range(7) for s in range(2**n) for i in range(n)]
    for d,a in cases(2):
        universal=all(not faithful(d,a,gs) or all(local(2,s,gs) for s in d)
                      for gs in subsets(range(4)))
        assert universal==(not failures(2,d,a))
    print(len(rows),"sparse menus and 81 universal comparisons")
