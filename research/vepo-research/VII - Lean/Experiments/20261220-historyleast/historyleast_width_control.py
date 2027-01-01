"""Compute all feasible dimensions independently before minimizing."""
from ast import literal_eval
from historyleast_controls import execute
from historycover_law_control import images,faces
from historyrefine_policy_control import covers
from historyinterface_cap_control import profile


families=[[],[[11]],[[0,1]],[[1,1,0]],[[2,3,4]],[[0,0,0,1]],[[0,1,2],[0,0,0,1]]]


def dims(t,s):
    qs={profile(w) for w in t if len(set(w))>=2}
    return {(len(set(v)),len(v)) for w in s for r in faces(w)
            for v in images(r,range(len(set(r)))) if len(set(v))>=2 and
            not any(covers(q,profile(v)) for q in qs)}


def run(where,build=False):
    src=f"""def policies : List (List Word) := {families}
#eval do
  for t in policies do
    for s in policies do IO.println ((narrowest t s).getD [])"""
    lines=execute(where,src)
    assert len(lines)==49
    for i,row in enumerate(lines):
        t,s=divmod(i,7)
        choices=dims(families[t],families[s])
        v=literal_eval(row)
        if choices:
            assert len(set(v))==min(k for k,_ in choices)
            assert (len(set(v)),len(v)) in choices
        else:
            assert v==[]
    print("49 unrestricted decisions and least interface sizes")
