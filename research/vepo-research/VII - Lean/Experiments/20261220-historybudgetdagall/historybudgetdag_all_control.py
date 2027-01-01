"""Check first failing exposed cap for all parent regimes."""
from itertools import product
from historybudgetdag_zero_control import ps
from historybudgetdag_controls import execute
from historybudget_curve_control import prediction


def run(where,build=False):
    src=f"""def ps : List (List Word) := {ps}
#eval do
  for m in List.range 3 do
    for n in List.range 3 do
      for t in ps do
        for s in ps do
          IO.println ((cutoff m n t s).getD 100)"""
    rows=execute(where,src)
    count=0
    for row,(m,n,t,s) in zip(rows,product(range(3),range(3),ps,ps),strict=True):
        for k in range(5):
            ok=prediction(k,m,n,t,s) if n<2 else k<2 or all(len(set(w))<2 for w in s)
            assert (k<int(row))==ok
            count+=1
    print(count,"old-cap threshold checks")
