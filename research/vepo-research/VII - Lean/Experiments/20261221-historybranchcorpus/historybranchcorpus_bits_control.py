"""Cross-check executable bits with graph partitions."""
from itertools import product
from historybranchcorpus_controls import execute
from historybranchlocal_chain_control import words,joint,model,required,bits
from historybranchclass_express_control import partition
from historybranchbottom_edge_control import table


def run(where,build=False):
    ws=[list(w) for w in words(3,3)]
    code=f"""#eval do
  let ws : List (List Nat) := {ws}
  for w in ws do
    for x in [:8] do
      let s : Pattern 3 := fun i => Nat.testBit x i.val
      let p := bothBits s w
      IO.println (p.1.toNat*2+p.2.toNat)
"""
    rows=iter(map(int,execute(where,code)))
    graphs=[model(3,s) for s in range(8)]
    for w in ws:
        data=[next(rows) for _ in graphs]
        expected=[2*a+b for a,b in [bits(3,s,w) for s in range(8)]]
        assert data==expected
        out=[joint(h,w) for h in graphs]
        assert partition(out)==partition(data)
        assert partition(r[1] for r in out)==partition(x//2 for x in data)
    assert next(rows,None) is None
    print("3200 Lean keys and 800 direct partitions")
