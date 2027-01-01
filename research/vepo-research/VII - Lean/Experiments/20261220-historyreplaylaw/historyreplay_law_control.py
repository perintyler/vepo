"""Compare return values to the independent implication calculation."""
from historyleast_width_control import dims
from historyreplay_origin_control import get
from historyreplay_wire_control import replay
from historyatomic_probe_control import separates


def run(where,build=False):
    cases=[(0,[],[[10,20]]),(3,[],[]),(2,[[4,5]],[[1,2,3]]),
           (2,[[0,0,1],[0,0,0,1]],[[0,1,2,3]]),(3,[[0,0,1]],[[0,1,2]]),
           (2,[[5,5,7]],[[1,2,2,2]]),(2,[[0,0,0,1]],[[2,3,2,4]])]
    n=0
    for k,t,s in cases:
        packet=get(where,k,t,s)
        assert (packet is None)==all(b>k for b,l in dims(t,s))
        if packet is not None:
            row,v=packet
            ids,g,h=row[:3]
            assert not any(separates(g,h,ids,w) for w in t)
            replay(row,v)
            n+=1
    print(len(cases),"decisions,",n,"complete counterexamples")
