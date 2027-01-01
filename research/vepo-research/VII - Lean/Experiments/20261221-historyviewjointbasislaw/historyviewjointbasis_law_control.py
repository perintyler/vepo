"""Test a calibrated width-two substitute for joint probes in both directions."""
from historyviewjointbasis_support_control import read,execute
from historyviewfinite_keys_control import intro,scripts,allowed,product,adequate,literal_eval


def run(where,build=False):
    candidates=[[2,5],[3,5],[2,3,5],[2,3,5,5]]
    code=intro+f"""def small : List (List Nat) := {candidates}
#eval HistoryClassBasis.calibrate (n:=2) bothBits (poolFor 2) small
#eval do
  for b in [false,true] do
    for r in [false,true] do
      IO.println (([0,2,10,15] : List Nat).map fun l =>
        (if r=true then validate b (sampled l) (readMask 2) reducedBit (reducedPool 2) bothBits small
        else validate b (sampled l) (readMask 2) bothBits small reducedBit (reducedPool 2)).toNat)
"""
    first,*rows=execute(where,code)
    assert first=="true"
    joint,red=scripts(read(where,"poolFor",2)),scripts(read(where,"reducedPool",2,2))
    for row,(b,r) in zip(rows,product([False,True],repeat=2),strict=True):
        f,g=(red,joint) if r else (joint,red)
        for m,out in zip([0,2,10,15],literal_eval(row),strict=True):
            xs=[i for i in range(4) if m>>i&1]
            assert out==all(adequate(xs,x,y,2) for x,y in product(allowed(f,2,b),allowed(g,2,b)))
    print("Four calibrated joint words and 16 directed decisions")
