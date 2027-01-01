"""Enumerate unary, single-site and two-site trial budget options."""
from itertools import combinations
from historybranchtrials_arm_control import branches,product,choices,view
from historybranchreduced_law_control import subsets


def run(where,build=False):
    count=0
    for n in range(3):
        graphs=[branches(n,s) for s in product([False,True],repeat=n)]
        opts=[]
        for ps in [None,*choices(n)]:
            for qs in ([None] if ps is None else [None,*choices(n+1)]):
                d=int(ps is not None)+int(qs is not None)
                k=max(len(ps or []),len(qs or []))
                if k>2:
                    continue
                extra=[(n+2,x) for x in ps or []]+[(n+3,x) for x in qs or []]
                words=subsets(range(n+2+d))
                sig=[tuple(view(g+extra,w)[2] for w in words) for g in graphs]
                diff=frozenset((i,j) for i,j in combinations(range(len(graphs)),2)
                               if sig[i]!=sig[j])
                opts.append((d,k,diff))
        for m,d,k in product(range(3),repeat=3):
            sets={z for a,b,z in opts if a<=d and b<=k}
            need=len(graphs)*(len(graphs)-1)//2
            got=any(len(set().union(*ds))==need for ds in product(sets,repeat=m))
            assert got==(n==0 or (m>=1 and d>=1 and k>=2 and (d>=2 or (m>=2 and n>=2))))
            count+=1
    print(count,"budget combinations")
