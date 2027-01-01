from common683 import *
def restore(p,j,a):
    w=Work()
    n,choose,G,facts,gap=analyze(a,w)
    assert not gap
    V=set(a.x)
    B=a.B|signed(a.obs,a.input)
    k,pick=book(V,G,w)
    r,rows=simplify_units(sorted(B),w)
    s,other=simplify_units(sorted(G),w)
    diff=s-r
    active=set(map(abs,diff))
    fixed={abs(t):t>0 for t in diff}
    mixed=[r for r in rows if set(map(abs,r))&active and not set(map(abs,r))<=active]
    residual=set(map(frozenset,rows))
    left=set(map(frozenset,other))-residual
    unknown=[]
    for q in sorted(left,key=sorted):
        if simplify_units(sorted(B|{(-t,) for t in q}),w) is not None:unknown.append(q)
    z=a.x|fixed
    assert valid(z,G) and direct(a,z)==a.images()
    print('reset',p,j,len(active),len(mixed),len(left),len(unknown),sum(z[t]!=a.x[t] for t in V),sorted(diff,key=abs))
    assert not unknown
    if not mixed:
        local={q for q in rows if set(map(abs,q))<=active}
        m,choice=book(active,local,w)
        assert n==m*k
        print('product',p,j,m)
if __name__=='__main__':
    groups={p:[(path,(r,g),n) for path,t,r,g,n in chunks] for p,chunks in records()}
    for p,j,V,B,T,D,x,r in samples():restore(p,j,Pair(x,B,B|T,D,groups[p]))
