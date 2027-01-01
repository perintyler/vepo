"""Recover all two-element response classes and test the outsider criterion."""
from historyviewfiber_controls import execute
from historyviewadaptive_paths_control import ranks,product,subsets,literal_eval,model,view,adequate


def classes(keys):
    n=len(keys[0])
    menus={(0,)*n}
    for key in keys:
        menus|={ranks(list(zip(old,key))) for old in menus}
    return {tuple(i for i in range(n) if row[i]==k) for row in menus for k in set(row)}


def pairs(keys):
    n=len(keys[0])
    return {(a,b) for a in range(n) for b in range(a+1,n)
            if all(any(q[a]==q[b]!=q[z] for q in keys) for z in range(n) if z not in (a,b))}


def coordinates(n):
    return [tuple(x>>i&1 for x in range(2**n)) for i in range(n)]


def run(where,build=False):
    keys=coordinates(2)
    for extra in product(range(3),repeat=4):
        qs=keys+[extra]
        assert pairs(qs)=={g for g in classes(qs) if len(g)==2}
    print("81 extra ternary observations with coordinate reads")
