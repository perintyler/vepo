"""Feed traces emitted by Lean to the independent cache simulator."""
from ast import literal_eval
from historyresidence_budget_control import subsets,ok,fits,product
from historyresidence_controls import execute


def traces(where,lists):
    code="""def showTrace (l : List Nat) : IO Unit :=
  IO.println ((twice Nat l).map fun e => (e.1.toOption.getD 999,e.2.toNat))
#eval do
"""+"".join(f"  showTrace {l}\n" for l in lists)
    for l,row in zip(lists,execute(where,code),strict=True):
        trace=literal_eval(row)
        assert trace==[(x,t) for t in [0,1] for x in l]
        yield trace


def run(where,build=False):
    ls=list(subsets(range(3)))
    ts=list(traces(where,ls))
    total=0
    for f in product(range(3),repeat=3):
        for dst in [(0,0,(0,0,0)),(2,2,(0,1,2)),(3,3,(1,1,1))]:
            for l,t in zip(ls,ts,strict=True):
                assert ok(dst,[(f[x],b) for x,b in t])==fits(dst,{f[x] for x in l})
                total+=1
    print(total,"two-pass traces with key merging")
