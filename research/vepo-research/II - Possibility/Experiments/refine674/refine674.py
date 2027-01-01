from audit671 import *

def refine(x,B,F,D,K,w):
    H=set()
    C={}
    I=set()
    caller=labels(x,D)
    obs={i:q for i,(p,q,n) in enumerate(K)}
    active=labels(x,obs)
    trace=[]
    width=sum(map(len,F))+sum(len(r) for r in D.values())+sum(map(len,obs.values()))
    for step in range(64):
        ix=LiftFront(x,H,C,[K[i] for i in sorted(I)])
        for key,n in ix.work.items():w.charge(key,n,{'states':200000,'terms':200000,'cells':2000000}.get(key,40000000))
        size=sum(plan.count for plan in ix.plans.values())
        w.charge("masks",size,4096)
        trace.append((len(H),len(C),len(I),size))
        if size>512:raise OverflowError(("batch",trace))
        proposals={c:{ix.mask(c,t) for t in range(plan.count)} for c,plan in ix.plans.items()}
        assert sum(map(len,proposals.values()))==size
        h,cost,call=set(),set(),set()
        for z in set().union(*proposals.values()):
            w.charge("audit",width)
            y=toggle(x,z)
            h.update(r for r in F if not valid(y,[r]))
            call.update(labels(y,D)^caller)
            cost.update(active^labels(y,obs))
        assert h.isdisjoint(H) and call.isdisjoint(C)
        if h or call or cost-I:
            H.update(h)
            C.update({j:D[j] for j in call})
            I.update(cost)
            continue
        scope=lambda r:set(map(abs,r))-{TRUE}
        R=set().union(*(scope(r) for r in [*H,*C.values(),*(obs[i] for i in I)]))
        G=set(B)
        def add(r):
            w.charge("guard",len(r))
            s=set(r)-{-TRUE}
            if TRUE not in s and not any(-i in s for i in s):
                assert s
                G.add(tuple(sorted(s)))
                if len(G)>20000:raise OverflowError('rows')
        for i in R:add((i if x[i] else -i,))
        for z in set().union(*proposals.values()):
            assert z<=R
            def flip(r):return tuple(-t if abs(t) in z else t for t in r)
            for r in F:add(flip(r))
            for d,kept in ((D,C),(obs,I)):
                for j,q in d.items():
                    if j in kept:continue
                    if not z.isdisjoint(scope(q)):
                        add(tuple(-t for t in q))
                        add(tuple(-t for t in flip(q)))
        assert valid(x,G)
        return proposals,R,G,trace
    raise OverflowError('rounds')

def main():
    refs=dict(known())
    groups={p:[(path,(r,g),n) for path,t,r,g,n in chunks] for p,chunks in records()}
    for p,j,V,B,T,D,x,r in samples():
        K=groups[p]
        w=Work()
        try:ans,R,G,trace=refine(x,B,B|T,D,K,w)
        except OverflowError as e:
            print('limit',p,j,str(e)[:250],dict(w))
            continue
        assert ans==plans(x,B|T,D,K)
        docs=cubes(x,G,K,D,w)
        prev,old,ex=refs[p,j]
        for free,ids in docs:
            assert whole(x,free,G)
            assert ans==plans(toggle(x,free),B|T,D,K)
        print('case',p,j,len(prev),len(R),len(G),[len(s) for s,_ in ex],[len(s) for s,_ in docs],trace,dict(w))
        print('data',json.dumps([p,j,sorted(R),sorted(G),[[sorted(s),ids] for s,ids in docs]]))
if __name__=='__main__':main()
