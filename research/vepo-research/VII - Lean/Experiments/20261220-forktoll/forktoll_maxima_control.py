"""Compare the claimed stable cut with a visible-tip countercontrol."""
from itertools import permutations
from forktoll_controls import execute
from forkexit_family_control import observe,outcome


def chain(x,y,b,k):
    path=[x]+list(range(b,b+k))+[y]
    return list(zip(path,path[1:]))


def verify(where,cases):
    src="""def readToll (g : Edges) (w : Word) : IO Unit :=
  IO.println (AuditWalk.run g w (WalkLayers.book g w))
#eval do
"""
    for g,w in cases:
        src+=f"  readToll {g} {w}\n"
    lines=execute(where,src)
    for line,(g,w) in zip(lines,cases,strict=True):
        m,a,b=observe(g,w)
        assert line==f"(some ({m}, ({outcome(a)}, {outcome(b)})))",line


def run(where,build=False):
    ids=[2,3,4]
    g=[(x,1) for x in ids]
    tops=[10,11,12]
    ext=[(t,x) for t,y in zip(tops,ids) for x in ids if x!=y]
    w=[2,3,2]+tops+[12,4]
    cases=[]
    for x,y in permutations(ids,2):
        alt=g+chain(x,y,5,3)
        cases.extend([(alt+ext,w),(alt,[x,y,x])])
        assert observe(g+ext,w)[0]==observe(alt+ext,w)[0]==tops
        assert observe(g,[x,y,x])[0]==[x,y]
        assert observe(alt,[x,y,x])[0]==[x]
    verify(where,cases)
    print("6 unchanged maximal lists with repeated inputs and 6 visible contrasts")
