"""Independent first-success search at source parent allowance zero."""
from itertools import product
from historybudgetdag_controls import execute
from historybudget_curve_control import prediction

ps=[[],[[0,0]],[[0,1]],[[0,1,1]],[[0,1,2]],[[0,1,2,3]],[[0,1,2],[1,2]]]


def first(k,n,t,s):
    if not prediction(k,0,n,t,s):
        return -1
    if k<2 or all(len(set(w))<2 for w in s):
        return 0
    return next(d for d in range(5) if any(2<=len(set(w))<=d+2 for w in t))


def run(where,build=False):
    src=f"""def ps : List (List Word) := {ps}
#eval do
  for k in List.range 5 do
    for n in List.range 3 do
      for t in ps do
        for s in ps do
          IO.println ((minimum k n t s).getD 100)"""
    rows=execute(where,src)
    for row,args in zip(rows,product(range(5),range(3),ps,ps),strict=True):
        a=first(*args)
        assert int(row)==(a if a>=0 else 100)
    print(len(rows),"minimum budget or absent decisions")
