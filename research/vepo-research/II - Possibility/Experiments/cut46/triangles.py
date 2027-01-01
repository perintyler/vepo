from graphs import generate
from synthesis import _solve,_group
from line_edits import compile_family,_lines
from alignment import Budget
remaining=3500
visits=0
for t in (1,2,3):
    edges=[(j+i,j+(i+1)%3) for j in range(0,3*t,3) for i in range(3)]
    a,b,target=generate(edges)
    f=compile_family(a,b)
    q=_group(f,target)
    z={p:_lines(target[p]) for p in q}
    r=_solve(len(f.gains),f.clauses,q,z,remaining,Budget())
    remaining-=r.nodes
    visits+=r.visits
    print(t,6**t,r.nodes,r.lower,r.upper,r.visits)
    assert visits<=2000000 and r.lower<=11*t<=r.upper
    assert not r.exact or r.nodes>=6**t
