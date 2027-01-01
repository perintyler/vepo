"""Compare the supply condition on the original word to unary transfer."""
from historyoldpad_controls import execute
from historyunarysolve_decision_control import pool,passes
from historymutual_check_control import condition


def expected(d,k,t,s):
    if k<2 or not any(len(set(w))>=2 for w in s):
        return True
    if not any(2<=len(set(u))<=d+2 for u in t):
        return False
    return all(any(condition(d,u,w) for u in t) for w in s if 2<=len(set(w))<=k)


def run(where,build=False):
    src=f"""def pool : List (List Word) := {pool}
#eval do
  for k in List.range 4 do
    for d in List.range 4 do
      for t in pool do
        for s in pool do
          IO.println (HistoryHorizon.enough d k t s && List.all s fun w =>
            !(HistorySolver.mixed w) || decide (k < HistoryWidth.width w) ||
            List.any t fun u => HistoryMutual.candidate d u w)"""
    it=iter(execute(where,src))
    total=gap=0
    for k in range(4):
        for d in range(4):
            for t in pool:
                for s in pool:
                    a=expected(d,k,t,s)
                    b=passes(d,k,t,s)
                    assert (next(it)=="true")==a and (a or not b)
                    gap+=int(a and not b)
                    total+=1
    assert gap and not list(it)
    print(total,"criterion evaluations,",gap,"strictly weaker than unary transfer")
