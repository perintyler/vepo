"""Test each returned projection against both witness rows."""
from ast import literal_eval
from historyunarysolve_controls import execute
from historyunarysolve_decision_control import pool,passes
from historymutual_center_control import table,answer
from historymutual_max_control import probes
from historyinterface_cap_control import profile,project


def run(where,build=False):
    src=f"""def pool : List (List Word) := {pool}
#eval do
  for d in List.range 3 do
    for t in pool do
      for s in pool do
        IO.println ((miss d 3 t s).getD [])"""
    it=iter(execute(where,src))
    failures=checked=0
    for d in range(3):
        for t in pool:
            for s in pool:
                w=literal_eval(next(it))
                assert bool(w)!=passes(d,3,t,s)
                if not w:
                    continue
                assert profile(w) in project(s,3)
                assert answer(table(w,True),w)!=answer(table(w,False),w)
                failures+=1
                for u in t:
                    for a,b in probes(d,w,u):
                        assert not a and not b
                        checked+=1
    assert not list(it)
    print(failures,"returned targets,",checked,"agreeing source namings and schedules")
