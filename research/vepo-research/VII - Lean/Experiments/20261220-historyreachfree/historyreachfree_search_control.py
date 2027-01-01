"""Enumerate labeled DAGs on at most four sites via all topological orders."""
from itertools import combinations,permutations,product
from range_order_control import answer
from walk_local_control import distances


def graphs(n):
    seen=set()
    for p in permutations(range(n)):
        arcs=list(combinations(p,2))
        for mask in product([0,1],repeat=len(arcs)):
            g=tuple(sorted(e for e,b in zip(arcs,mask) if b))
            if g not in seen:
                seen.add(g)
                yield list(g)


def run(where,build=False):
    for n in [2,3,4]:
        signatures={}
        count=0
        collisions=0
        for g in graphs(n):
            count+=1
            ds=[distances(g,i) for i in range(n)]
            for x,y in combinations(range(n),2):
                key=x,y,answer(g,[x,y])
                reach=y in ds[x],x in ds[y]
                if signatures.setdefault(key,reach)!=reach:
                    collisions+=1
        assert count=={2:3,3:25,4:543}[n]
        assert bool(collisions)==(n==4)
        print(n,"vertices,",count,"DAGs,",collisions,"pair conflicts with first representative")
