"""Check minimum failing cap predictions on sparse policies in every branch."""
from ast import literal_eval
from itertools import product
from historycut_controls import execute
from historybudget_curve_control import prediction


def run(where,build=False):
    pair=[7,2]
    triple=[4,8,2]
    rep=[2,2,7]
    pp=[[],[pair],[triple],[rep],[pair,rep],[pair,triple,rep],[[9,7,2,2]]]
    code=f"""def ps : List (List Word) := {pp}
#eval do
  for m in [0,1,5] do
    for n in [0,1,7] do
      for s in ps do
        IO.println (ps.map fun t => (HistoryBudget.cutoff m n t s).getD 0)"""
    total=0
    for row,(m,n,s) in zip(execute(where,code),product([0,1,5],[0,1,7],pp),strict=True):
        for x,t in zip(literal_eval(row),pp,strict=True):
            assert x==next((k for k in range(4) if not prediction(k,m,n,t,s)),0)
            total+=1
    print(total,"thresholds across finite lists with zero, one and larger allowances")
