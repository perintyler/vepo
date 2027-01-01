from core563 import *
from itertools import product
def add(T,h,v,n,y,w):
    found=T.get(h)
    if found is None:
        w.charge('live',1,400000)
        w['peak']=max(w['peak'],w['live'])
        w.charge('entries',1)
    if found is None or found[0]>v:T[h]=(v,n,y)
    elif found[0]==v:T[h]=(v,n+found[1],min(y,found[2]))

def merge(A,B,w):
    w.charge('combine',len(A)*len(B))
    T={}
    for h,(v,n,y) in A.items():
        for k,(u,m,z) in B.items():
            add(T,h+k,v+u,n*m,y|z,w)
    return T

def solve(V,C,T,x,w,depth=0,incoming=None):
    if incoming is None:
        incoming={0:(0,1,0)}
        w.charge('live',1,400000)
    w.charge('states',1,400000)
    w['depth']=max(depth,w['depth'])
    z=simplify_units(C,w)
    if z is None:return {}
    pins,R=z
    V=V-set(map(abs,pins))
    L=[]
    h=v=0
    y=sum(1<<abs(i) for i in pins if x[abs(i)]!=(i>0))
    pins.add(TRUE)
    for lits,b,k,u in T:
        w.charge('scope',len(lits))
        off=any(-i in pins for i in lits)
        rest=tuple(i for i in lits if i not in pins)
        if off or not rest:
            if off==b:h+=k;v+=u
        else:
            assert all(abs(i) in V for i in rest)
            L.append((rest,b,k,u))
    if not V:return merge(incoming,{h:(v,1,y)},w)
    adj={i:set() for i in V}
    for row in R+[q[0] for q in L]:
        S=set(map(abs,row))
        for i in S:adj[i].update(S-{i})
    groups=[]
    remain=set(V)
    while remain:
        Q=[min(remain)]
        remain.remove(Q[0])
        for i in Q:
            for j in sorted(adj[i]&remain):
                remain.remove(j);Q.append(j)
        groups.append(set(Q))
    if len(groups)>1:
        result=merge(incoming,{h:(v,1,y)},w)
        for G in sorted(groups,key=len,reverse=True):
            nex=solve(G,[c for c in R if abs(c[0]) in G],[t for t in L if abs(t[0][0]) in G],x,w,depth,result)
            w['live']-=len(result)
            result=nex
            if not result:break
        return result
    A={}
    if len(V)<=6:
        w.charge('small',1<<len(V),400000)
        for vals in product((False,True),repeat=len(V)):
            a=dict(zip(V,vals))
            if not all(satisfies(row,a) for row in R):continue
            j=h;s=v;g=y
            for lits,b,k,u in L:
                if all(a[abs(t)]==(t>0) for t in lits)!=b:j+=k;s+=u
            for i,t in a.items():
                if t!=x[i]:g|=1<<i
            add(A,j,s,1,g,w)
        result=merge(incoming,A,w)
        w['live']-=len(A)
        return result
    i=min(V,key=lambda i:(-len(adj[i]),i))
    w['branches']+=1
    for lit in (i,-i):
        table=solve(V,R+[(lit,)],L,x,w,depth+1,incoming)
        for k,(u,m,g) in table.items():
            add(A,h+k,v+u,m,y|g,w)
        w['live']-=len(table)
        del table
    return A

def build_group(args,prep,Q,w):
    p,r,z,N,dual,c,d,G,cap,Price=args
    free,fixed,V,R,B=prep
    x=r.model(z,w)
    assert all(x[i]==b for i,b in fixed.items())
    T=[]
    labels0=labels(p.chunks,x)
    for i,(_,_,u,g,b,v) in enumerate(p.chunks):
        S={abs(u),abs(g)}&V
        if S.intersection(Q):
            assert S<=Q
            T.append(((u,g),labels0[i],d[i],c[i]))
    C=[cl for cl in R if abs(cl[0]) in Q]+[(j if b else -j,) for j,b in fixed.items()]
    A=solve(set(Q),C,T,x,w)
    assert A[0][0]==0 and all(v>=0 for v,n,y in A.values())
    return A
def main():
    args=setup()
    prep=analyze(*args)
    Q=set(max(prep[-1],key=len))
    w=Work()
    try:A=build_group(args,prep,Q,w)
    finally:print('work',dict(w))
    p,r,z,N,dual,c,d,G,cap,P=args
    print('range',len(A),min(A),max(A),sum(1 for v,n,y in A.values() if v<=cap),max(n for v,n,y in A.values()))
    x=r.model(z,w)
    for h in [min(A),max(A),0,sorted(A)[len(A)//2]]:
        v,n,y=A[h]
        a={i:t^bool(y>>i&1) for i,t in x.items()}
        m=sum(1<<i for i,t in enumerate(labels(p.chunks,a)) if t!=r.target[i])
        assert r.model(m,w)==a
        assert h==sum(d[i] for i in bits(m^z)) and v==sum(c[i] for i in bits(m^z))
        print('sample',h,v/N,n)
if __name__=='__main__':main()
