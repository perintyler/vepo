"""Compare against an unrestricted binary continuation outside the cap."""
from historydeepdag_edges_control import graphs
from historydeep_binary_control import probe
from historyboth_entry_control import view


def compare(d,h,g):
    edges,w=probe(d+2)
    assert 3*d+7<100
    assert view(h+edges,w)==(w,2,2)
    assert view(g+edges,w)==(w,100,100)
    # Removing the branch from one tip to its exposed site leaves just the fresh rival.
    short=[e for e in edges if e[1]!=0]
    assert view(h+short,w)==view(g+short,w)==(w,100,100)


def run(where,build=False):
    for d,h,g in graphs(where,list(range(20))):
        compare(d,h,g)
    print("20 binary distinctions with equal negative controls")
