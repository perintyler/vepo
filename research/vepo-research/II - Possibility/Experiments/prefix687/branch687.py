from glued687 import *
from maximal678 import obligations,upper,dominates
def shorten(a,H,d,m,out,w):
    f,res=simplify_units(sorted(H),w)
    f.add(TRUE)
    rows=set(map(frozenset,res))
    def proves(r):
        w.charge('test',len(r))
        return bool(f.intersection(r) or any(-i in r for i in r) or frozenset(i for i in r if -i not in f) in rows)
    todo=[q for q in obligations(a,m) if not proves(q)]
    c=upper(a,m,proves)
    return len(todo),c,todo[:4],any(all(i<=j for i,j in zip(v,c)) for v,d in out)
def prove():
    a,H,U,out=interface()
    w=Work()
    S=get().seed|{206,1059,1151,1888}
    for i in [206,1125]:
        G=H|signed({i:a.obs[i]},a.input^{i})
        (c,d),[(m,_)]=min(out.items())
        z=m-{206: {186},1125:{1445}}[i]
        print('short',i,shorten(a,G,d,z,out,w))
    U=[1852,1880,1882,1883]
    S.update(U)
    for n in range(1<<len(U)):
        z={j for i,j in enumerate(U) if n>>i&1}
        if z&{206,1125}:continue
        G=H|signed({j:a.obs[j] for j in S},a.input^{1888}^z)
        u=model(set(a.x),sorted(G),(),[],w)
        if u is None:continue
        ids=sorted(S)
        V=sizes(a)[0]|{2143,2145,2146,2150,2151}
        assert all(scope(a.obs[j])<=V for j in S)
        p=Pair(u,{r for r in a.B if scope(r)<=V},{r for r in a.F if scope(r)<=V},{j:a.D[j] for j in S&a.D.keys()},[a.K[i] for i in ids])
        target={(c,frozenset(ids[i] for i in o^p.input)) for c,v in p.images().items() for o in v}
        print("compare",n,target==set(out),len(target),sorted(c for c,d in target-set(out))[:4],p.w["scan"])
        if target!=set(out):
            for e in [{1485,1497},{1485,1497,2119}]:
                print("vs",sorted(e),shorten(a,G,d,m^e,out,w))
    print("work",dict(w))
if __name__=='__main__':prove()
