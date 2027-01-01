from itertools import combinations,combinations_with_replacement,product
from collections import Counter
from random import Random
from routing import evaluate,difference,separate,canonical,compose
from permute import gadget


def outputs(family,x,I):
    return {tuple(evaluate(row,x)[i] for i in I) for row in family}


def check(a,b,n,q,k,stats):
    d=difference(a,b,n,q,k)
    if d:
        x,indices,y,side=d
        assert y in outputs((a,b)[side],x,indices)-outputs((b,a)[side],x,indices)
    any_diff=False
    for x in product(range(q),repeat=n):
        for indices in combinations(range(len(a[0])),k):
            stats['tests']+=1
            if outputs(a,x,indices)!=outputs(b,x,indices):
                any_diff=True
                break
        if any_diff:
            break
    assert bool(d)==any_diff,(a,b,k,d)
    if k==1:
        assert any_diff==(canonical(a,q)!=canonical(b,q))
    seq=[tuple(f[i] if i>=0 else i for i in g) for f in a for g in b]
    assert canonical(seq,q)==compose(canonical(a,q),canonical(b,q),q)
    stats['pairs']+=1


def main():
    stats=Counter()
    atoms=list(product(range(-2,2),repeat=2))
    families=list(combinations(atoms,1))+list(combinations(atoms,2))
    for a,b in combinations_with_replacement(families,2):
        for k in (1,2):
            check(a,b,2,2,k,stats)
    rng=Random(391)
    for q,k in [(2,3),(2,4),(3,3),(3,4),(4,3),(4,4),(5,4)]:
        for _ in range(100):
            row=lambda:tuple(rng.randrange(-q,k) for i in range(k))
            a=[row() for _ in range(6)]
            b=a+[row()]
            check(a,b,k,q,k,stats)
    allclauses=list(product(*[(i,-i) for i in (1,2,3)]))
    for q,k in [(2,4),(3,3),(4,4),(3,4)]:
        for mask in [*range(128 if (q,k) in ((2,4),(3,3)) else 16),255]:
            formula=[c for i,c in enumerate(allclauses) if mask>>i&1]
            identity,perms=gadget(formula,q,k)
            observed=[p[:k] for p in perms]
            sat=any(all(any(x[abs(v)-1]==(v>0) for v in c) for c in formula)
                    for x in product(range(2),repeat=3))
            anchor=(0,0,1,1) if q==2 else tuple(i%q for i in range(k))
            bind=lambda r: tuple(~anchor[i] if i<k else i for i in r)
            witness=separate(bind(identity[:k]),[bind(r) for r in observed],len(identity),q)
            if witness is not None:
                witness=anchor+witness[k:]
            assert (witness is not None)==sat,(q,k,mask)
            if witness:
                assert witness[:k] not in {evaluate(r,witness) for r in observed}
            stats['formulas']+=1
            stats['permutations']+=len(perms)
            stats['unsat']+=not sat
    print(dict(stats))


if __name__=='__main__':
    main()
