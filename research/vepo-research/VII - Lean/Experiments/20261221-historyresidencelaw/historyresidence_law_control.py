"""Separate output failures from insufficient destination space."""
from historyresidence_budget_control import product,shortest,ok


def run(where,build=False):
    src=(3,3,(1,1,1))
    total=0
    for f in [(0,1,1),(0,0,1)]:
        good=f[1]!=f[0] and f[2]!=f[0]
        for dst in [(1,2,(1,1)),(2,2,(1,1))]:
            first=shortest(src,dst,f)
            for n in range(1,5):
                valid=True
                for t in product(list(product([None,0,1,2],[False,True])),repeat=n):
                    if not ok(src,t):
                        continue
                    encoded=[(None if x is None else f[x],b) for x,b in t]
                    replay=ok(dst,encoded) and all(x is None or (x==0)==(f[x]==f[0]) for x,b in t)
                    valid &= replay
                    total+=1
                assert valid==(good and (first is None or first>n))
    print(total,"feasible traces checking independent recognition and budget conditions")
