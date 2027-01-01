"""Verify the union of recovered coordinates for two arbitrary parent sets."""
from historybranchtrials_arm_control import branches,product,choices,append,view,favors


def run(where,build=False):
    count=0
    for n in range(1,4):
        masks=choices(n)
        table={}
        for ps in masks:
            table[tuple(ps)]=[tuple(view(append(n,branches(n,s),ps),[i,n+2])[2]
                                for i in range(2,n+2)) for s in product([False,True],repeat=n)]
        for p,q in product(table,repeat=2):
            seen={i for u in [p,q] if favors(u) for i in range(2,n+2) if i not in u}
            assert len(set(zip(table[p],table[q],strict=True)))==2**len(seen)
            count+=1
    print(count,"two-trial mask comparisons")
