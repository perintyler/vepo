from saturate679 import *
def simplify(a,t,p):
    fixed,rows=t.units()
    residual=set(map(frozenset,rows))
    missing=set()
    for r in p:
        if fixed.intersection(r):continue
        z=frozenset(i for i in r if -i not in fixed)
        if z not in residual and not any(-i in z for i in z):missing.add(tuple(sorted(z)))
    return fixed,rows,sorted(missing,key=lambda r:(len(r),r))
def strengthen(a,t,p):
    for _ in range(16):
        fixed,rows,missing=simplify(a,t,p)
        hits=[]
        for r in missing:
            if simplify_units(rows+[(-i,) for i in r],t.w) is None:
                hits.append(r)
                t.add(r)
        print("step",len(fixed),len(missing),len(hits),[q[0] for q in hits if len(q)==1],dict(t.w))
        if not hits:
            print('left',missing)
            return fixed,rows,missing
    raise OverflowError("steps")
if __name__=='__main__':
    a,b=anchor()
    p=predicates(a,b,*cached(),Work())[0]
    t=Necessary(a,b,Work())
    t.critical(a)
    strengthen(a,t,p)
