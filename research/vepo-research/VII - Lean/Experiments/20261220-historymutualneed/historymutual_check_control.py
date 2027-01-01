"""Compare the Lean check against normalized counts and explicit schedules."""
from historymutual_controls import execute
from historymutual_raw_control import words,targets,raw
from historymutual_max_control import probes
from historyinterface_cap_control import profile


def condition(d,u,w):
    n=len(set(u))
    return n<=d+len(set(w)) and (raw(u,w) or sum(profile(w))<=min(d,n))


def run(where,build=False):
    src=f"""def us : List Word := {words}
def ws : List Word := {targets}
#eval do
  for d in List.range 5 do
    for u in us do
      for w in ws do
        IO.println (candidate d u w)"""
    result=iter(execute(where,src))
    yes=no=walks=0
    for d in range(5):
        for u in words:
            for w in targets:
                a=condition(d,u,w)
                assert (next(result)=="true")==a
                if a:
                    yes+=1
                else:
                    no+=1
                if d<=2 and w in targets[:2]:
                    assert a==any(x or y for x,y in probes(d,w,u))
                    walks+=1
    assert not list(result)
    print(yes,"positive,",no,"negative,",walks,"checked by schedule search")
