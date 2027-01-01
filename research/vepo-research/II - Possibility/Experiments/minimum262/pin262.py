from geodesic258 import *
from math import log2
from search249 import extend
S,A,L,R=inputs252()
w=Work()
masks={15:256,18:384,29:288,30:290,31:768,43:322}
def mark(i,a):
    if i in masks:return (not masks[i]>>a&1)<<sorted(masks).index(i)
    if i==20 and a>=9:return (a-9)<<6
    return 0
def sig(x):return sum(mark(i,a)for i,a in enumerate(x))
def score262(x,y):
    return (x&y&51).bit_count()+int(y>>6==2 or (y>>6==1 and x&y&12!=0))
def collect(Q):
    g=Graph(Q,A,True,None,w)
    rows=[]
    for i,ch in g.nodes:
        if i<0:
            out={0:(1,{})}
            for z in ch:
                nex={}
                for a,(n,q)in out.items():
                    for b,(m,t)in rows[z].items():
                        w.charge('terms',1)
                        k=a|b
                        nex[k]=(n*m+nex.get(k,(0,))[0],q|t)
                out=nex
        else:
            out={}
            for a,z in ch:
                for b,(m,t)in rows[z].items():
                    w.charge('terms',1)
                    k=mark(i,a)|b
                    out[k]=(m+out.get(k,(0,))[0],t|{i:a})
        w.charge('rows',len(out),250000)
        rows.append(out)
    result={k:(m,tuple(q[i]for i in range(len(S))))for k,(m,q)in rows[g.root].items()}
    for k,(m,x)in result.items():assert sig(x)==k and valid_map(x,Q)
    return result
def valid_map(x,Q):
    return inside(x,Q) and all(T[x[i]]>>x[j]&1 for i,G in enumerate(A)for j,T in G.items())
def profile(U,V,f):
    classes=Counter()
    for a,(n,_)in U.items():
        key=tuple(f(a,b)for b in V)
        classes[key]+=n
    n=sum(classes.values())
    print('input',n,len(U),len(classes),(len(classes)-1).bit_length(),
          sum(m/n*log2(n/m)for m in classes.values()))
    return classes
def witness(g,Q,i,U,V,f):
    for a,b in combinations(indices(Q[i]),2):
        if mark(i,a)==mark(i,b):continue
        J=list(Q)
        if Q==R and i in (29,30):J[20]=1<<10
        J[i]=1<<a
        for j,T in A[i].items():J[j]&=T[a]&T[b]
        if not all(J):continue
        z=extend(g,J,w)
        if z is None:continue
        y=z[:i]+(b,)+z[i+1:]
        assert valid_map(y,Q)and valid_map(z,Q)
        for k,(n,t)in V.items():
            p,q=f(sig(z),k),f(sig(y),k)
            if p!=q:return z,y,t,p,q
if __name__=='__main__':
    X,Y=collect(L),collect(R)
    G=profile(X,Y,score262)
    rev=lambda a,b:score262(b,a)
    F=profile(Y,X,rev)
    hist=Counter()
    for a,(n,x)in X.items():
        for b,(m,y)in Y.items():hist[score262(a,b)]+=n*m
    assert str(dict(sorted(hist.items())))in (Path(__file__).parent.parent/'excess260'/'final.log').read_text()
    model=build(L,R,A,w)
    for side,(Q,U,V,f)in enumerate([(L,X,Y,score262),(R,Y,X,rev)]):
        g=Graph(Q,A,True,None,w)
        w['compiled']=sum(len(ch)for i,ch in g.nodes)
        for i in sorted({20}|set(masks)):
            hit=witness(g,Q,i,U,V,f)
            if not hit:
                print('missing',side,i)
                continue
            z,y,t,p,q=hit
            for j,h in [(z,p),(y,q)]:
                a,b=(t,j)if side else(j,t)
                assert shortest(model,A,a,b,w)[0]-hamming(a,b)==h
            print('found',side,i,p,q)
            print('data',json.dumps(hit))
    print(w)
