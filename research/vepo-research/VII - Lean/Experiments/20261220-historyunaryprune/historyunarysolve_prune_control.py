"""The old ordinary basis loses obligations under finite fresh limits."""
from ast import literal_eval
from historyunarysolve_controls import execute
from historyunarysolve_decision_control import pool
from historyinterface_cap_control import project,profile


def run(where,build=False):
    src=f"""def pool : List (List Word) := {pool}
#eval do
  for d in List.range 3 do
    IO.println (shortcut d 3 three three,check d 3 three three)
  for k in List.range 4 do
    for s in pool do
      IO.println (thin (HistorySolver.project k s))"""
    it=iter(execute(where,src))
    assert [next(it) for _ in range(3)]==["(true, false)","(true, false)","(true, true)"]
    n=0
    for k in range(4):
        for s in pool:
            words=literal_eval(next(it))
            assert {profile(w) for w in words}==project(s,k)
            assert len(words)==len(project(s,k))
            n+=1
    assert not list(it)
    print(n,"profile lists cover exactly once, ordinary shortcut accepts two invalid budgets")
