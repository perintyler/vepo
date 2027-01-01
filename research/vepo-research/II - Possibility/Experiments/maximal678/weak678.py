from cert678 import *
def core(a,b):
    q=set(b)
    for masks in a.reference.values():
        for z in masks:
            q.update(obligations(a,z))
    return q
def checkweak(a,b,G,w):
    Q=core(a,b)
    fixed,rows=simplify_units(sorted(Q),w)
    fixed.add(TRUE)
    reduced=set(map(frozenset,rows))
    todo=set()
    for r in sorted(G-Q):
        if any(t in fixed or -t in r for t in r):continue
        v=frozenset(t for t in r if -t not in fixed)
        if v not in reduced:todo.add(tuple(sorted(v)))
    print("weaker",len(Q),len(fixed),len(todo),sorted(todo)[:28])
    for cost,masks in sorted(a.reference.items()):
        z,=masks
        known=[]
        rest=[]
        for j,(p,r,n) in enumerate(a.K):
            if z.isdisjoint(scope(r)):continue
            row=[set(r)-{TRUE},set(toggled(r,z))-{TRUE}]
            if any(s<=fixed for s in row):known.append((j,p,n))
            elif not all(any(-t in fixed or -t in s for t in s) for s in row):rest.append((j,r,n))
        print('charge',cost,len({p for _,p,n in known}),sum(n for _,p,n in known),len(rest),rest[:12])
if __name__=='__main__':
    a,g,n,c=context()
    w=Work()
    for name in ['A','B']:
        b=inputs()[1][name]
        checkweak(a,b,predicates(a,b,*cached(),w)[0],w)
    print("work",dict(w))
