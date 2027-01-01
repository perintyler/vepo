"""Direct supply does not permit pruning projected targets by ordinary coverage."""
from ast import literal_eval
from historybudget_controls import execute
from historyinterface_cap_control import project
from historybudget_raw_control import mixed
from historyrefine_policy_control import covers


def run(where,build=False):
    pair=[0,1]
    rep=[0,0,1]
    triple=[0,1,2]
    targets=project([triple],2)
    assert targets=={(1,1),(1,2)}
    assert all(covers((1,2),p) for p in targets)
    assert targets-mixed([rep])=={(1,1)}
    pp=[[],[pair],[rep],[triple],[rep,pair],[pair,triple,rep],[[1,1,2,3]]]
    code=f"""def ps : List (List Word) := {pp}
#eval do
  for s in ps do
    IO.println (ps.map fun t => (images t s).getD 0)"""
    lines=execute(where,code)
    assert len(lines)==len(pp)
    for row,s in zip(lines,pp):
        all_images=project(s,3)
        assert literal_eval(row)==[min(map(len,all_images-mixed(t)),default=0) for t in pp]
    print("49 first failures including the missing uniform projection")
