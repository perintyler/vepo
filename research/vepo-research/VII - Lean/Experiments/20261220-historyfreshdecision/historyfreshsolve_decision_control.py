"""Cross-check all source and target regimes on short lists."""
from itertools import product
from historyfreshsolve_controls import execute
from historybudget_curve_control import prediction
from historyunarysolve_decision_control import pool,passes
from historyoldpad_law_control import expected


def want(d,k,m,n,t,s):
    if k<2 or all(len(set(w))<2 for w in s):
        return True
    if n>=2:
        return False
    if m==0:
        return prediction(k,m,n,t,s) and any(2<=len(set(w))<=d+2 for w in t)
    return (passes if n else expected)(d,k,t,s)


def run(where,build=False):
    src=f"""def pool : List (List Word) := {pool}
#eval do
  for m in [0,1,3] do
    for n in [0,1,4] do
      for k in [1,2,3] do
        for d in List.range 4 do
          for t in pool do
            for s in pool do
              IO.println (check d k m n t s)"""
    lines=execute(where,src)
    counts={}
    for line,(m,n,k,d,t,s) in zip(lines,product([0,1,3],[0,1,4],[1,2,3],range(4),pool,pool),strict=True):
        a=want(d,k,m,n,t,s)
        assert line==str(a).lower(),(line,m,n,k,d,t,s)
        counts[m,n]=counts.get((m,n),0)+int(a)
    print(len(lines),"decisions with success counts",counts)
