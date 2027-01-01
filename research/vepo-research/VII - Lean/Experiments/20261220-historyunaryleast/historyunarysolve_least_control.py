"""Compare optional minima with first success, including no possible budget."""
from historyunarysolve_controls import execute
from historyunarysolve_decision_control import pool,passes


def run(where,build=False):
    src=f"""def pool : List (List Word) := {pool}
#eval do
  for k in List.range 4 do
    for t in pool do
      for s in pool do
        IO.println ((minimum k t s).getD 99)"""
    it=iter(execute(where,src))
    totals={}
    for k in range(4):
        for t in pool:
            for s in pool:
                actual=int(next(it))
                curve=[passes(d,k,t,s) for d in range(6)]
                assert curve==[actual<=d for d in range(6)]
                totals[actual]=totals.get(actual,0)+1
    assert not list(it) and 99 in totals
    print("minimum frequencies with 99 for absence",totals)
