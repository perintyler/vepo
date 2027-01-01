"""Compare adaptive membership and the outsider condition on nonconvex queries."""
from historyviewfiber_two_control import pairs,classes,product,coordinates


def run(where,build=False):
    for q in product(range(2),repeat=4):
        keys=coordinates(2)+[q]
        ps=pairs(keys)
        for m in range(16):
            missing={i for i in range(4) if not (m>>i&1)}
            hit={i for i in range(4) if m>>i&1}
            a={i for p in ps if set(p)<=missing for i in p}
            b={i for g in classes(keys) if len(g)>1 and not hit.intersection(g) for i in g}
            assert a==b
    print("256 comparisons of possible collision membership")
