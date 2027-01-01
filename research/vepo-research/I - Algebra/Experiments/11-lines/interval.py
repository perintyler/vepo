"""Requirements for a pre-state read on permanent, ordered token identities."""
from itertools import permutations, product
from collections import Counter

def constrain(edges, b, d, j, wanted):
    """Birth or death may be external (None). Add b<d separately for every token."""
    assert wanted == ((b is None or b<j) and (d is None or d>=j))
    if wanted:
        if b is not None:
            edges.add((b,j))
        if d is not None and j!=d:
            edges.add((j,d))
    elif j!=b:
        if b is not None and j<b:
            edges.add((j,b))
        else:
            assert d is not None and d<j
            edges.add((d,j))


def reach(n, edges):
    result = [set() for _ in range(n)]
    for a,b in edges:
        assert a<b
        result[a].add(b)
    for a in reversed(range(n)):
        for j in tuple(result[a]):
            result[a].update(result[j])
    return {(a,b) for a in range(n) for b in result[a]}


def visible(order, tokens, j):
    prefix = set(order[:order.index(j)])
    return tuple(k for k,(b,d) in enumerate(tokens)
                 if (b is None or b in prefix) and d not in prefix)


def tiny():
    # All pairs of named lifetimes, one full-range read, all suborders of chronology.
    stats = Counter()
    for n in (1,2,3,4):
        origin=tuple(range(n))
        lives=[(b,d) for b,d in product([None,*origin],repeat=2)
               if b is None or d is None or b<d]
        pairs=[(a,b) for a in origin for b in origin if a<b]
        orders=list(permutations(origin))
        reverse={o:{p for p in pairs if o.index(p[1])<o.index(p[0])} for o in orders}
        closed={frozenset(reach(n,[p for i,p in enumerate(pairs) if mask>>i&1]))
                for mask in range(1<<len(pairs))}
        for tokens in product(lives,repeat=2):
            birth={(b,d) for b,d in tokens if b is not None and d is not None}
            for j in origin:
                stats['traces']+=1
                edges=birth.copy()
                want=visible(origin,tokens,j)
                for k,(b,d) in enumerate(tokens):
                    constrain(edges,b,d,j,k in want)
                minimum=reach(n,edges)
                invalid=[reverse[o] for o in orders
                         if reverse[o]&birth or visible(o,tokens,j)!=want]
                stats['schedules']+=len(orders)
                for po in closed:
                    sound=all(po&bad for bad in invalid)
                    assert sound==(po>=minimum)
                    stats['posets']+=1
    # Byte-only guard fails to have a unique minimum.
    jobs=('O','R','S')
    life=[(None,'R'),('S',None),('R',None),(None,'S')]
    good=set()
    for order in permutations(jobs):
        if ''.join('ABAB'[i] for i in visible(order,life,'O'))=='AB':
            good.add(order)
    assert all((o in good)==(o[-1]!='O') for o in permutations(jobs))
    print(dict(stats), 'bytes-only valid orders',len(good))

if __name__=='__main__':
    tiny()
