from geodesic258 import *
def strategy(L,R,A,w,exact=True):
    V,D,H=paired(L,R,A,w,True)
    g=Graph.__new__(Graph);g.w=w;g.A=H
    D=g.close(D,list(range(len(D))))
    keys=[(i,a)for i,m in enumerate(L)for a in indices(m)]
    dst={key:t for t,key in enumerate(keys)}
    edges=[{}for _ in keys]
    pin=[]
    for t,(i,a)in enumerate(keys):
        same=sum(1<<b for b in indices(D[i])if V[i][b][0]==a)
        pin.append(same or D[i])
        for j,T in A[i].items():
            for c in indices(T[a]&L[j]):
                edges[t][dst[j,c]]=H[i][j]
                w.charge('constraints',1)
    g.A=edges
    def rec(S,dirty):
        w.charge('rec',1,200000)
        D=g.close(S,dirty)
        if D is None:return
        best=None
        for i,m in enumerate(D):
            if m.bit_count()<2:continue
            deg=0
            for j,T in edges[i].items():
                w.charge('probe_row',m.bit_count())
                if any(D[j]&~T[a]for a in indices(m)):deg+=1
            if deg and (not best or deg>best[0]):best=deg,i
        if not best:return [(m&-m).bit_length()-1 for m in D]
        i=best[1]
        for a in indices(D[i]):
            r=rec(D[:i]+(1<<a,)+D[i+1:],[i])
            if r is not None:return r
    assignment=rec(tuple(pin),list(range(len(keys))))
    if assignment is None:return None
    for i,G in enumerate(edges):
        for j,T in G.items():assert T[assignment[i]]>>assignment[j]&1
    return {k:V[k[0]][a]for k,a in zip(keys,assignment)}

if __name__=='__main__':
    S,A,L,R=inputs252()
    w=Work()
    model=build(L,R,A,w)
    for P,Q in [(L,R),(R,L)]:
        r=strategy(P,Q,A,w)
        print('hom',bool(r),w)
        if not r:continue
        c=[[max((int(a!=u)+int(u!=v)+int(v!=b)-int(a!=b)for b in indices(Q[i])))if (i,a)in r else 0 for a in range(12) for u,v in [r.get((i,a),(0,0))]]for i in range(len(P))]
        g=Graph(P,A,True,None,w)
        C=[[-z for z in row]for row in c]
        t=g.score(C)
        x=g.get(C,t,0)
        print('max',t[g.root],x,[(i,r[i,x[i]])for i in range(len(x))if c[i][x[i]]])
        h=Graph(Q,A,True,None,w)
        B=[[-(int(a!=u)+int(u!=v)+int(v!=b)-int(a!=b))for b in range(12)]for i,a in enumerate(x)for u,v in [r[i,a]]]
        Y=h.score(B)
        y=h.get(B,Y,0)
        d,n,_=shortest(model,A,*( (x,y)if P==L else (y,x)),w)
        print('strategy',Y[h.root],y,'lower',d-hamming(x,y))
    print(w)
