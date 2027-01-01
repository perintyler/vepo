"""Relational observation for copy-only transformations with independent choices."""
from itertools import combinations, product


def evaluate(route, word):
    return tuple(word[x] if x>=0 else ~x for x in route)


def canonical(family, q):
    # Each row stores its live selectors unless every letter is already possible.
    def row(codes):
        terms = frozenset(codes)
        literals = frozenset(x for x in terms if x<0)
        return literals if len(literals)==q else terms
    return tuple(map(row,zip(*family,strict=True)))


def compose(first, second, q):
    out=[]
    for row in second:
        live=frozenset().union(*(first[x] if x>=0 else {x} for x in row))
        constants=frozenset(x for x in live if x<0)
        out.append(constants if len(constants)==q else live)
    return tuple(out)


def _solve(clauses, n, q, target):
    # A clause forbids simultaneous assignments to its variables.
    if any(not c for c in clauses):
        return None
    spare=set(range(q))-set(target)
    if spare:
        return [min(spare)]*n
    if q==2 and min(target.count(0),target.count(1))<=1:
        common=int(target.count(1)>target.count(0))
        rare=1-common
        word=[rare]*n
        while True:
            changed=False
            for c in clauses:
                if all(word[x]==v for x,v in c):
                    x=next((x for x,v in c if v==rare),None)
                    if x is None:
                        return None
                    word[x]=common
                    changed=True
            if not changed:
                return word
    # Exact exponential fallback. Unit exclusions first, then branch.
    def visit(rows,domains):
        while True:
            fresh=[]
            more=False
            for c in rows:
                if any(v not in domains[x] for x,v in c):
                    continue
                rem=[(x,v) for x,v in c if len(domains[x])>1]
                if not rem:
                    return None
                if len(rem)==1:
                    x,v=rem[0]
                    domains[x]=domains[x]-{v}
                    more=True
                else:
                    fresh.append(rem)
            if not more:
                break
            rows=fresh
        if not fresh:
            return [min(d) for d in domains]
        x=min(fresh,key=len)[0][0]
        for symbol in sorted(domains[x]):
            branch=domains.copy()
            branch[x]={symbol}
            witness=visit(fresh,branch)
            if witness is not None:
                return witness
        return None
    return visit(clauses,[set(range(q)) for _ in range(n)])


def separate(route,others,n,q):
    """An input on which route has an output not realized by others."""
    used=sorted(x for x in set(route) if x>=0)
    for values in product(range(q),repeat=len(used)):
        pins=dict(zip(used,values))
        target=evaluate(route,pins)
        clauses=set()
        for alt in others:
            tests={}
            for x,symbol in zip(alt,target,strict=True):
                if x<0:
                    if ~x!=symbol:
                        break
                elif x in pins:
                    if pins[x]!=symbol:
                        break
                elif x in tests and tests[x]!=symbol:
                    break
                else:
                    tests[x]=symbol
            else:
                clauses.add(tuple(sorted(tests.items())))
        word=_solve(clauses,n,q,target)
        if word is not None:
            for x,symbol in pins.items():
                word[x]=symbol
            return tuple(word)
    return None


def difference(left,right,n,q,k):
    """Return (input, observed indices, output, producing side) or None.

    Nonempty finite languages, same output arity. Integer selectors are
    input indices or the bitwise complements of nonnegative literal values.
    """
    for positions in combinations(range(len(left[0])),min(len(left[0]),k)):
        a,b=({tuple(row[j] for j in positions) for row in fam} for fam in (left,right))
        for side,(u,v) in enumerate(((a,b),(b,a))):
            for route in sorted(u-v):
                witness=separate(route,v,n,q)
                if witness is not None:
                    return witness,positions,evaluate(route,witness),side
    return None
