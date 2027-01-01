"""Small matrix of independent width, length and interface limits."""
from historyrawcap_controls import execute
from historyinterface_cap_control import project,profile
from historyrawcap_lift_control import raw_source
from ast import literal_eval


def run(where,build=False):
    ws=[literal_eval(line) for line in execute(where,
        "#eval do\n  for k in [2,3,4,5] do IO.println (twice (k+1))")]
    total=0
    for k,w in enumerate(ws,2):
        assert len(set(w))==k+1 and len(w)==k+2
        q=raw_source(w,k)
        assert project([w],k,True)<={profile(u) for u in q}
        assert project([w],2)-project(q,2)
        for d in range(k+3):
            for m in range(k+4):
                available=len(w)<=m and len(set(w))<=d
                assert available==(m>k+1 and d>k)
                total+=1
    print(total,"cap combinations checked against the sharp witness")
