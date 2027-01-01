from prefix687 import *
from common686 import implies
from sample666 import model
def interface():
    a,S,I,out=start()
    qs=[]
    w=Work()
    for (c,d),[(m,_)] in sorted(out.items()):
        f,res=simplify_units(sorted(task(a,I,d)),w)
        assert m=={abs(i) for i in f if -h(i) in f and abs(i) in a.x}
        assert len(m)==c[2] and not d&a.D.keys()
        qs.append(universal(a,I,d,m))
    H=set().union(*qs)
    def link(Q,n):
        def g(i):return i if abs(i)==TRUE else i+3000*n*(1 if i>0 else -1)
        C={tuple(map(g,q)) for q in Q}
        for r in a.obs.values():
            s=tuple(map(g,r))
            C.update(tuple(-t for t in r)+(i,) for i in s)
            C.update(tuple(-t for t in s)+(i,) for i in r)
        return C
    assert max(a.x)<3000
    for i in [2,1,0]:
        G=qs[i]|link(qs[(i+1)%3],1)|link(qs[(i+2)%3],2)
        if not implies(a,G,G|H,Work()):break
    else:raise ValueError('no glue')
    f,res=simplify_units(sorted(H),w)
    f.add(TRUE)
    free=sorted(j for j in S-I if not any(-t in f for t in a.obs[j]) and not f.issuperset(a.obs[j]))
    assert all(f.issuperset(a.obs[j])==(j in a.input) for j in S-set(free))
    print('interface',len(H),free,dict(w))
    return a,H,free,out
if __name__=='__main__':
    a,H,U,out=interface()
    w=Work()
    u,_=canonical(a)
    for n in range(1<<len(U)):
        z={j for i,j in enumerate(U) if n>>i&1}
        G=H|signed({j:a.obs[j] for j in U},a.input^z)
        x=model(set(a.x),sorted(G),(),[{k for k in u if u[k]}],w)
        if x is None:continue
        p=Pair(x,a.B,a.F,a.D,a.K)
        try:
            data={(c,frozenset(t^p.input)) for c,v in p.images().items() for t in v}
        except OverflowError as e:
            print('unknown',n,repr(e));continue
        print('trial',n,sorted(z),len(p.input^a.input),data==set(out),sorted(c for c,d in data-set(out))[:3],p.w['scan'])
    print('work',dict(w))
