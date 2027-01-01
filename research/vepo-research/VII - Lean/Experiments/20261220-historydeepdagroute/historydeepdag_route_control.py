"""Check private candidates and the actual minimum at the sink."""
from historydeepdag_edges_control import graphs
from walk_local_control import distances
from range_order_control import answer


def run(where,build=False):
    n=0
    for d,h,g in graphs(where,list(range(18))):
        for i,es in enumerate([h,g]):
            a,b=distances(es,0),distances(es,1)
            assert set(a)&set(b)=={2}
            assert a[2]==d+2+i and b[2]==d+2
            for x in range(1,5):
                for y in range(1,5):
                    assert answer(es,[0]*x+[1]*y)==(a[2]*x+b[2]*y,2)
                    n+=1
    print(n,"mixed scores checked on actual edge lists")
