from masks686 import *
from sample666 import model
def verify():
    a,S,out=active()
    assert all(len(U)==1 for U in out.values())
    V=set(a.x)
    filt={j:a.obs[j] for j in S}
    pre=a.B|signed(filt,a.input)
    union=set().union(*(q for [(m,q)] in out.values()))
    w=Work()
    u,edits=canonical(a)
    assert valid(u,union)
    present={i for i in V if u[i]}
    kept=set()
    def probe(x):
        assert valid(x,pre)
        image=frozenset(labels(x,a.obs))
        if image in kept:return
        kept.add(image)
        fixed=signed(a.obs,image)
        Y=[]
        for tag,[(m,q)] in out.items():
            y=model(V,sorted(q|fixed),(),[present],w)
            if y:
                assert labels(y,a.obs)==image and valid(y,q)
                z=toggle(y,m)
                assert valid(z,a.F) and labels(z,a.obs)==image^tag[1]
            Y.append(bool(y))
        together=bool(model(V,sorted(union|fixed),(),[present],w))
        assert not together or all(Y)
        pair=Pair(x,a.B,a.F,a.D,a.K)
        direct={(c,frozenset(o^image)) for c,T in pair.images().items() for o in T}
        assert all(Y)==(direct==set(out))
        print('sample',len(kept),len(image^a.input),len(image),''.join(str(int(k)) for k in Y),together,len(direct),pair.w['states'])
    probe(a.x)
    for g in [union,pre]:
        free=cubes(u,g,a.K,a.D,Work())[1][0]
        print('free',len(free))
        assert whole(u,free,g)
        rng=Random(686)
        for k in [1,2,4,8,16,32,64,len(free)//2,len(free)]:
            probe(toggle(u,set(rng.sample(sorted(free),k))))
    print('work',dict(w))
if __name__=='__main__':verify()
