from rank614 import inputs,queries,Work,Path,offset,project,min_fill,defaultdict,Diagram,inverter

def maximize(Q,D,W,w):
    G={i+offset:set() for i in D}
    for c in Q:
        s=set(map(abs,c))
        for t in s:G.setdefault(t,set()).update(s-{t})
    order,width=min_fill(G,w)
    ranks={t:i+1 for i,t in enumerate(order)}
    d=Diagram(len(order))
    neg=inverter(d)
    buckets=defaultdict(list)
    def store(M):
        if not M:raise ValueError('unsat')
        w.charge('states',len(M),200000)
        w['peak']=max(w['peak'],len(M))
        buckets[min(d.nodes[u][0] for u in M.values())].append(M)
    for c in Q:
        u=0
        for t in c:u=d.apply(u,d.literal(ranks[abs(t)]*(1 if t>0 else -1)),True)
        if u!=1:store({0:u})
    for j,a in W.items():
        if a:
            k=ranks[offset+j]
            store({0:d.literal(-k),a:d.literal(k)})
    for i in range(1,len(order)+1):
        if i not in buckets:continue
        L=buckets.pop(i)
        M={0:1}
        for R in sorted(L,key=len):
            w.charge('join',len(M)*len(R),2000000)
            Y=defaultdict(int)
            for a,u in M.items():
                for b,v in R.items():
                    z=d.apply(u,v)
                    if z:Y[a+b]=d.apply(Y[a+b],z,True)
            M=Y
        seen=0
        Z={}
        for a,u in sorted(M.items(),reverse=True):
            k,l,h=d.nodes[u]
            y=d.apply(l,h,True) if k==i else u
            better=d.apply(y,neg(seen))
            if better:Z[a]=better
            seen=d.apply(seen,y,True)
        store(Z)
        if len(d.ops)>180000:
            w.charge("apply",len(d.ops))
            d.ops.clear()
        if len(d.nodes)>45000:
            from caller_diagrams import compact
            w.charge("nodes",len(d.nodes))
            w.charge("apply",len(d.ops))
            if len(d.nodes)>100000:raise OverflowError('active nodes')
            roots={t:t for g in buckets.values() for m in g for t in m.values()}
            neg.cache_clear()
            d,T=compact(d,roots)
            neg=inverter(d)
            for j in buckets:
                buckets[j]=[{a:T[t] for a,t in m.items()} for m in buckets[j]]
    w.charge('apply',len(d.ops))
    w.charge('nodes',len(d.nodes))
    assert all(list(m.values())==[1] for m in buckets[len(order)+1])
    return sum(next(iter(m)) for m in buckets[len(order)+1])

if __name__=='__main__':
    V,C,D,L,N=inputs()
    scores={t[1]:int(t[2]) if t[2]!='None' else None for t in map(str.split,Path(__file__).with_name('rank.log').read_text().splitlines()) if t and t[0]=='case'}
    Q,A=project(V,C,D,Work(),True,16)
    for name,W,on,off in queries(D,L,N):
        w=Work()
        try:
            q=Q+tuple((offset+t,) for t in on)+tuple((-offset-t,) for t in off)
            score=maximize(q,D,W,w)
        except ValueError as e:
            if str(e)!='unsat':raise
            score=None
        except OverflowError as e:
            print(name,'unknown',str(e),dict(w))
            continue
        print(name,score,dict(w))
        assert score==scores[name]
