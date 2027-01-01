from pivot261 import *
def regions(L,R,A,pivot,cases,w):
    for b in indices(R[pivot]):
        Y=list(R);Y[pivot]=1<<b
        Q=close(Y,A,w)
        if not Q:continue
        tables=[c for _,c,_,_ in cases]
        keys=[list(product(indices(l),indices(r)))for l,r in zip(L,Q)]
        def dominates(U,V):
            return sum(max(u[k]-v[k]for k in row)for u,v,row in zip(U,V,keys))<=0
        keep=[]
        for t in tables:
            if any(dominates(u,t)for u in keep):continue
            keep=[u for u in keep if not dominates(t,u)]+[t]
        # Identify identical rows/columns of the remaining score vector.
        def project(i,side):
            t={}
            for a in indices((L,Q)[side][i]):
                v=tuple(c[i][(d,a)if side else (a,d)]for d in indices((Q,L)[side][i])for c in keep)
                t.setdefault(v,a)
            return t
        proj=[]
        for s in [0,1]:
            f=[]
            for i in range(len(L)):
                classes=project(i,s)
                f.append({a:classes[tuple(c[i][(d,a)if s else (a,d)]for d in indices((Q,L)[s][i])for c in keep)]for a in indices((L,Q)[s][i])})
            proj.append(f)
        yield b,Q,keep,proj

def signature(Q,A,f,w):
    g=Graph(Q,A,True,None,w)
    rows=[]
    for i,ch in g.nodes:
        if i<0:
            out={():1}
            for z in ch:
                r=Counter()
                w.charge('products',len(out)*len(rows[z]))
                for a,m in out.items():
                    for b,n in rows[z].items():r[tuple(sorted(a+b))]+=m*n
                out=r
        else:
            out=Counter()
            for a,z in ch:
                for state,m in rows[z].items():
                    w.charge('sig',1)
                    out[state+((i,f[i][a]),)if len(set(f[i].values()))>1 else state]+=m
        w.charge('stored',len(out),250000)
        rows.append(out)
    root=rows[g.root]
    assert sum(root.values())==g.score([[0]*12]*len(A))[g.root][1]
    for state,m in root.items():
        d=dict(state)
        yield tuple(d.get(i,min(F.values()))for i,F in enumerate(f)),m

def verify(L,R,A,V,H,cases,w):
    for _,c,r,Q in cases:
        for i,U in enumerate(L):
            for a,b in product(indices(U),indices(R[i])):
                h=r[i,a,b]
                assert Q[i]>>h&1
                val=loss(a,b,*V[i][h])
                assert val==c[i][a,b]==min(loss(a,b,*V[i][k])for k in indices(Q[i]))
                for j,T in A[i].items():
                    for d,e in product(indices(L[j]&T[a]),indices(R[j]&T[b])):
                        w.charge('verify',1)
                        assert H[i][j][h]>>r[j,d,e]&1
if __name__=='__main__':
    S,A,L,R=inputs252()
    w=Work()
    pivot,cases,V,H=list(policies(L,R,A,w))[-1]
    verify(L,R,A,V,H,cases,w)
    used={pivot}
    hist=Counter()
    for b,Q,keep,proj in regions(L,R,A,pivot,cases,w):
        P,T=proj
        scope=[i for i in range(len(L))if any(len(set(f[i].values()))>1 for f in proj)]
        used.update(scope)
        U=list(signature(L,A,P,w));Z=list(signature(Q,A,T,w))
        print('class',b,len(keep),scope,len(U),len(Z))
        for (x,m),(y,n)in product(U,Z):
            w.charge('dot',len(keep)*len(L))
            d=min(sum(c[i][a,b]for i,(a,b)in enumerate(zip(x,y)))for c in keep)
            hist[d]+=m*n
    print('summary',sorted(used),dict(sorted(hist.items())),w)
    target=(Path(__file__).parent.parent/'excess260'/'final.log').read_text()
    assert str(dict(sorted(hist.items())))in target
