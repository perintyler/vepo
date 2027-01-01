"""Independent checks of existence of a finite fresh budget."""
from itertools import product
from historylong_controls import execute
from historybudget_curve_control import prediction


def run(where,build=False):
    ps=[[],[[2,2]],[[0,1]],[[1,0,1]],[[0,1,2]],[[0,1],[0,1,2]]]
    code=f"""def ps : List (List Word) := {ps}
#eval do
  for k in List.range 4 do
    for m in List.range 3 do
      for n in List.range 3 do
        for t in ps do
          for s in ps do
            IO.println (enough k m n t s)"""
    rows=execute(where,code)
    lost=0
    for line,(k,m,n,t,s) in zip(rows,product(range(4),range(3),range(3),ps,ps),strict=True):
        full=prediction(k,m,n,t,s)
        finite=full if n<2 else k<2 or all(len(set(w))<2 for w in s)
        assert (line=="true")==finite
        lost+=int(full and not finite)
    assert lost
    print(len(rows),"existence decisions,",lost,"ordinary successes with no finite budget")
