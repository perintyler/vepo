"""Check the two Boolean orientations at small width."""
from historyviewprincipal_cones_control import execute,menu,literal_eval
from historyviewfinite_keys_control import intro,scripts,adequate,product,allowed


def compare(where,raw,red,args,ls):
    code=intro+f"""#eval do
  for b in [false,true] do
    IO.println (({ls} : List Nat).map fun l =>
      (validate b (sampled l) (readMask 2) {args}).toNat)
"""
    rows=list(map(literal_eval,execute(where,code)))
    for b,row in zip([False,True],rows,strict=True):
        a,g=allowed(scripts(raw),2,b),allowed(scripts(red),2,b)
        for mask,value in zip(ls,row,strict=True):
            xs=[i for i in range(4) if mask>>i&1]
            assert value==all(adequate(xs,x,y,2) for x,y in product(a,g))


def run(where,build=False):
    raw=menu(where,2,"rawPool",1)
    red=menu(where,2,"reducedPool",2)
    compare(where,raw,red,"rawBit (rawPool 2) reducedBit (reducedPool 2)",[0,2,10,15])
    compare(where,red,raw,"reducedBit (reducedPool 2) rawBit (rawPool 2)",[0,2,10,15])
    print("16 raw and reduced comparisons")
