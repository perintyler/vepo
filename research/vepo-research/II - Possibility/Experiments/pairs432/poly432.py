from price429 import *
def transform(v,m,L,sign=-1):
    for b in bits(m):
        L.charge("transforms",len(v)//2)
        for x in subsets(m^b):v[x|b]+=sign*v[x]
    return v
def compress(t,L):
    D=[{},{}]
    for terms in t.roots:
        for j in (0,1):
            fixed=t.mass[0][j]
            q={}
            for m,values in terms:
                row={m&(x^t.old):h[-j][j] for x,h in values.items()}
                transform(row,m,L)
                fixed+=row.pop(0)
                q.update((x,v) for x,v in row.items() if v)
            key=tuple(sorted(q.items()))
            D[j][key]=min(fixed,D[j].get(key,inf))
    for d in D:
        yield [(c,dict(q)) for q,c in d.items()]
def components(m,q):
    active=[]
    for u,v in q.items():
        if v and u.bit_count()>1:
            rest=[]
            for x in active:
                if x&u:u|=x
                else:rest.append(x)
            active=rest+[u]
    for x in active:m^=x
    return m,active
def join(a,b,u,v,L):
    L.charge("support",len(a)+len(b))
    q={m:u*x for m,x in a.items()}
    for m,x in b.items():q[m]=q.get(m,0)+v*x
    return {m:x for m,x in q.items() if x}
def size(ts,L):
    sizes=Counter()
    roots=0
    for t in ts.values():
        A,B=compress(t,L)
        roots+=len(A)*len(B)
        for x,a in A:
            for y,b in B:
                q=join(a,b,10,6,L)
                m,c=components(t.opt,q)
                sizes.update(x.bit_count() for x in c)
    print("pairs",roots,"components",sorted(sizes.items()),"rows",sum(v*(1<<k) for k,v in sizes.items()),dict(L))
if __name__=="__main__":
    ts,order,L=load()
    size(ts,L)
