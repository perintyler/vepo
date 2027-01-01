"""The reach trigger includes targets with no fitting mixed word."""
from ast import literal_eval
from historybudget_controls import execute
from historyinterface_cap_control import profile


def mixed(words):
    return {profile(w) for w in words if len(set(w))>1}


def run(where,build=False):
    pp=[[],[[0,0]],[[1,0]],[[0,1,1]],[[0,1,2]],[[0,1,2,3],[0,1,2]],[[8,7],[0,1,2]]]
    code=f"""def ps : List (List Word) := {pp}
#eval do
  for s in ps do
    IO.println (ps.map fun t => (raw t s).getD 0)"""
    lines=execute(where,code)
    assert len(lines)==len(pp)
    for row,s in zip(lines,pp):
        def want(t):
            a,b=mixed(t),mixed(s)
            return 2 if b and not a else min(map(len,b-a),default=0)
        assert literal_eval(row)==list(map(want,pp))
    print("49 first failures including oversized targets and missing reach")
