"""Run the actual decision tree on physically evaluated reply tables."""
from ast import literal_eval
from itertools import product
from historyshortcuts_pairs_control import gaps
from historyclosed_detect_control import probes,answer
from historyshortcuts_controls import execute


def check(where,n,ids,cases):
    qs=probes(where,n)
    src="""def trial (n : Nat) (ids fs gs : List Nat) : IO Unit := do
  let rd := fun (a : List Nat) (p : Ask) =>
    if p.2=HistoryPairRead.length p.1.1 p.1.2 1 then a[n*p.1.1+p.1.2]?.getD 999 else 999
  let t := HistoryEdgeCount.scan (HistoryShortcuts.schedule (fun i => ids[i]?.getD 999) ids.length)
  let r := HistoryEdgeCount.joint (rd fs) (rd gs)
  IO.println ((readout r t).toNat,(trace r t).map fun p => p.1.1)
#eval do
"""
    def table(g):
        values=[999]*(n*n)
        for (x,y),ext in qs.items():
            values[n*x+y]=answer(g+ext,[x,100])[1]
        return values
    for g,h in cases:
        src+=f"  trial {n} {ids} {table(g)} {table(h)}\n"
    used=[]
    for (g,h),line in zip(cases,execute(where,src),strict=True):
        same,path=literal_eval(line)
        expected=[]
        for p in gaps(ids):
            expected.append(p)
            if (p in g)!=(p in h):
                break
        assert path==expected and same==int(set(g)==set(h))
        used.append(len(path))
    return used


def families(ids):
    arcs=gaps(ids)
    for mask in product([0,1],repeat=len(arcs)):
        yield list(zip(ids,ids[1:]))+[e for e,b in zip(arcs,mask) if b]


def run(where,build=False):
    total=0
    for ids in [[0,1,2,3],[3,2,1,0],[2,0,3,1]]:
        used=check(where,4,ids,list(product(families(ids),repeat=2)))
        assert set(used)=={1,2,3}
        total+=len(used)
    print(total,"ordered graph comparisons over three rank mappings")
