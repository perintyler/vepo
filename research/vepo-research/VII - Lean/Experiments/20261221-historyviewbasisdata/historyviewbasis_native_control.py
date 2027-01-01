"""Test centered class coverage on projected joint graph observations."""
from historybranchraw_native_control import project
from historyviewbasis_question_control import test,classes,subsets,literal_eval,execute
from historyviewfiber_two_control import view,ranks


def run(where,build=False):
    order,graphs=project()
    small=[[e for e in g if e[0]!=order[4]] for g in graphs[:4]]
    order=order[:4]+[5,6]
    ref=[[2,5],[3,5],[2,3,5],[2,3,5,5]]
    candidates=[[ref[i] for i in xs] for xs in subsets(4)]
    key=lambda w:ranks([view(g,[order[i] for i in w]) for g in small])
    keys=list(map(key,ref))
    code=f"""open Envelope.HistoryBranchCorpus Envelope.HistoryBranchClass
#eval do
  let ref : List (List Nat) := {ref}
  for ws in ({candidates} : List (List (List Nat))) do
    IO.println (calibrate (n:=2) bothBits ref ws).toNat
"""
    rows=list(map(literal_eval,execute(where,code)))
    for ws,a in zip(candidates,rows,strict=True):
        pool=list(map(key,ws))
        assert a==test(keys,pool)==(classes(keys)==classes(pool))
    assert 0<sum(rows)<len(candidates)
    print(sum(rows),"of 16 lists cover all",len(classes(keys)),"projected classes")
