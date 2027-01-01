"""Exhaust fixed trial allocations and mask positions independently."""
from ast import literal_eval
from itertools import combinations, product
from forkbit_controls import execute


def run(where,build=False):
    cases=list(product(range(1,5),range(5)))
    src="".join(f"#eval IO.println (arranged {n} {e})\n" for n,e in cases)
    out=execute(where,src)
    tries=masks=0
    for (n,e),line in zip(cases,out,strict=True):
        xs=[0,*range(2,n+2)]
        pairs=list(combinations(range(n+1),2))
        hist=[]
        for allocation in product(range(e+2),repeat=n+1):
            tries+=1
            if all(allocation[i]+allocation[j]>e for i,j in pairs):
                hist.append((sum(allocation),allocation[0]))
        plan=literal_eval(line)
        assert set(plan)<=set(xs)
        assert len(plan)==min(hist)[0]==(e+1)//2+n*((e+2)//2)
        assert min(m for m,b in hist if b==0)==n*(e+1)
        for lost in combinations(range(len(plan)),e):
            masks+=1
            assert len({tuple(i==c for k,c in enumerate(plan) if k not in lost) for i in xs})==len(xs)
        # One more loss can hide a cheapest pair.
        assert plan.count(0)+plan.count(2)==e+1
    print(tries,"allocations,",masks,"masks, both minima confirmed for every tested budget")
