from project275 import *
from random import Random
import gc,ast
def direct(V,R,H,order,w):
    domain=[sorted({v[i]for v in V})for i in range(len(V[0]))]
    d=len(domain)
    a=ADD(domain+[[0,1]for h in order],w)
    @lru_cache(None)
    def cube(r):
        z=-1
        for i in reversed(range(len(order))):
            if r>>order[i]&1:z=a.node(i+d,[0,z])
        return z
    def compile(i,X):
        if not X:return 0
        if i==d:return cube(R[X[0]])
        return a.node(i,[compile(i+1,[j for j in X if V[j][i]==b])for b in domain[i]])
    def either(row):
        z=0
        for q in row:z=a.op('or',z,q)
        return z
    @lru_cache(100000)
    def step(z):
        # closed neighborhood, allowing one simultaneous coordinate replacement
        i=a.top(z)
        if i>=d:return z
        ch=a.N[z][1]
        m=either(ch)
        return a.node(i,[a.op('or',step(t),m)for t in ch])
    @lru_cache(None)
    def neg(z):
        if z<=0:return -1-z
        i,ch=a.N[z]
        return a.node(i,[neg(x)for x in ch])
    @lru_cache(None)
    def exists(z):
        if a.top(z)>=d:return z
        return either(exists(t)for t in a.N[z][1])
    G=compile(0,list(range(len(V))))
    live=compile(0,[R.index(0)])
    for rep in range(len(V)):
        w.charge("layers",1)
        nxt=a.op("and",G,step(live))
        if nxt==live:break
        live=nxt
    else:raise AssertionError
    return a,neg(exists(a.op('and',G,neg(live)))),d

def same(a,x,d,b,y):
    @lru_cache(None)
    def rec(x,y):
        if x<=0 or y<=0:return x==y
        i,s=a.N[x]
        j,t=b.N[y]
        return i==j+d and all(rec(l,r)for l,r in zip(s,t,strict=True))
    return rec(x,y)
def sample(Q,T,V,R,H,w):
    rng=Random(276)
    n=len(H)
    F=(1<<n)-1
    masks=[0,F]+[m for i in range(n)for m in (1<<i,F^(1<<i))]+[rng.getrandbits(n)for _ in range(256)]
    G=incidence(T)
    X=list(product(*(indices(m)for m in Q)))
    tested=[]
    for m in masks:
        bits0=union(1<<row[0]for i,row in enumerate(G)if not m>>i&1)
        w.charge('validation',len(X)*len(T))
        allowed=sum(1<<j for j,x in enumerate(X)if active(x,T,bits0))
        assert allowed==sum(1<<j for j,h in enumerate(R)if not h&~m)
        tested.append((m,allowed))
    expected=ast.literal_eval((Path(__file__).parent.parent/'project275'/'main.log').read_text().split('result B ')[1].splitlines()[0])
    total=0
    for k,E in enumerate(layers(V,w),1):
        U,Z=project(E,R,w)
        value,a,z,_=connect(U,Z,R,H,list(range(n)),Work())
        assert value-total==expected[k]
        total=value
        yes=0
        for m,X0 in tested:
            u=z
            while u>0:
                j,ch=a.N[u]
                u=ch[m>>j&1]
            ans=reach(E,1<<R.index(0),X0,w)==X0
            assert ans==(u==-1)
            yes+=ans
        print("sample",k,len(tested),yes,w,flush=True)
        if value==1<<sum(H):break
if __name__=='__main__':
    for label,Q,T,w in original(sys.argv[1:]):
        if label not in 'BD':continue
        V,R,H=build(Q,T,w)
        E=neighbors(V,w)
        U,Z=project(E,R,w)
        print("projection",label,w)
        nat=list(range(len(H)))
        for name,order in zip(['natural','reverse','frequency'],[nat,nat[::-1],sorted(nat,key=lambda i:-sum(m>>i&1 for m in R))]):
            b=y=None
            for mode in ['project','direct']:
                q=Work()
                try:
                    if mode=='project':
                        weight,b,y,used=connect(U,Z,R,H,order,q)
                        print(mode,label,name,weight,used,q,flush=True)
                    else:
                        a,x,d=direct(V,R,H,order,q)
                        if b is not None:assert same(a,x,d,b,y)
                        print(mode,label,name,b is not None,q,flush=True)
                except OverflowError as e:
                    print("stop",mode,label,name,e,q,flush=True)
                ADD.apply.cache_clear()
                gc.collect()
        if label=='B':sample(Q,T,V,R,H,Work())
