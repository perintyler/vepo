"""Check ordinary preview with the same three traces and weight thresholds."""
from historycapacitypositive_law_control import restricted
from historycapacity_systems_control import profile,transfers,product
from historyobligations_language_control import graph


def run(where,build=False):
    ts=[((0,0),(1,0),(0,1)),((0,0),(1,0),(1,1)),((0,0),(2,0),(0,1),(2,1))]
    a=profile(graph(ts,1))
    b=profile(graph(ts,0))
    assert not transfers(a,b) and transfers(b,a)
    for floor,ceiling in product(range(12),range(7)):
        assert restricted(a,b,floor,ceiling)==(2*ceiling<=floor)
    print("84 threshold comparisons with ordinary preview")
