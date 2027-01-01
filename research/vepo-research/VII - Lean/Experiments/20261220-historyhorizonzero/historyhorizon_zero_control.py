"""Test exact zero-parent decisions, including a rescue by a smaller pattern."""
from itertools import product
from historyhorizon_controls import execute
from historybudget_curve_control import prediction


def run(where,build=False):
    ps=[[],[[]],[[3,3]],[[0,1]],[[1,1,0]],[[0,1,2]],[[0,1,2],[1,0]],[[0,1,2,3]]]
    src=f"""def ps : List (List Word) := {ps}
#eval do
  for d in List.range 3 do
    for k in List.range 4 do
      for n in List.range 3 do
        for t in ps do
          for s in ps do
            IO.println (testZero d k n t s)"""
    rows=execute(where,src)
    changes=0
    cases=product(range(3),range(4),range(3),ps,ps)
    for (d,k,n,t,s),row in zip(cases,rows,strict=True):
        full=prediction(k,0,n,t,s)
        ok=k<2 or all(len(set(w))<2 for w in s) or any(2<=len(set(w))<=d+2 for w in t)
        assert (row=="true")==bool(full and ok),(d,k,n,t,s,row)
        changes+=int(full and not ok)
    print(len(rows),"zero-parent implications,",changes,"lost to the fresh budget")
