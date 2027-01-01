"""Cap, minimum projected length and original width have different roles."""
from historytips_origin_control import get
from historyreplay_wire_control import replay


def run(where,build=False):
    t=[[0,0,1]]
    s=[[0,1,2],[0,0,0,1]]
    assert get(where,1,t,s) is None and get(where,3,s,s) is None
    for k,m,d in [(2,4,2),(3,3,3)]:
        row,v=get(where,k,t,s)
        x,y=replay(row,v)
        assert len(v)==m and len(row[3])==d and len(row[0])==k
        assert row[8] and x[1][1]!=y[1][1]
        print("cap",k,"raw length",m,"rows",d,"winner change",x[1],y[1])
