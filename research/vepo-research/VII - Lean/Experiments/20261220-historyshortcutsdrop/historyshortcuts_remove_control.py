"""A missing optional edge stays invisible on other unordered endpoint pairs."""
from itertools import permutations,combinations,product
from historyunknown_raw_control import emit,answer
from historyshortcuts_pairs_control import gaps


def run(where,build=False):
    cases=list(product(range(4),range(4),range(1,6)))
    qs=dict(zip(cases,emit(where,cases),strict=True))
    comparisons=0
    for ids in permutations(range(4)):
        g=list(combinations(ids,2))
        for i,j in gaps(ids):
            h=[e for e in g if e!=(i,j)]
            changes=[]
            for (x,y,k),ext in qs.items():
                comparisons+=1
                if answer(g+ext,[x,100])[1]!=answer(h+ext,[x,100])[1]:
                    changes.append((x,y,k))
                    assert {i,j}=={x,y}
            assert (i,j,2+int(i<j)) in changes
    print(comparisons,"oriented probes under single shortcut deletions")
