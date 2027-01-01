from residual241 import *

def project(rows,keys,w):
    index={k:i for i,k in enumerate(keys)}
    out=[]
    for i in keys:
        x=todo=1<<i
        mask=0
        while todo:
            b=todo&-todo
            todo^=b
            j=b.bit_length()-1
            if j in index:mask|=1<<index[j]
            todo|=rows[j]&~x
            x|=rows[j]
            w.charge('visit',1)
        out.append(mask)
    return tuple(out)

def one(g,s,A,k,w):
    v,E,adj,L,f=proof(g,s,A,k)
    d=len(s)
    n=len(E)
    r=d+2
    rows=[0]*(n+2+r)
    for x,row in enumerate(E):
        for y,a in row:
            u=x if a>=0 else n+2+x
            z=y if a<=0 else n+2+y
            rows[u]|=1<<z
        for y,c,_ in adj[x]:
            if c and y==n+1:rows[x]|=1<<y
    for y,c,_ in adj[n]:
        if c:rows[n]|=1<<y
    for j in [n,n+1]:
        rows[j]|=1<<(j+r)
        rows[j+r]|=1<<j
    keys=list(range(d))+list(range(n,n+r+2))
    return project(rows,keys,w),L,f,v

def combine(A,B,w):
    r=len(A)//2
    rows=list(A)+[0]*r
    for i,row in enumerate(B):rows[r+i]|=row<<r
    return project(rows,list(range(r))+list(range(2*r,3*r)),w)

def onset(g,s,A,k,w):
    R,L,f,v=one(g,s,A,k,w)
    seen={}
    S=R
    while S not in seen:
        if (len(seen)+1)*len(R)>200000:raise OverflowError('relation')
        seen[S]=len(seen)+1
        S=combine(S,R,w)
    q=seen[S]
    P=len(seen)+1-q
    W=k*sum(s)
    return q,P,(W+1)*(q+P),L,f,v
