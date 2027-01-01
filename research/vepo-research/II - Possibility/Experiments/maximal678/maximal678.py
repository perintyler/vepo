from unite677 import *
def context():
    a,B=anchor()
    m,M=cached()
    _,f,_=inputs()
    P,N,C,extra=predicates(a,B,m,M,Work())
    return a,f['A']|P,N,C
def dominates(c,d):
    return c!=d and all(i<=j for i,j in zip(c,d))
def outside(a,g,n,c,w):
    fixed,rows=simplify_units(sorted(g),w)
    for r in sorted(n)+sorted(c):
        if fixed.intersection(r):continue
        t=g|{(-i,) for i in r}
        if simplify_units(sorted(t),w):yield r,t
        g=g|{r}
def obligations(a,z):
    obligations={toggled(r,z) for r in a.F}
    for q in a.D.values():
        if not scope(q).isdisjoint(z):
            r=tuple(-t for t in q)
            obligations.update([r,toggled(r,z)])
    return obligations
def upper(a,z,proves):
    price=[]
    for p,q,n in a.K:
        if scope(q).isdisjoint(z):continue
        r=tuple(-t for t in q)
        if not proves(r) or not proves(toggled(r,z)):price.append((p,n))
    return len({p for p,n in price}),sum(n for p,n in price),len(z)
def verify(a,g,mask,w):
    assert all(mask not in s for s in a.reference.values())
    fixed,rows=simplify_units(sorted(g),w)
    fixed.add(TRUE)
    rows=set(map(frozenset,rows))
    def proves(r):
        w.charge("literal",len(r))
        if not fixed.isdisjoint(r) or any(-i in r for i in r):return True
        return frozenset(t for t in r if -t not in fixed) in rows
    todo={r for r in obligations(a,mask) if not proves(r)}
    U=upper(a,mask,proves)
    return todo,U,[c for c in a.reference if dominates(c,U)]
def search(a,g,w):
    x=model(set(a.x),sorted(g),(),[{i for i in a.x if a.x[i]}],w)
    if x is None:return
    assert valid(x,g)
    answers=plans(x,a.F,a.D,a.K)
    if a.reference==answers:print("extends",sorted(i for i in x if x[i]!=a.x[i]))
    for c,ms in sorted(answers.items()):
        for z in sorted(ms,key=sorted):
            if z in a.reference.get(c,set()):continue
            todo,U,better=verify(a,g,z,w)
            yield c,z,todo,U,better
if __name__=='__main__':
    a,g,n,c=context()
    w=Work()
    for r,t in outside(a,g,n,c,w):
        candidates=list(search(a,t,w))
        print("region",r,[(v,len(todo),u,len(b)) for v,z,todo,u,b in candidates])
        for v,z,todo,u,b in candidates[:1]:print("first",sorted(z),sorted(todo)[:5])
    print("work",dict(w))
