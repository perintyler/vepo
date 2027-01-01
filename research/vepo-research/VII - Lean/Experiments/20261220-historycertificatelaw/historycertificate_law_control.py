"""Cross-check absence, minimum and every printed witness across the parent table."""
from itertools import product
from historycertificate_line_control import replay
from historybudget_curve_control import prediction


def run(where,build=False):
    pp=[[],[[7,7]],[[0,1]],[[1,0,1]],[[0,1,2]],[[0,1],[1,0,1]]]
    cases=list(product([1,2,3],[0,1,3],[0,1,4],pp,pp))
    bulk=f"""  let ps : List (List Word) := {pp}
  for k in [1,2,3] do
    for m in [0,1,3] do
      for n in [0,1,4] do
        for t in ps do
          for s in ps do
            out k m n t s
"""
    total=0
    branches=set()
    for case,result in zip(cases,replay(where,cases,bulk),strict=True):
        k,m,n,t,s=case
        assert (result is None)==prediction(*case)
        if result is not None:
            assert result[0]==next(i for i in range(k+1) if not prediction(i,m,n,t,s))
            total+=1
            branches.add((m,n))
    assert len(branches)==9
    print(len(cases),"cases,",total,"replayed failures, all nine parent branches")
