"""Check generated paired probes with repetitions directly against Lean."""
from ast import literal_eval
from historybranchlocal_controls import execute
from historybranchlocal_chain_control import product,checks,joint,model


def panel(n,s,t):
    for i,j in product(range(n),repeat=2):
        def cnt(x):
            return (x>>i&1)+(x>>j&1)
        if cnt(s)==cnt(t):
            for d in [1,2]:
                yield [i+2,j+2]+[n+3]*d


def run(where,build=False):
    code="""#eval do
  for a in [:8] do
    for b in [:8] do
      let s : Pattern 3 := fun i => Nat.testBit a i.val
      let t : Pattern 3 := fun i => Nat.testBit b i.val
      IO.println (panel s t)
"""
    got=list(map(literal_eval,execute(where,code)))
    assert got==[list(panel(3,s,t)) for s,t in product(range(8),repeat=2)]
    print(len(got),"Lean panels")
