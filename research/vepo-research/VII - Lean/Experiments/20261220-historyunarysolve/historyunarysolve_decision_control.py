"""Check both solvers against normalized target profiles."""
from historyunarysolve_controls import execute
from historyinterface_cap_control import project
from historykcost_profile_control import realize
from historymutual_check_control import condition


pool=[[],[[]],[[0,1]],[[0,0,1]],[[0,1,2]],[[0,1],[0,0,1]],[[0,1,2],[0,0,1,2]]]


def passes(d,k,t,s):
    return all(any(condition(d,u,realize(v)) for u in t) for v in project(s,k))


def run(where,build=False):
    src=f"""def pool : List (List Word) := {pool}
#eval do
  for k in List.range 4 do
    for d in List.range 4 do
      for t in pool do
        for s in pool do
          IO.println (check d k t s, compact d k t s)"""
    it=iter(execute(where,src))
    n=ok=0
    for k in range(4):
        for d in range(4):
            for t in pool:
                for s in pool:
                    a=passes(d,k,t,s)
                    b=str(a).lower()
                    assert next(it)==f"({b}, {b})"
                    n+=1
                    ok+=int(a)
    assert not list(it) and 0<ok<n
    print(n,"decisions,",ok,"successes, full and compact agree")
