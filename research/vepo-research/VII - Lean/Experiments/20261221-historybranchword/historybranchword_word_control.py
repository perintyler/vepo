"""Compare exact Lean words and scores under complementary shortcut patterns."""
from ast import literal_eval
from historybranchword_controls import execute
from historybranchreduced_extension_control import extend
from historybranchsupport_support_control import product,signature
from historybranchbias_lists_control import branches,view,distances
from range_order_control import answer


def model(n,s):
    return extend(n,branches(n,[not (s>>j&1) for j in range(n)]))


def sites(n,g):
    return [i+2 for i in range(n) if g>>i&1]+[n+3]


def run(where,build=False):
    code="""#eval do
  for n in [:9] do
    for m in [:2^n] do
      let g : Pattern n := fun i => Nat.testBit m i.val
      IO.println (sites (positive g))
"""
    rows=list(map(literal_eval,execute(where,code)))
    assert rows==[sites(n,g) for n in range(9) for g in range(2**n)]
    print(len(rows),"reduced words including empty group convention")
