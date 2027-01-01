"""Run Lean on raw answers computed from emitted extensions."""
from ast import literal_eval
from itertools import product
from historytwoparents_game_control import family,answer
from historytwoparents_controls import execute
from historyunknown_raw_control import emit


def check(where,ids,graphs,negative=False):
    a,b,c,d,e=ids
    pairs=[(a,c),(a,d),(a,e),(b,d),(b,e),(c,e)]
    keys=[(x,y,2+int(x<y)) for x,y in pairs]+[(a,d,3+int(a<d))]
    probes=list(zip(keys,emit(where,keys),strict=True))
    def row(g):
        return [answer(g+ext,[x,100])[1] for (x,y,l),ext in probes]
    tables=[row(g) for g in graphs]
    ks=str([((x,y),l) for x,y,l in keys])
    src=f"""def asks : List Ask := {ks}
def rd (fs : List Nat) (q : Ask) := fs[asks.idxOf q]?.getD 999
def t := HistoryTwoParents.check {a} {b} {c} {d} {e}
#eval do
  let tables : List (List Nat) := {tables}
  for fs in tables do
    for gs in tables do
      let f := HistoryEdgeCount.joint (rd fs) (rd gs)
      IO.println ((readout f t).toNat,(trace f t).map fun q : Ask × Ask => asks.idxOf q.1)
"""
    outputs=execute(where,src)
    lengths=[]
    for (i,j),line in zip(product(range(len(graphs)),repeat=2),outputs,strict=True):
        bit,path=literal_eval(line)
        assert len(path)<=5 and all(k<7 for k in path)
        expected=set(graphs[i])==set(graphs[j])
        assert bit==int(expected or negative)
        lengths.append(len(path))
    return lengths


def run(where,build=False):
    total=0
    for ids in [[2,3,0,1,4],[3,1,4,2,0]]:
        lengths=check(where,ids,list(family(ids)))
        assert min(lengths)==1 and max(lengths)==5
        total+=len(lengths)
    print(total,"comparisons with trace lengths from one to five")
