"""Compare the finite decision on representative zero through three ID caps."""
from ast import literal_eval
from historyboth_controls import execute
from historyline_link_control import get
from historyreplay_wire_control import replay


def run(where,build=False):
    pair=[[0,1]]
    triple=[[0,1,2]]
    repeated=[[0,0,1]]
    cases=[(pair,triple,[1,1,0,0]),(repeated,triple,[1,1,1,0]),
           (triple,repeated,[1,1,1,1]),([],[[4,4]],[1,1,1,1])]
    for t,s,expect in cases:
        code=f"#eval (List.range 4).map fun k => if HistorySolver.accept k {t} {s} then 1 else 0"
        assert literal_eval("".join(execute(where,code)))==expect
        print(t,s,expect)
    row,v=get(where,3,repeated,triple)
    assert len(row[0])==3 and all(len(ps)==1 for _,ps in row[3])
    x,y=replay(row,v)
    assert x[1][1]!=y[1][1]
    print("failed unary comparison",x,y)
