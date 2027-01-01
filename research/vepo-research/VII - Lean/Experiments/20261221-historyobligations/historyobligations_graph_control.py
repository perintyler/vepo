"""Solve small graph constraints by enumerating every joint assignment."""
from itertools import product,combinations
from historyresidence_budget_control import fits,subsets


def models(n,edges,starts,cap):
    sets=[set(s) for s in subsets(range(len(cap[2]))) if fits(cap,s)]
    for row in product(sets,repeat=n):
        if any(row[s] for s in starts):
            continue
        if all((not h or k in row[s]) and row[t]<=row[s]|{k} for s,k,h,t in edges):
            yield row


def forced(n,edges):
    row=[{k for i,k,h,j in edges if h and k is not None and i==s} for s in range(n)]
    for _ in range(n):
        for s,k,h,t in edges:
            row[s].update(row[t]-{k})
    return row


def test(n,edges,starts,cap):
    row=forced(n,edges)
    return (not any(h and k is None for s,k,h,t in edges) and
            not any(row[s] for s in starts) and all(fits(cap,r) for r in row))


def small():
    arcs=list(product(range(2),[None,0,1],[False,True],range(2)))
    for n in range(3):
        yield from combinations(arcs,n)


def run(where,build=False):
    count=0
    for g,starts,cap in product(small(),[[],[0],[0,1]],[(1,1,(0,1)),(2,1,(1,1))]):
        assert test(2,g,starts,cap)==bool(list(models(2,g,starts,cap)))
        count+=1
    print(count,"two-state constraint systems")
