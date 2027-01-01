from reach246 import *
def paired(L,R,A,w,restrict):
    V=[]
    for x,y in zip(L,R):
        V.append([(a,b)for a in indices(x)for b in indices(y)if a==b or not (restrict and x&y)])
    D=tuple((1<<len(v))-1 for v in V)
    H=[{}for i in V]
    for i,G in enumerate(A):
        for j,T in G.items():
            w.charge('pairs',len(V[i])*len(V[j]))
            H[i][j]=[sum(1<<r for r,(u,v)in enumerate(V[j])if T[a]>>u&1 and T[b]>>v&1)
                      for a,b in V[i]]
    return V,D,H

def distance(L,R,A,w):
    for tight in (True,False):
        V,D,H=paired(L,R,A,w,tight)
        g=Graph(D,H,True,None,w)
        if g.root<0:continue
        C=[[int(a!=b)for a,b in row]for row in V]
        values=g.score(C)
        opt,num=values[g.root]
        assert tight==(opt==sum(not x&y for x,y in zip(L,R)))
        def unrank(k):
            X=g.get(C,values,k)
            return tuple(zip(*(v[a]for v,a in zip(V,X))))
        return opt,num,unrank
    raise ValueError('empty')

def hamming(x,y):return sum(a!=b for a,b in zip(x,y))

def walk(X,Y,Q,A,w):
    R,steps=fold(Q,A,w)
    assert all(m.bit_count()==1 for m in R)
    def to_root(x):
        x=list(x)
        path=[tuple(x)]
        for i,a,b in steps:
            if x[i]==a:
                x[i]=b
                path.append(tuple(x))
        return path
    a,b=to_root(X),to_root(Y)
    assert a[-1]==b[-1]
    path=a+b[-2::-1]
    out=[path[0]]
    i=0
    while out[-1]!=path[-1]:
        j=max(j for j in range(i+1,len(path))if hamming(path[i],path[j])==1)
        out.append(path[j]);i=j
    return out
if __name__=='__main__':
    donors,_=inputs(sys.argv[1:])
    w=Work()
    paths,D,B,u,uses=generate([d for r,d in donors],w)
    S,A=make(D,B)
    X=[tuple(row.index(row[j])for row in D)for j in range(12)]
    L,R=sorted(partition(S,A,w),key=lambda Q:not inside(X[0],Q))
    p,i,j=min((hamming(x,y),i,j)for i,x in enumerate(X)for j,y in enumerate(X)if inside(x,L)and inside(y,R))
    forced=[(i,paths[i],l,r)for i,(l,r) in enumerate(zip(L,R))if not l&r]
    print('donors',p,i,j,'forced',forced,flush=True)
    d,n,get=distance(L,R,A,w)
    print('opt',d,n,w,flush=True)
    for k in sorted(set([0,n//2,n-1])):
        x,y=get(k)
        assert inside(x,L)and inside(y,R)and valid(x,u,uses)and valid(y,u,uses)and hamming(x,y)==d
        print('bridge',k,x,y)
    x,y=get(0)
    route=walk(X[i],x,L,A,w)+walk(y,X[j],R,A,w)
    assert route[0]==X[i]and route[-1]==X[j]and len(route)<990
    assert all(valid(x,u,uses)and not violation(x,B)for x in route)
    assert sorted(hamming(a,b)for a,b in zip(route,route[1:]))==[1]*(len(route)-2)+[d]
    print('route',len(route)-1,w)
    print('changes',json.dumps([[(k,b)for k,(a,b)in enumerate(zip(x,y))if a!=b]for x,y in zip(route,route[1:])]))
