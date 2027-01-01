from itertools import permutations
import reordering,os
from pathlib import Path
assert Path(reordering.__file__).parent==Path(os.environ['PYTHONPATH'])
cost=0
def tick(n=1):
    global cost
    assert cost+n<=650000
    cost+=n
def stage(p,h):
    pair=[('a'+str(i),'b'+str(i)) for i in range(p)]
    R=sum(pair,())
    C=tuple('c'+str(i) for i in range(p-1))
    P=tuple('t'+str(i) for i in range(h))
    start=R+P+C
    end=C+P+R
    conditions=[]
    for i,c in enumerate(C):
        for x in pair[i]:conditions.append(((x,c),(P[-1],)))
        for x in pair[i+1]:conditions.append(((P[0],),(x,c)))
    for a,b in pair:
        for g in range(1,h,2):
            y,x=(a,b) if g%4==1 else (b,a)
            conditions.append(((P[g-1],x),(P[g],y)))
    def demands(w):
        return {(i,g) for i,(a,b) in enumerate(pair) for g in range(1,h,2)
            if min(w.index(a),w.index(b))<w.index(P[g]) and max(w.index(a),w.index(b))>w.index(P[g-1])}
    model=reordering.Schedule(start,P,tuple(conditions))
    route=model.plan(start,end)
    assert route.connected and model.verify(start,end,route)
    tick(len(route.swaps)+1)
    w=start
    got=set()
    for i in route.swaps:
        w=w[:i]+(w[i+1],w[i])+w[i+2:]
        d=demands(w)
        assert len(d)<=1
        got.update(d)
    assert len(got)==p*(h//2)
    if p==1 or (p==2 and h<=4):
        def interleave(prefix,left,j):
            if not left and j==h:
                yield prefix
            if j<h:yield from interleave(prefix+(P[j],),left,j+1)
            for x in left:yield from interleave(prefix+(x,),tuple(y for y in left if y!=x),j)
        cnt=0
        for w in interleave((),R+C,0):
            tick()
            if all(max(map(w.index,x))>min(map(w.index,y)) for x,y in conditions):
                cnt+=1
                assert len(demands(w))<=1
        print(p,h,len(got),cnt)
for p in (1,2,3):
    for h in range(2,7):stage(p,h)
print('cost',cost)
