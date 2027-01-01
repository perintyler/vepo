"""Enumerate all old-entry assignments, preserving occurrence counts."""
from itertools import product
from historymutual_controls import execute
from historymutual_center_control import ratio


def raw(u,w):
    for values in product(sorted(set(w)),repeat=len(set(u))):
        f=dict(zip(sorted(set(u)),values,strict=True))
        if ratio([f[x] for x in u],w):
            return True
    return False


words=[[],[0],[0,1],[1,1,2],[0,1,0,1],[0,0,1,2],[1,2,3],[1,2,2,3,3],[0,1,2,3]]
targets=[[0,1],[0,1,1],[1,1,0,0],[2,2,2,0],[0,1,2],[2,2,1,0]]


def run(where,build=False):
    src=f"""def us : List Word := {words}
def ws : List Word := {targets}
#eval do
  for u in us do
    for w in ws do
      IO.println (!u.isEmpty && HistorySingle.realizes u w)"""
    result=[x=="true" for x in execute(where,src)]
    assert result==[raw(u,w) for u in words for w in targets]
    print(len(result),"raw image comparisons,",sum(result),"successful")
