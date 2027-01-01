"""Check fresh parents in order, then run both comparisons with first-occurrence maxima."""
from historyreplay_origin_control import get
from historyreplay_winner_control import check_old
from forkexit_family_control import observe


def replay(row,v):
    check_old(row,v)
    ids,g,h,rows,w,u,q,r,full,center=row
    old=set(ids)|{i for edge in g+h for i in edge}
    seen=set(ids)
    edges=[]
    for i,parents in rows:
        assert i not in seen|old and set(parents)<=seen
        seen.add(i)
        edges.extend((i,j) for j in parents)
    assert set(q)<=seen
    a=observe(g+edges,q)
    b=observe(h+edges,q)
    arm=1 if full else 2
    if not full:
        assert a[0]==r==b[0]
    assert a[arm][1]==center and (b[arm] is None or b[arm][1]!=center)
    return a,b


def run(where,build=False):
    a,b=replay(*get(where,2,[],[[2,2,4]]))
    assert a[1]!=b[1]
    c,d=replay(*get(where,2,[[0,0,0,1]],[[8,3,6,5]]))
    assert c[:2]==d[:2] and c[2]!=d[2]
    print("raw",a,b,"maximal only",c,d)
