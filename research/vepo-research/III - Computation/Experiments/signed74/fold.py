from pathlib import Path
from itertools import product
def fold(m,n,g):
    def representative(x,y):
        if x==m and y in (0,n):return (0,n-y)
        return x,y
    transitions={}
    states=set()
    matches=True
    count=0
    for x,y in product(range(m+1),range(n+1)):
        state=representative(x,y)
        matches &= g[state]==g[x,y]
        states.add(state)
        for r,s in [(0,1),(0,-1),(1,0),(-1,0)]:
            q=x+r,y+s
            if q in g:
                entry=(representative(*q),q)
                assert transitions.setdefault((state,r,s),entry)==entry
                count+=1
    assert len(states)==(m+1)*(n+1)-2
    return matches,count
# Each transition even recovers exact destination coordinate for lookup.
X=Path(__file__).parent
from collections import Counter
cost=Counter()
source=(X/'test.py').read_text()
exec(source[source.index('def clique(adj):'):source.index('def analyze(g):')])
total=gaps=0
for mask in range(512):
    g={(x,y):(mask>>(3*x+y))&1 for x in range(3) for y in range(3)}
    ok,num=fold(2,2,g)
    total+=num
    pts=sorted(g)
    forbid={(i-x,j-y) for x,y in pts for i,j in pts if g[x,y]!=g[i,j]}
    adj=[sum(1<<z for z,(i,j) in enumerate(pts) if (i-x,j-y) in forbid) for x,y in pts]
    l=len(clique(adj))
    shape=quotient(g,sorted(forbid),l)
    if len({key(shape,*p) for p in pts})>l:
        gaps+=1
        if not ok:print('open',mask)
print('gaps',gaps)
print('both synthetic',total)
g={(x,y):(x,y) for x in range(7) for y in range(7)}
print('post 7x7',fold(6,6,g))
