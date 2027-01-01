"""Pruning on equivalent and strictly ordered requirements."""
from ast import literal_eval
from itertools import product
from historysolver_controls import execute
from historyadd_union_control import maxima
from historyinterface_cap_control import profile


def run(where,build=False):
    words=[[0,1],[0,1,1],[2,2,7],[0,1,2],[0,0,0,1]]
    cases=list(product(words,repeat=3))
    src=f"""def policies : List (List Word) := {list(map(list,cases))}
#eval do
  for ws in policies do IO.println (prune ws)"""
    for ws,line in zip(cases,execute(where,src),strict=True):
        retained=literal_eval(line)
        goal=maxima(set(map(profile,ws)))
        assert len(retained)==len(goal) and set(map(profile,retained))==goal
        assert all(w in ws for w in retained)
    assert maxima({(1,1),(1,2)})=={(1,2)}
    print(len(cases),"triples, alternative orders, equal profiles and one-way redundancy")
