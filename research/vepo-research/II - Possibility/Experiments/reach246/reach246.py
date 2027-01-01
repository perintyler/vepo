from maps245 import *

def partition(S,A,w):
    g=Graph.__new__(Graph)
    g.A=A;g.w=w
    stack=[tuple(S)]
    while stack:
        w.charge('pieces',1,200000)
        Q=g.close(stack.pop(),list(range(len(S))))
        if not Q:continue
        found=False
        for i,X in enumerate(Q):
            if X.bit_count()<2:continue
            for j,T in A[i].items():
                if i>j or Q[j].bit_count()<2:continue
                w.charge("pair",X.bit_count())
                m=X&-X
                while True:
                    Y=union(T[a]for a in indices(m))&Q[j]
                    w.charge("grow",2*X.bit_count())
                    h=sum(1<<a for a in indices(X)if T[a]&Y)
                    if h==m:break
                    m=h
                if m!=X:
                    for mask in (m,X^m):
                        L=list(Q)
                        L[i]=mask
                        stack.append(tuple(L))
                    found=True;break
            if found:break
        if not found:yield Q

def fold(S,A,w):
    D=list(S)
    steps=[]
    dirty=set(range(len(S)))
    while dirty:
        i=min(dirty);dirty.remove(i)
        for a in list(indices(D[i])):
            for b in indices(D[i]^(1<<a)):
                w.charge('fold',len(A[i])+1)
                if all(not T[a]&D[j]&~T[b]for j,T in A[i].items()):
                    steps.append((i,a,b))
                    D[i]^=1<<a
                    dirty.update(A[i])
                    break
    return tuple(D),steps

def score(g,S,w):
    Z=[]
    for i,ch in g.nodes:
        w.charge('tally',len(ch))
        if i<0:Z.append(prod(Z[z]for z in ch))
        else:Z.append(sum(Z[z]for a,z in ch if S[i]>>a&1))
    return Z[g.root]

def real(args):
    donors,_=inputs(args)
    w=Work()
    paths,D,B,u,uses=generate([d for r,d in donors],w)
    S,A=make(D,B)
    g=Graph(S,A,True,None,w)
    X=[[row.index(row[j])for row in D]for j in range(12)]
    return S,A,g,X,B,w

def inside(X,Q):return all(m>>a&1 for a,m in zip(X,Q))
if __name__=='__main__':
    S,A,g,X,B,w=real(sys.argv[1:])
    sizes=[]
    unresolved=[]
    for Q in partition(S,A,w):
        z=score(g,Q,w)
        if not z:continue
        sizes.append(z)
        R,steps=fold(Q,A,w)
        pins=[j for j,x in enumerate(X)if inside(x,Q)]
        n=prod(m.bit_count()for m in R)
        if n>1:unresolved.append((z,n))
        else:assert not violation([m.bit_length()-1 for m in R],B)
        if len(sizes)<=20:print('region',z,pins,len(steps),n,[(i,m)for i,m in enumerate(R)if m.bit_count()>1])
    assert sum(sizes)==score(g,S,w)
    print(len(sizes),sum(sizes),min(sizes),max(sizes),len(unresolved),sum(a for a,b in unresolved),w)
