"""Compare direct matching with normalized sorted counts, including repeated symbols."""
from ast import literal_eval
from itertools import combinations_with_replacement
from historybudget_controls import execute
from historyinterface_cap_control import profile


def run(where,build=False):
    words=[list(w) for n in range(4) for w in combinations_with_replacement(range(3),n)]
    words.extend([[4,1,1,4],[9,4,4,9,4,4],[0,0,0,1]])
    code=f"""def ws : List Word := {words}
#eval do
  for v in ws do
    IO.println (ws.map fun u => if direct u v then 1 else 0)"""
    lines=execute(where,code)
    assert len(lines)==len(words)
    for row,v in zip(lines,words):
        if len(set(v))>=2:
            assert literal_eval(row)==[int(profile(u)==profile(v)) for u in words]
    print(len(words)*sum(len(set(w))>=2 for w in words),"mixed-target profile comparisons")
