from unite677 import *
def build(a,b):
    clauses=set(b)
    witnesses=[]
    for group in a.reference.values():
        for m in group:
            def orient(q):
                return tuple(-i if abs(i) in m else i for i in q)
            for r in a.F:clauses.add(orient(r))
            for q in a.D.values():
                if not scope(q)&m:continue
                clauses.add(tuple(-i for i in q))
                clauses.add(tuple(-i for i in orient(q)))
            for i in sorted(m):
                terms=set()
                for r in a.F:
                    for k in r:
                        if abs(k)!=i:continue
                        s=set(orient(r))
                        u=-k
                        terms.add(frozenset({u}|{-t for t in s if t!=u}))
                for q in list(a.D.values())+list(a.prices.values()):
                    if i not in scope(q) or not (m-{i})&scope(q):continue
                    terms.add(frozenset(-j if abs(j)==i else j for j in orient(q)))
                witnesses.append(terms)
    return clauses,witnesses

def close(pins,C,W,w):
    units=set(pins)|{TRUE}
    while True:
        w.charge('rows',len(C))
        if any(-i in units for i in units):return
        state=simplify_units(C+[(i,) for i in sorted(units)],w)
        if not state:return
        fixed,C=state
        fixed.add(TRUE)
        conflict={-t for t in fixed}
        units=fixed.copy()
        for terms in W:
            w.charge('events',len(terms))
            live=[s for s in terms if s.isdisjoint(conflict)]
            if not live:return
            units.update(frozenset.intersection(*live))
        if units==fixed:return fixed,C
def derive(a,b,P,w):
    C,W=build(a,b)
    C=sorted(C)
    todo=P
    for _ in range(32):
        fixed,R=close([],C,W,w)
        reduced=set(map(frozenset,R))
        todo={tuple(sorted(i for i in r if -i not in fixed)) for r in todo if not fixed.intersection(r)}
        todo={r for r in todo if frozenset(r) not in reduced and not any(-t in r for t in r)}
        hits=[r for r in sorted(todo) if close(fixed|{-t for t in r},R,W,w) is None]
        print('direct',len(fixed),len(todo),len(hits),dict(w))
        if not hits:return fixed,todo
        C+=hits
    raise OverflowError("steps")
def lower(a,m,fixed):
    amount=0
    for path,q,n in a.K:
        if not m&scope(q):continue
        if set(q)<=fixed or set(toggled(q,m))<=fixed:amount+=n
    return amount
if __name__=='__main__':
    a,b=anchor()
    P=predicates(a,b,*cached(),Work())[0]
    w=Work()
    fixed,left=derive(a,b,P,w)
    m,=a.reference[(11,1960,17)]
    assert lower(a,m,fixed)==1960
    for r in sorted(left):
        h=fixed|{-t for t in r}
        limit=lower(a,m,h)
        print('bound',r,limit)
        assert limit>1960
    assert all(holds(a.x,i) for i in fixed)
    print('verified',len(left),dict(w))
