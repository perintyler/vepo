"""Enumerate canonical target multiplicities and compare raw and full testing."""
from itertools import combinations_with_replacement
from historyinterface_cap_control import project
from historycover_law_control import images


def raw_source(w,k):
    return {tuple(sorted(v)) for v in images(w,range(k)) if len(set(v))>=2}


def run(where,build=False):
    total=0
    for k in range(4):
        for m in range(2,6):
            for w in combinations_with_replacement(range(4),m):
                if not (k<2 or len(set(w))<=k or m<=k+1):
                    continue
                q=raw_source(w,k)
                assert project([w],k)<=project(q,k)
                total+=1
    w=[0,0,1,1,2,2]
    assert len(w)>3 and len(set(w))>2
    assert project([w],2)<=project(raw_source(w,2),2)
    print(total,"safe comparisons and one successful case beyond both bounds")
