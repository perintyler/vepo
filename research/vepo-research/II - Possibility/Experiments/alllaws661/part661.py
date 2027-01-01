from cut661 import *
from types import SimpleNamespace
def subsets(full,weak,D,w):
    groups,weights,X,Y=refine(weak,full)
    ids=defaultdict(list)
    for j,b in groups.items():ids[b].append(j)
    lost=[]
    for y in Y:
        w.charge('compare',len(X))
        if not any(x&y==x for x in X):lost.append(tuple(bits(y)))
    used={j for row in lost for t in row for j in ids[t]}
    print('lost',len(lost),len(used),sum(prod(weights[t] for t in row) for row in lost))
    return SimpleNamespace(group=groups,edges=lost),{j:D[j] for j in sorted(used)}
def grow(p,V,F,T,D,G,prior):
    B=F|G
    A,U=seed(p)
    full=Projection(V,sorted(B|T),D)
    print('target',p,dict(full.work))
    weak=Projection(V,sorted(B|A),D)
    print('weak',p,dict(weak.work))
    target,H=subsets(full,weak,D,Work())
    for step in range(10):
        w=Work()
        tests=requirements(target,*joint(V,B|A,H,sorted(U),w),w)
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
                more=(alt&T)-A-U
                assert more
                choices.append(more)
            else:
                best=min(choices,key=lambda z:(len(z-added),len(z),sorted(z)))
                added.update(best)
                print('escape',p,sorted(c),len(qs),sorted(best))
        print("more",p,len(added),sorted(added),dict(w))
        if not added:
            assert len(proofs)==len(menu)
            for rec in proofs:print("witness",json.dumps(rec))
            print("cover",json.dumps([p,sorted(A),sorted(U),[sorted(c) for c in menu]]))
            return
        U.update(added)
    raise OverflowError
if __name__=='__main__':
    for args in docs():grow(*args)
