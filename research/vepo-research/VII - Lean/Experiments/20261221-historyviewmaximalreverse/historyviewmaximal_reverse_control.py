"""Check the reverse reduction and both branches of the finite decision."""
from historyviewmaximal_forward_control import check
from historyviewmaximal_top_control import intro,execute,ident,allowed,scripts,product,adequate,literal_eval


def compare(where,keys,args,ms):
    rows=scripts(keys)
    code=intro+f"""#eval do
  for m in ({ms} : List Nat) do
    for b in [false,true] do
      for rev in [false,true] do
        IO.println ((List.range 16).map fun l =>
          (decideAgainst rev b (sampled l) (readMask m) {args}).toNat)
"""
    answers=list(map(literal_eval,execute(where,code)))
    for row,(m,b,rev) in zip(answers,product(ms,[False,True],[False,True]),strict=True):
        a=allowed(rows,m,b)
        assert len(row)==16
        for l,value in enumerate(row):
            xs=[i for i in ident if l>>i&1]
            assert value==all(adequate(xs,ident,k,m) if rev else adequate(xs,k,ident,m) for k in a)
    print(len(answers)*16,"identity comparisons for",len(rows),"partitions")


def run(where,build=False):
    check(True)
    compare(where,[(0,1,0,1)],"(fun x _ => x 0) [[]]",list(range(16)))
    compare(where,[ident],"reveal [[]]",[0,1,3,15])
