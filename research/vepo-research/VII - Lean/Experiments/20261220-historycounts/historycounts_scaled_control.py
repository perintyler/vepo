"""Compare the Lean Boolean with normalized fractions and reject a set shortcut."""
from itertools import combinations_with_replacement
from historyinterface_cap_control import profile
from historycounts_controls import execute


def run(where,build=False):
    words=[list(w) for d in range(2,6) for w in combinations_with_replacement(range(3),d)
           if len(set(w))>=2]
    words.extend([[9,2,9,2,2,2],[5,3,4,4,4,4],[5,5,5,6,6,6,7,7,7]])
    u,v=[0,1,2,2,3,3,3,4,4,4],[0,1,1,2,2,3,3,4,4,4]
    words.extend([u,v])
    code=f"""def ws : List Word := {words}
#eval do
  for u in ws do IO.println (ws.map fun v => if equal u v then 1 else 0)"""
    from ast import literal_eval
    lines=execute(where,code)
    for w,line in zip(words,lines,strict=True):
        assert literal_eval(line)==[int(profile(w)==profile(u)) for u in words]
    assert set(profile(u))==set(profile(v)) and profile(u)!=profile(v)
    print(len(words)**2,"profile comparisons and a failure of ignoring multiplicity")
