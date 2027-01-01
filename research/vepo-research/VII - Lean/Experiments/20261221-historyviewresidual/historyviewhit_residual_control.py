"""Subtract acquired masks from the original obligations in all three modes."""
from historyviewhit_key_control import execute,literal_eval


def check(where,patterns):
    code=f"""def bitMask (i : Nat) : Fin 3 → Bool := fun j => i.testBit j.val
def sampleT (i : Nat) : List (Event (Fin 3 → Bool) Unit) :=
  [(.ok (bitMask i),false),(.ok (bitMask i),true)]
def masksT : List Nat := {patterns}
#eval do
  for i in masksT do
    for j in masksT do
      for m in [none,some false,some true] do
        let t := sampleT i
        let new := t ++ [((Except.ok (bitMask j),false) : Event (Fin 3 → Bool) Unit)]
        let ok := ViewInterval.accepts [t] [new] HistoryGroupPanel.pack t SingletonTrace.enough 1
        IO.println [[ok.toNat],(needs m [t]).map HistoryGroupPanel.pack,
          (needs m [t,new]).map HistoryGroupPanel.pack]
"""
    rows=list(map(literal_eval,execute(where,code)))
    assert len(rows)==len(patterns)**2*3
    for (ok,before,after),j in zip(rows,(j for i in patterns for j in patterns for _ in range(3))):
        assert ok==[1] and set(after)==set(before)-{j}
    return len(rows)


def run(where,build=False):
    print(check(where,list(range(8))),"repair residual checks")
