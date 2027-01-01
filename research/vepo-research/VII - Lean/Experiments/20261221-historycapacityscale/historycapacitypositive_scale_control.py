"""Run the Lean transformation, checking each list independently."""
from historycapacitypositive_controls import execute
from historyresidence_budget_control import fits
from ast import literal_eval
from itertools import product


def run(where,build=False):
    script="""#eval do
  for m in [:5] do
    for n in [:3] do
      for b in [:5] do
        let c : Cap Nat := ⟨n,b,fun k => k+1⟩
        let d := BudgetOrder.raise m c
        IO.println [d.entries,d.bytes,d.weight 0,d.weight 1]
"""
    lines=execute(where,script)
    count=0
    for (m,n,b),line in zip(product(range(5),range(3),range(5)),lines,strict=True):
        x,y,*w=literal_eval(line)
        assert y>=m and x==n
        for row in [[],[0],[1],[0,1]]:
            assert fits((n,b,(1,2)),row)==fits((x,y,w),row)
            count+=1
    print(count,"scaled list checks")
