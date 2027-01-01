from suffix231 import *
from front233 import frontier,unpack,supported
from itinerary import _components
from functools import cache

def compatible(g,F,w):
    checks=[]
    for m in _components(g,F):
        H=next(x for x in bits(m)if (x|g.succ[x])&m==m)
        checks.append((m,H))
    def clash(X,Y,m,H):
        def one(r,b):return r[b.bit_length()-1]
        f={b:max(0,one(X,b))for b in bits(m^H)}
        c={b:max(0,one(Y,b))for b in bits(m^H)}
        def dfs(z,u,v):
            w.charge('probe',1,200000)
            if v>=0:return False
            if u>0:return True
            if u+sum(f[b]for b in bits(z))<=0:return False
            if v+sum(c[b]for b in bits(z))<0:return True
            b=max(bits(z),key=lambda b:f[b])
            r=z&(b|g.pred[b])
            return (dfs(z^r,u+sum(f[j]for j in bits(r)),v+sum(c[j]for j in bits(r))) or
                    dfs(z&~(b|g.succ[b]),u,v))
        return dfs(m^H,one(X,H),one(Y,H))
    @cache
    def ok(X,Y):
        w.charge('comparisons',1)
        if X==Y:return True
        for m,H in checks:
            for b in bits(m^H):
                i=b.bit_length()-1
                if min(X[i],Y[i])<0:assert not g.succ[b]&m
                if X[i]*Y[i]<0:return False
            if clash(X,Y,m,H) or clash(Y,X,m,H):return False
        return True
    return ok

def groups(A,ok):
    chunks=[]
    for i,r in enumerate(A):
        if not chunks or not all(ok(tuple(A[j]),tuple(r))for j in chunks[-1]):
            chunks.append([])
        chunks[-1].append(i)
    return chunks

def compact(g,A,w):
    L,U=signs(g,A)
    F=U&~L
    T=[[v if F>>i&1 else 0 for i,v in enumerate(r)]for r in A]
    eq=groups(T,lambda x,y:x==y)
    sig=groups(T,lambda x,y:all(a*b>=0 for a,b in zip(x,y)))
    cls=groups(T,compatible(g,F,w))
    return L,F,cls,[[sum(T[t][i]for t in z)for i in g.ids]for z in cls],len(eq),len(sig)

if __name__=='__main__':
    for t,kind,g,s,T,h,B in workloads():
        w=Work()
        old,A=linear(g,T,h,w)
        L,F,cls,D,e,k=compact(g,A,w)
        print(t,kind,len(h),e,k,len(D),dict(w),[len(z)for z in cls])
