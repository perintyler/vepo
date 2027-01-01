"""Recover principal splits from actual modeled ID answers."""
from historyviewfiber_two_control import model,view,ranks,literal_eval,product
from historyviewprincipal_controls import execute
from itertools import combinations_with_replacement


def partition(graphs,w,mode,order):
    rows=[view(g,[order[i] for i in w]) for g in graphs]
    return ranks([r[mode] for r in rows] if mode else rows)


def menu(where,n,expression,mode):
    words=literal_eval(''.join(execute(where,f"#eval {expression} {n}")))
    graphs=[model(n,x) for x in range(2**n)]
    order=list(range(n+4))
    return {partition(graphs,w,mode,order) for w in words}


def covers(pool,key):
    return all(any(p[x]!=p[z] and all(p[y]==p[x] for y,b in enumerate(key) if b==a)
                   for p in pool) for x,a in enumerate(key) for z,c in enumerate(key) if a!=c)


def run(where,build=False):
    for n in range(4):
        raw=menu(where,n,"rawPool",1)
        patterns=range(2**n)
        expect={ranks([x&z==z for x in patterns]) for z in patterns if z}
        expect|={ranks([x&z==0 for x in patterns]) for z in patterns if z}
        assert raw==expect
        print(n,len(raw),"distinct principal splits")
