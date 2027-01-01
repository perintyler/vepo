"""Compare the entire finite decision with arbitrary adaptive trees on four patterns."""
from historyviewfinite_keys_control import execute,intro,adequate,product,literal_eval,scripts,allowed

ident=tuple(range(4))


def compare(where,first,second,args,ms):
    source,target=scripts(first),scripts(second)
    assert ident in source and ident in target
    code=intro+f"""#eval do
  for m in ({ms} : List Nat) do
    for b in [false,true] do
      IO.println ((List.range 16).map fun l =>
        (validate b (sampled l) (readMask m) {args}).toNat)
"""
    rows=list(map(literal_eval,execute(where,code)))
    for row,(m,b) in zip(rows,product(ms,[False,True]),strict=True):
        a,g=allowed(source,m,b),allowed(target,m,b)
        assert len(row)==16
        for l,value in enumerate(row):
            xs=[i for i in range(4) if l>>i&1]
            assert value==all(adequate(xs,k,j,m) for k,j in product(a,g)),(m,b,l)
    print(len(rows)*16,"finite decisions vs",len(source),len(target),"partitions")


def run(where,build=False):
    compare(where,[ident],[(0,1,0,1),(0,0,1,1),(1,0,0,0)],
            "reveal [[]] HistoryCapture.singleton probes",list(range(16)))
