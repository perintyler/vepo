"""Finite controls for raw and maximal color probes."""
from itertools import combinations_with_replacement, product
from colors import distances, win, powerset


def maximal(rows, w):
    return tuple(y for y in dict.fromkeys(w)
                 if all(x == y or y not in rows[x] for x in w))


def see(rows, w, p, reduce=False):
    w = maximal(rows, w) if reduce else w
    if len(w) < 2:
        return None
    best = win(rows, w)
    return p(best[1]) if best is not None else None


def dark(_):
    return False


def lit(x):
    return x >= 3


H = {2: (), 1: (2,)}
G = {0: (), 1: (0,), 2: (0,)}
assert see(distances(H), (1,2), dark, True) is None
assert see(distances(G), (1,2), dark, True) is False
probe = {3: (), 4: (3,), 5: (1,4), 6: (2,3)}
assert [see(distances(j|probe), (5,6,6), lit) for j in (H,G)] == [False,True]
total = absent = unary = 0
ids = (1,2,3,4,5)
for ps in product(*(powerset(ids[:i]) for i in range(2,5))):
    ext = dict(zip(ids[2:],ps))
    r,s = (distances(j|ext) for j in (H,G))
    for size in (2,3):
        for w in combinations_with_replacement(ids,size):
            total += 1
            assert see(r,w,dark) == see(s,w,dark)
            if max(map(len,ps)) <= 1:
                unary += 1
                assert see(r,w,lit) == see(s,w,lit)
            new = tuple(range(6,6+size))
            children = {x:(y,) for x,y in zip(new,w)}
            for j,rows in [(H,r),(G,s)]:
                extended = distances(j|ext|children)
                assert maximal(extended,new) == new
                assert see(extended,new,lit,True) == see(rows,w,lit)
                old = win(rows,w)
                absent += old is None
                assert win(extended,new) == (None if old is None else (old[0]+size,old[1]))
print(total, "words on pairs of graphs,", unary, "unary cases,", absent, "absent in individual graphs")
