from maximal678 import *
def submask(a,g,parent,w):
    # Test stricter product choice. Only flip bits of the designated parent.
    fixed,rows=simplify_units(sorted(g),w)
    fixed.add(TRUE)
    F=set(a.F)
    for q in [*a.D.values(),*a.prices.values()]:
        if parent.isdisjoint(scope(q)):continue
        if all(holds(a.x,t) for t in q) or all(holds(a.x,t) for t in toggled(q,parent)):continue
        F.add(tuple(-t for t in q))
    assert parent<=set(map(abs,fixed))
    necessary=set()
    for r in F:
        if parent.isdisjoint(scope(r)) or any(-t in r for t in r):continue
        inside={abs(t) if not holds(a.x,t) else -abs(t) for t in r if abs(t) in parent}
        outside={t for t in r if abs(t) not in parent}
        w.charge('build',len(r))
        if outside&fixed:continue
        if not any(i>0 for i in inside):
            # parent falsifies all internal literals, hence P implies the exterior
            continue
        necessary.add(tuple(sorted(inside)))
    state=simplify_units(sorted(necessary),w)
    assert state
    units,left=state
    if units==parent:return

    for i in sorted(parent-units):
        y=model(parent,sorted(necessary),(i,),[],w)
        if y is None:continue
        m=frozenset(j for j in y if y[j])
        assert m<parent
        todo,U,better=verify(a,g,m,w)
        assert not better
        return m,U,sorted(todo)
def attempt():
    a,g,n,c=context()
    w=Work()
    for r,t in outside(a,g,n,c,w):
        for cost in sorted(a.reference):
            z,=a.reference[cost]
            ans=submask(a,t,z,w)
            if ans:
                m,U,todo=ans
                print("drop",r,cost,sorted(z-m),U,todo[:3]);break
        else:print("missing",r)
    print(dict(w))
if __name__=='__main__':attempt()
