"""Minimum exact image length need not equal normalized denominator."""
from ast import literal_eval
from historyleast_controls import execute
from historyleast_width_control import families,dims
from historyinterface_cap_control import profile


def run(where,build=False):
    src=f"""def policies : List (List Word) := {families}
#eval do
  for t in policies do
    for s in policies do
      IO.println ((List.range 5).map fun k => ((shortest k t s).getD []).length)
#eval IO.println ((shortest 2 [[0,1]] [[0,0,1,1,1,1]]).getD [])"""
    lines=execute(where,src)
    v=literal_eval(lines.pop())
    assert len(v)==6 and sum(profile(v))==3
    assert len(lines)==49
    for i,row in enumerate(lines):
        t,s=divmod(i,7)
        choices=dims(families[t],families[s])
        assert literal_eval(row)==[min((l for b,l in choices if b<=k),default=0) for k in range(5)]
    print("245 capped lengths and a length-six exact image with ratio denominator three")
