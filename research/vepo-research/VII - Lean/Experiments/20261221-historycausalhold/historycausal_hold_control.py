"""Use Lean's emitted prefixes to force a hit for each eligible key."""
from historycausal_branch_control import eligible,subsets,product,ok
from historyresidence_controls import execute
from ast import literal_eval


def run(where,build=False):
    src=(1,1,(1,0,1,2))
    lists=list(subsets(range(3)))
    code="""def showPrefix (l : List Nat) : IO Unit :=
  IO.println ((Cache.Residence.requests Nat false l).map fun e =>
    (e.1.toOption.getD 999,e.2.toNat))
#eval do
"""+"".join(f"  showPrefix {s}\n" for s in lists)
    count=0
    for s,row in zip(lists,execute(where,code),strict=True):
        prefix=literal_eval(row)
        assert prefix==[(i,0) for i in s]
        for f in product(range(3),repeat=4):
            required={f[i] for i in range(4) if ok(src,prefix+[(i,True)])}
            assert required=={f[i] for i in s}
            count+=1
    print(count,"forced next-hit sets")
