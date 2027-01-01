"""Construct all failure alternatives and verify target selection."""
from historycertificate_line_control import replay


def run(where,build=False):
    a=[0,1]
    b=[0,0,1]
    c=[3,2,1]
    cases=[(2,0,0,[],[[],[4,4],c]),(2,2,0,[[]],[c]),(2,1,2,[a],[a]),
           (2,0,2,[b],[c]),(2,1,0,[a],[c,b]),(2,0,0,[b],[c,a]),
           (2,0,1,[b],[c]),(2,2,1,[a],[c])]
    for i,(size,w,rows,q,u,v) in enumerate(replay(where,cases)):
        assert size==2
        if i<2:
            assert w==c and u[0]!=v[0] and not any(ps for _,ps in rows)
        elif i<4:
            assert len(rows)==len(set(w))+7 and u[1]==1 and v[1]!=1
        elif i<6:
            assert not rows and w==q==[b,a][i-4]
        else:
            assert len(rows)==len(set(w)) and all(len(ps)==1 for _,ps in rows)
    print(len(cases),"target selections, all failure alternatives")
