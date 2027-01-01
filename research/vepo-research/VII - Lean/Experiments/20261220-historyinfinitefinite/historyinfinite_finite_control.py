"""Select one distinct source for every canonical target test."""
from ast import literal_eval
from historyinfinite_controls import execute
from historybudget_curve_control import prediction


def run(where,build=False):
    sets=[[],[[]],[[0,1]],[[0,0,1],[0,1,2]],[[0,0,0,1],[0,1,2,3]]]
    src=f"""def ps : List (List Word) := {sets}
#eval do
  for k in List.range 4 do
    for s in ps do
      IO.println (HistorySolver.tests k s)
      IO.println (HistorySolver.price k s)"""
    it=iter(execute(where,src))
    for k in range(4):
        for s in sets:
            tests=literal_eval(next(it))
            price=int(next(it))
            t=[list(range(len(v))) for v in tests]
            assert len(t)<=price and prediction(k,1,1,t,s)
    assert not list(it)
    print("20 extractions at or below canonical test count")
