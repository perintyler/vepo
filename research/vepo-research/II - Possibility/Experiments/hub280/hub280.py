from tree279 import *
from kernel272 import scc
from guarded_reach import Diagram
from atomic_groups import union
import ast

def data(donors,w):
    r=Inspect(donors,w)
    Z=r.cells(w)
    Q=fold(r.S,Z,w)
    V={i for i,m in enumerate(Q)if m.bit_count()>1}
    assert max(m.bit_count()for m in Q)==2
    E={}
    for (i,j),t in sorted(Z.items()):
        for (a,b),m in t.items():
            if not(Q[i]>>a&1 and Q[j]>>b&1):continue
            assert i in V and j in V
            x,y=int(a==Q[i].bit_length()-1),int(b==Q[j].bit_length()-1)
            assert x!=y
            arc=(i,j)if x else(j,i)
            assert arc not in E
            E[arc]=m
    assert sum(m.bit_count()for m in E.values())==union(E.values()).bit_count()
    return V,E,r
def parts(V,E):
    G={v:[]for v in sorted(V)}
    for a,b in E:
        if a in V and b in V:G[a].append(b)
    return [C for C in scc(G)if len(C)>1]
def hubs(V,E,cover,w):
    X=set(V)
    L=[]
    while X:
        if not cover:X={i for C in parts(X,E)for i in C}
        w.charge("select",len(E)*len(X))
        d=Counter(i for a in E if set(a)<=X for i in a)
        if not d:break
        h=max(d,key=lambda i:(d[i],-i))
        X.remove(h);L.append(h)
    return L
def symbolic(V,E,H,w):
    D=Diagram(sum(m!=0 for m in E.values()))
    order=[e for e in sorted(E)if E[e]]
    wt=[E[e].bit_count()for e in order]
    G={e:(D.literal(order.index(e)+1)if m else 1)for e,m in sorted(E.items())}
    def solve(h,rev):
        z={v:int(v==h)for v in V}
        for _ in V:
            w.charge('visits',len(G))
            old=z.copy()
            for (a,b),t in G.items():
                if rev:a,b=b,a
                if z[a] and z[b]!=1:z[b]=D.apply(z[b],D.apply(z[a],t),True)
            if z==old:return z
        raise AssertionError
    try:
        table=[]
        for h in H:
            F,R=solve(h,False),solve(h,True)
            table.append([D.apply(F[i],R[i])for i in sorted(V)])
    finally:print('diagram',len(D.nodes),len(D.ops),w,flush=True)
    return D,wt,table,order
def test(label,V,E,H,w):
    D,wt,T,order=symbolic(V,E,H,w)
    assert len(wt)<=12
    def bit(z,m):
        while z>1:
            i,a,b=D.nodes[z]
            z=b if m>>(i-1)&1 else a
        return z
    hist=Counter()
    for m in range(1<<len(wt)):
        active=[e for e in E if not E[e]or m>>order.index(e)&1]
        peak=max([1]+list(map(len,parts(V,active))))
        assert peak==max([1]+[sum(bit(z,m)for z in row)for row in T])
        hist[peak]+=prod((1<<d)-1 for i,d in enumerate(wt)if m>>i&1)
    expected=ast.literal_eval((Path(__file__).parent.parent/'project275'/'main.log').read_text().split('result '+label+' ')[1].splitlines()[0])
    assert hist==expected
    print("hist",label,dict(sorted(hist.items())))
if __name__=='__main__':
    for label,donors in samples(sys.argv[1:]):
        if label not in 'IAD':continue
        w=Work()
        V,E,r=data(donors,w)
        H=hubs(V,E,False,w)
        C=hubs(V,E,True,w)
        print("shape",label,len(V),len(E),Counter(m.bit_count()for m in E.values()),list(map(len,parts(V,E))))
        print("hubs",H,"cover",C)
        print('outside',Counter((sum(j==i for a,j in E),sum(a==i for a,j in E))for i in V-set(H)))
        if label=='I':
            print('edges',sorted((i,j,m.bit_count())for (i,j),m in E.items()))
            try:symbolic(V,E,H[:1],w)
            except OverflowError as e:print("stop",str(e))
        else:test(label,V,E,H,w)
