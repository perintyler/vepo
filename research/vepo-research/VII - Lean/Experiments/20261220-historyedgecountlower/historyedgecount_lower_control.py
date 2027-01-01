"""Run the actual decision tree on physically evaluated reply tables."""
from ast import literal_eval
from itertools import permutations
from historyclosed_detect_control import probes,answer
from historyedgecount_controls import execute


def check(where,n,cases):
    qs=probes(where,n)
    src="""def trial (n : Nat) (fs gs : List Nat) : IO Unit := do
  let rd := fun (a : List Nat) (p : Ask) =>
    if p.2=HistoryPairRead.length p.1.1 p.1.2 1 then a[n*p.1.1+p.1.2]?.getD 999 else 999
  let t := HistoryEdgeCount.scan (HistoryEdgeCount.pairs (List.range n))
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
        src+=f"  trial {n} {table(g)} {table(h)}\n"
    used=[]
    for (g,h),line in zip(cases,execute(where,src),strict=True):
        same,path=literal_eval(line)
        expected=[]
        for p in permutations(range(n),2):
            expected.append(p)
            if (p in g)!=(p in h):
                break
        assert path==expected and same==int(set(g)==set(h))
        used.append(len(path))
    return used


def run(where,build=False):
    cases=[([],[])]+[([],[p]) for p in permutations(range(4),2)]
    used=check(where,4,cases)
    assert used==[12]+list(range(1,13))
    print(len(cases),"empty or single-arc paths",used)
