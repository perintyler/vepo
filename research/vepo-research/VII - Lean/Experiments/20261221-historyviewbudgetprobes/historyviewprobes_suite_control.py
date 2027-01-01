"""Check the positive comparison suite against the structural characterization."""
from historyviewprobes_controls import execute
from historyviewsample_represent_control import (
    literal_eval,product,subsets,keys3,adequate,intro)


def evaluate(where,ys,lists,keys,masks):
    code=intro+f"""def trusted : List Nat := {ys}
def samples : List (List Nat) := {lists}
def partitions : List (List Nat) := {keys}
def permissions : List Nat := {masks}
#eval do
  for f in partitions do
    for g in partitions do
      for m in permissions do
        let t := Nat.testBit m
        let ps := tests trusted t (item f) Nat
        IO.println (ps.length::(samples.map fun xs =>
          (ViewProbes.compare xs trusted t (item f) (item g)).toNat))
"""
    rows=iter(map(literal_eval,execute(where,code)))
    count=0
    lengths=set()
    for f,g,m in product(keys,keys,masks):
        n,*result=next(rows)
        size=len({f[i] for i in ys if m>>i&1})
        assert n==(size+2 if size else 0)
        assert result==[adequate(xs,f,g,m) for xs in lists]
        lengths.add(n)
        count+=len(lists)
    assert next(rows,None) is None
    print(count,"comparisons, scheduled lengths",sorted(lengths))


def run(where,build=False):
    evaluate(where,[0,1,2],subsets(3),keys3,list(range(8)))
