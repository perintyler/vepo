"""Cap, minimum projected length and original width have different roles."""
from historyline_link_control import get
from historyreplay_wire_control import replay


def run(where,build=False):
    from itertools import permutations
    from forkexit_family_control import observe
    row,v=get(where,2,[[0,1]],[[0,1,2]])
    ids,g,h,rows,w,u,q,r,full,center=row
    assert full and len(set(v))==2
    x,y=replay(row,v)
    assert x[1][1]!=y[1][1]
    for order in permutations(ids+q,3):
        assert observe(g,order)==observe(h,order)==(list(order),None,None)
    print("sixty zero-parent namings agree, one-parent witness",x,y)
    t=[[0,0,1]]
    s=[[0,1,2],[0,0,0,1]]
    assert get(where,1,t,s) is None and get(where,3,s,s) is None
    for k,m,d in [(2,4,2),(3,3,3)]:
        row,v=get(where,k,t,s)
        x,y=replay(row,v)
        assert len(v)==m and len(row[3])==d and len(row[0])==k
        assert row[8] and x[1][1]!=y[1][1]
        print("cap",k,"raw length",m,"rows",d,"winner change",x[1],y[1])
