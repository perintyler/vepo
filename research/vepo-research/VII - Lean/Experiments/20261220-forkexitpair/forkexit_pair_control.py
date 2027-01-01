"""Do not assume that the target wins every comparison it ties on total."""
from itertools import combinations
from forkexit_family_control import execute,observe,outcome
from forkexit_minimum_control import nearest


def run(where,build=False):
    ids=[1,3,4]
    w=[6,7,8]
    g=[(x,2) for x in ids]+[(t,x) for t,y in zip(w,ids) for x in ids if x!=y]
    g+=[(6,9),(9,10),(10,11),(11,1)]
    assert [nearest(g,t,ids) for t in w]==[set(ids)-{x} for x in ids]
    worlds=[g]+[g+[(a,0),(b,0)] for a,b in combinations(ids,2)]
    src=f"""#eval do
  let w : Word := {w}
  for g in ({worlds} : List Edges) do
    IO.println (AuditWalk.run g w (WalkLayers.book g w))
"""
    lines=execute(where,src)
    for j,(line,es) in enumerate(zip(lines,worlds,strict=True)):
        m,a,b=observe(es,w)
        assert m==w and a==b==(6,0 if j else 1)
        assert line==f"(some ({m}, ({outcome(a)}, {outcome(b)})))"
    print("Every pair changes the answer at cost six. The target 2 never wins.")
