"""Compare union decisions at a positive old minimum."""
from historyviewfirst_early_control import family,literal_eval,execute


def run(where,build=False):
    code=family()+"""#eval do
  for k in [:3] do
    let w := turn k goalA
    let ts := baseT k
    let add := [w,turn k goalB,w ++ [keyRight],[goalA],[],[keyLeft]]
    let test := fun us => (testAny ts us id w SingletonTrace.enough).toNat
    for t in add do
      for u in add do
        IO.println [test [t],test [u],test [t,u]]
"""
    rows=list(map(literal_eval,execute(where,code)))
    assert len(rows)==108 and all(x*y==z for x,y,z in rows)
    assert {z for _,_,z in rows}=={0,1}
    print(len(rows),"positive-minimum unions")
