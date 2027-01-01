"""Explicit separating binary schedule outside the source horizon."""
from historydeep_distance_control import fork
from historyboth_entry_control import view
from range_order_control import answer


def probe(k):
    c=100
    a=[*range(101,102+k),c]
    b=[*range(150,151+k),c]
    edges=list(zip(a,a[1:]))+list(zip(b,b[1:]))+[(a[0],0),(b[0],1)]
    return edges,[a[0],b[0]]


def run(where,build=False):
    for k in range(3,25):
        h,g=fork(k)
        rows,w=probe(k)
        assert max(sum(x==i for x,_ in rows) for i,_ in rows)==2
        assert view(h+rows,w)==(w,2,2)
        assert view(g+rows,w)==(w,100,100)
        assert answer(h+rows,w)==(2*k+2,2)
        assert answer(g+rows,w)==(2*k+2,100)
        assert view(h,[0,1])==view(g,[0,1])
        assert answer(h,[0,1])!=answer(g,[0,1])
    print("22 binary witnesses switched both picks at equal cost and changed old cost only")
