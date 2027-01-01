"""Independent finite checks of all nine branches with arbitrary finite policy lists."""
from ast import literal_eval
from itertools import product
from historybudget_controls import execute
from historyinterface_cap_control import project
from historybudget_raw_control import mixed
from historyrefine_policy_control import covers


def prediction(k,m,n,t,s):
    a,b=mixed(t),mixed(s)
    if k<2 or not b:
        return True
    if not a or (m<2 and n>=2):
        return False
    required=project(s,k) if n else {p for p in b if len(p)<=k}
    if m==0:
        return required<=a
    return all(any(covers(p,q) for p in a) for q in required)


def run(where,build=False):
    pp=[[],[[]],[[7,7]],[[0,1]],[[0,0,1]],[[0,1,2]],[[0,0,0,1]],[[7,8],[8,7,6]]]
    code=f"""def ps : List (List Word) := {pp}
#eval do
  for m in List.range 3 do
    for n in List.range 3 do
      for s in ps do
        IO.println (ps.map fun t => (cutoff m n t s).getD 0)"""
    lines=execute(where,code)
    assert len(lines)==9*len(pp)
    total=0
    for row,(m,n,s) in zip(lines,product(range(3),range(3),pp),strict=True):
        for x,t in zip(literal_eval(row),pp,strict=True):
            for k in range(4):
                assert (not x or k<x)==prediction(k,m,n,t,s),(k,m,n,t,s,x)
                total+=1
    print(total,"decisions over nine branches and four old interface caps")
