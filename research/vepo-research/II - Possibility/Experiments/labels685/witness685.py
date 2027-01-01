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
            verify(t,S,left,right,cut,w)
            bad.add(cut)
    return count,bad

def verify(t,S,u,v,cut,w):
    a=t.a
    w.charge("check",sum(map(len,a.B))+sum(map(len,a.F))+4*len(a.K))
    assert valid(u,a.B) and valid(v,a.F)
    du=labels(u,a.obs)^a.input
    dv=labels(v,a.obs)^a.input
    assert du.isdisjoint(S) and set(a.D).isdisjoint(dv&S)
    assert (du|dv)&(t.U-S)==cut
    bills=[a.K[i] for i in dv&S]
    c=len({p for p,r,n in bills}),sum(n for p,r,n in bills),sum(u[i]!=v[i] for i in u)
    assert (c,frozenset(dv&S)) not in t.goal
    assert not any(d!=c and all(i<=j for i,j in zip(d,c)) for d,_ in t.goal)
    return c
def single(t,i,w):
    a=t.a
    S=t.U-{i}
    ids=sorted(S)
    sub=Pair(a.x,a.B,a.F,{i:a.D[i] for i in a.D if i in S},[a.K[i] for i in ids])
    assert sum(p.count for p in sub.plans.values())<=512
    for c,p in sub.plans.items():
        for j in range(p.count):
            u,v,out=sub.witness(c,j)
            if (c,frozenset(ids[k] for k in out^sub.input)) in t.goal:continue
            price=verify(t,S,u,v,{i},w)
            return price
    raise AssertionError
if __name__=='__main__':
    t=get()
    w=Work()
    paid=set().union(*(s for c,s in t.goal))
    assert len(paid)==17 and len(t.seed)==59 and paid<=t.seed
    prices=Counter(single(t,i,w) for i in t.seed-paid)
    print('witness',sum(prices.values()),len(prices),dict(w))
    V=sizes(t.a)[0]
    opt={206,1059,1151,1849,1852}
    cuts=[]
    for j in [206,1059,1151,1849]:
        n,rows=extend(t,t.seed|(opt-{j}),V,w)
        cuts.append(min(rows,key=lambda r:(len(r),sorted(r))))
    assert all(not (i&j or i&t.seed or j&t.seed) for i,j in combinations(cuts,2))
    print("disjoint",list(map(sorted,cuts)),dict(w))
    S=t.seed|{206,1059,1151,1888}
    sub=oracle(t,V|{2143,2145,2146,2150,2151})
    assert len(S)==63 and not sub.test(S)
    print('cert',len(S),len(sub.a.B),len(sub.a.F),len(S&t.a.D.keys()),dict(sub.w))
