"""Check maximal failures, an independent bridge and a nonstatic mask."""
from ast import literal_eval
from suite_controls import execute
from suite_batch_control import emit, subsets
from suite_probe_control import passes


def run(where,build=False):
    hi=[(3,1),(3,2),(1,0),(2,0),(5,4)]
    ids=[0,3,4,5]
    suite=[(w,c,n) for w,(c,n) in literal_eval(execute(where,emit(hi,ids))[0])]
    assert {c for w,c,n in suite}==set(ids)
    bad={frozenset(lo):{r[1] for r in suite if not passes(lo,r)} for lo in subsets(hi)}
    bad={k:v for k,v in bad.items() if v}
    frontier={g for g in bad if not any(g<h for h in bad)}
    cuts={frozenset(hi)-g for g in frontier}
    assert cuts=={frozenset([hi[-1]])}|{frozenset([i,j]) for i in (hi[0],hi[2])
                                        for j in (hi[1],hi[3])}
    for mask in subsets(ids):
        assert (all(bad[g]&set(mask) for g in frontier)==
                all(v&set(mask) for v in bad.values())==({0,4}<=set(mask)))
    # Only allow reporting losses on maximal failures.
    caught=lambda g: bool(bad[g]) and g in frontier
    assert all(map(caught,frontier)) and not caught(frozenset())
    assert all(frozenset(hi)-{e} not in bad for e in hi[:-1])
    print(len(bad),"failures,",len(cuts),"maximal, 16 masks and dynamic refusal")
