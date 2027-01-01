from strong679 import *
def partial():
    a,b=anchor()
    p=predicates(a,b,*cached(),Work())[0]
    t=Necessary(a,b,Work())
    t.C=set()
    t.eq={}
    t.names={}
    for r in core(a,b):t.add(r)
    t.critical(a)
    fixed,rows,loose=strengthen(a,t,p)
    assert all(len(q)==1 for q in loose)
    return a,b,p,t,fixed,rows,loose
if __name__=='__main__':
    a,b,p,t,fixed,rows,loose=partial()
    for c,M in sorted(a.reference.items()):
        z,=M
        certain=[]
        extra=[]
        for j,(path,q,n) in enumerate(a.K):
            if scope(q).isdisjoint(z):continue
            terms=[]
            for r in q,toggled(q,z):
                if any(-i in fixed for i in r):continue
                terms.append(tuple(i for i in r if i not in fixed))
            if () in terms:certain.append(n)
            elif terms:extra.append((j,n,terms))
        print('price',c,sum(certain),c[1]-sum(certain),extra[:12],len(extra))
