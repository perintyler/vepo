"""Saturation and the tie discount on interleaved layouts."""
from itertools import combinations
from forkslots_controls import execute
from forkslots_internal_control import batch
from forkslots_line_control import road
from forkexit_family_control import parse


def run(where,build=False):
    layouts=[]
    for t in range(5,10):
        for v in combinations(range(t),3):
            for i in range(1,t):
                if i not in v and any(a not in v for a in range(i)):
                    layouts.append((list(v),i,t))
    src="""#eval do
"""
    expected=[]
    for t in range(5,10):
        ids=[xs+[i] for xs,i,u in layouts if u==t]
        src+=f"""  for u in ({ids} : List Word) do
    for h in [2,3,4,5,6,20] do
      IO.println (ForkSlots.price (u.take 3) u[3]! h {t})
"""
    for xs,i,t in layouts:
        for h in [2,3,4,5,6,20]:
            expected.append(3+max(3,min(h,t-3)-int(max(xs)<i)))
    assert list(map(parse,execute(where,src)))==expected
    cases=[]
    for i in [3,7]:
        xs=[1,4,6]
        slots=[x for x in range(8) if x not in xs+[i]]
        g=road(xs,slots,1,6,i)
        cases.extend((xs,g,8,i,h) for h in [30,5,4])
    r=batch(where,cases)
    for k in [0,3]:
        assert r[k]==r[k+1] and not r[k][0] and r[k+2][0]
    print(len(expected),"length checks and two strict shorter failures")
