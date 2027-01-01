"""Read executable policy-aware verdicts on every one-hit pattern up to width two."""
from ast import literal_eval
from historycoldrepair_controls import execute
from historycoldrepair_combine_control import direct


def answers(where,n,ps,bs):
    code=f"""#eval do
  for s in HistoryBranchMask.cube {n} do
    let ts := HistoryBranchSize.sample s
    for p in ({ps} : List Nat) do
      let g : Obligation.Label (Pattern {n}) Unit Nat := fun q _ =>
        match q with
        | [] => 0
        | [(.ok x,_)] => 1+HistoryGroupPanel.pack x%p
        | _ => 10
      for b in ({bs} : List Nat) do
        IO.println ([none,some false,some true].map fun m =>
          (accept m ts g HistoryGroupPanel.pack SingletonTrace.enough b).toNat)
"""
    return list(map(literal_eval,execute(where,code)))


def run(where,build=False):
    count=0
    for n in range(3):
        ps=[1,2,3,4]
        bs=list(range(5))
        rows=answers(where,n,ps,bs)
        assert rows==[direct(n,s,p,b) for s in range(1<<n) for p in ps for b in bs]
        count+=3*len(rows)
    print(count,"Lean decisions matched policy enumeration")
