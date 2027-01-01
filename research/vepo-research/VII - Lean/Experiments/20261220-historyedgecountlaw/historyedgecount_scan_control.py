"""Check the scan on all pairs of three-site DAGs."""
from historyedgecount_lower_control import check
from historyreachfree_search_control import graphs
from itertools import product


def run(where,build=False):
    cases=list(product(graphs(3),repeat=2))
    used=[]
    for i in range(0,len(cases),125):
        used.extend(check(where,3,cases[i:i+125]))
    assert len(used)==625 and set(used)==set(range(1,7))
    print(len(used),"ordered graph pairs,",used.count(6),"full scans")
