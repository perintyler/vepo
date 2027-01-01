"""Complete graph and one omission per shortcut at six sites."""
from itertools import combinations
from historyshortcuts_pairs_control import gaps
from historyshortcuts_scan_control import check


def run(where,build=False):
    ids=[2,0,4,5,1,3]
    g=list(combinations(ids,2))
    cases=[(g,g)]+[(g,[e for e in g if e!=p]) for p in gaps(ids)]
    used=check(where,6,ids,cases)
    assert used==[10]+list(range(1,11))
    print(len(cases),"saturated comparisons, lengths",used)
