"""A jointly unaffordable full set can conceal a failing feasible subset."""
from historyviewdiagnose_split_control import execute,literal_eval,intro,validate
from itertools import combinations


def run(where,build=False):
    code=intro+"""#eval do
  for n in [:6] do
    IO.println (choices n [1,0,3,2])
  IO.println (probe [0,1,2] [0,1,2] [0,1,2] [2,2,1,1,1] [2,1,1,1,1] 7)
"""
    rows=list(map(literal_eval,execute(where,code)))
    for n,r in enumerate(rows[:6]):
        assert sorted(map(tuple,r))==sorted(t for j in range(n+1) for t in combinations([1,0,3,2],j))
    k=[0,1,2]
    validate(rows[-1],k,k,k,[2,2,1,1,1],[2,1,1,1,1],7)
    assert rows[-1][0]==2 and len(rows[-1])==3
    print("Six sublist bounds and a hidden pair failure")
