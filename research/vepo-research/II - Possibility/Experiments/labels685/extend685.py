from outer685 import *
def extend(t,S,V,w):
    a=t.a
    ids=sorted(i for i in S if scope(a.obs[i])<=V)
    K=[a.K[i] for i in ids]
    D={i:a.D[i] for i in ids if i in a.D}
    B={r for r in a.B if scope(r)<=V}
    F={r for r in a.F if scope(r)<=V}
    relax=Pair(a.x,B,F,D,K)
    bad=set()
    count=0
    assert sum(q.count for q in relax.plans.values())<=512
    for c,plan in sorted(relax.plans.items()):
        for j in range(plan.count):
            u,v,out=relax.witness(c,j)
            tag=(c,frozenset(ids[i] for i in out^relax.input))
            if tag in t.goal:continue
            count+=1
            z=frozenset(i for i in V if u[i]!=v[i])
            H=a.B|{toggled(r,z) for r in a.F}|{(i if u[i] else -i,) for i in V}
            extra={i:a.obs[i] for i in S-set(ids)}
            pins=signed(extra,a.input)
            H.update(pins|{toggled(r,z) for r in pins})
            w.charge("calls",1,512)
            ix=LiftFront(a.x,H,{},[])
            for k,n in ix.work.items():w.charge(k,n,{'states':200000,'cells':2000000}.get(k,40000000))
            if not ix.plans:continue
            d,=ix.plans
            left=toggle(a.x,ix.mask(d))
            right=toggle(left,z)
            assert valid(left,H) and valid(right,a.F)
            lost=(labels(left,a.obs)^a.input)|(labels(right,a.obs)^a.input)
            cut=frozenset(lost&t.U-S)
            assert cut
            bad.add(cut)
    return count,bad
if __name__=='__main__':
    t=get()
    V=sizes(t.a)[0]
    opt={206,1059,1151,1849,1852}
    w=Work()
    for j in sorted(opt):
        n,cuts=extend(t,t.seed|(opt-{j}),V,w)
        print('ext',j,n,len(cuts),sorted(map(sorted,minimal(cuts,w)))[:6],w['states'])
    print('work',dict(w))
