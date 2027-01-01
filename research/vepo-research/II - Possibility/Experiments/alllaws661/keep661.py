from cut661 import *
def grow(p,V,F,T,D,G,prior):
    B=F|G
    A,U=seed(p)
    full=Projection(V,sorted(B|T),D)
    print('target',p,dict(full.work))
    seen=set()
    for step in range(10):
        assert frozenset(U) not in seen
        seen.add(frozenset(U))
        w=Work()
        tests=requirements(full,*joint(V,B|A,D,sorted(U),w),w)
        menu=cuts(tests,w)
        print('menu',p,step,len(A),len(U),len(tests),len(menu),Counter(map(len,menu)),dict(w))
        assert all(menu)
        added=set()
        proofs=[]
        for c,qs in menu.items():
            rows=sorted(B|(T-c))
            choices=[]
            for q in qs:
                pins={t for j in q for t in D[j]}-{TRUE}
                alt=explain(rows,sorted(pins),w)
                if alt is None:
                    s=Work()
                    x=model(V,rows,tuple(sorted(-t for t in pins)),[],s)
                    assert x is not None and valid(x,rows) and set(q)<=labels(x,D)
                    assert {r for r in T if not valid(x,[r])}==c
                    assert refuted(sorted(B|T),[tuple(sorted(pins))],w)[0]
                    proofs.append([p,q,sorted(c),hex(sum(1<<i for i in V if x[i])),dict(s)])
                    break
                more=(alt&T)-A
                assert more-U
                choices.append(more)
            else:
                best=min(choices,key=lambda z:(len(z-U-added),len(z),sorted(z)))
                added.update(best)
                print('escape',p,sorted(c),len(qs),sorted(best))
        print("more",p,len(added),sorted(added),dict(w))
        if not added:
            assert len(proofs)==len(menu)
            for rec in proofs:print("witness",json.dumps(rec))
            print("cover",json.dumps([p,sorted(A),sorted(U),[sorted(c) for c in menu]]))
            return
        U=set().union(added,*menu)
    raise OverflowError
if __name__=='__main__':
    for args in docs():grow(*args)
