"""Compare packet sizes and absence to independent finite predictions."""
from ast import literal_eval
from itertools import product
from historybudget_curve_control import prediction
from historyartifact_controls import execute


def run(where,build=False):
    pp=[[],[[7,7]],[[0,1]],[[0,0,1]],[[0,1,2]],[[0,1],[0,0,1]]]
    code=f"""def ps : List (List Word) := {pp}
#eval do
  for m in [0,1,3] do
    for n in [0,1,4] do
      for s in ps do
        for t in ps do
          let a := ((run m n t s).map number).getD 0
          IO.println (a :: ((List.range 4).map fun k => ((atCap k m n t s).map number).getD 0))"""
    total=failed=0
    for line,(m,n,s,t) in zip(execute(where,code),product([0,1,3],[0,1,4],pp,pp),strict=True):
        first=next((k for k in range(4) if not prediction(k,m,n,t,s)),0)
        assert literal_eval(line)==[first]+[first if first<=k else 0 for k in range(4)]
        total+=1
        failed+=int(first>0)
    print(total,"global results and",4*total,"cap filters,",failed,"finite first failures")
