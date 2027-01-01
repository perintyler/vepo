from probe import W,prefixes,git,TIP,certify,_dist,inf,Counter,Answer

def probe(g,I,P,w):
    a,b=I
    dx,dy=[_dist(g,x) for x in I]
    heads=tuple(x for x,d in [(a,dy),(b,dx)] if x not in d)
    if len(heads)==2 and any((p in dx)!=(p in dy) for p in P):
        return None
    l,m=[min(d.get(p,inf) for p in P)+1 for d in [dx,dy]]
    dangers=set()
    winners=[]
    for u,v in [w]+([(1,1)] if len(heads)==2 and w[0]!=w[1] else []):
        best=min(((u*dx[x]+v*dy[x],x) for x in dx.keys()&dy.keys()),default=(inf,None))
        if best[0]>=u*l+v*m:
            return None
        winners.append(best[1])
        for x in g:
            if x not in heads and x!=best[1]:
                if (u*min(dx.get(x,inf),l)+v*min(dy.get(x,inf),m),x)<best:
                    dangers.add(x)
    return Answer(heads,winners[-1] if len(heads)==2 else None,winners[0]),dangers

def tests(h,I,p,w,c):
    value=probe(h,I,p,w)
    if value is None:
        return 1000000,1000000
    resp,dangers=value
    if not dangers:
        assert resp==certify({v:h[v] for v in h if v not in p},I,w)
        return 0,0
    c['checks']+=1
    c['max_width']=max(c['max_width'],len(p))
    c['max_threats']=max(c['max_threats'],len(dangers))
    reach={x:{x} if x in p else set() for x in h}
    for j in range(1,len(h)+1):
        c['pass'+str(j)]+=sum(map(len,h.values()))
        change=0
        for v in reversed(h):
            for x in h[v]:
                old=len(reach[v])
                reach[v]|=reach[x]
                change+=len(reach[v])-old
        if all(reach[x]==p for x in dangers):
            assert resp==certify({v:h[v] for v in h if v not in p},I,w)
            return j if len(p)<=64 else 1000000,len(dangers)
        if not change:
            break
    return 1000000,1000000

def main():
    raw=[r.split() for r in git('rev-list','--parents','--topo-order',TIP).decode().splitlines()]
    ids={x:i for i,x in enumerate(sorted(r[0] for r in raw))}
    caps=[1,2,3,4,64]
    for label,order in [('natural',tuple),('reverse',lambda a:tuple(reversed(a))),('sorted',lambda a:tuple(sorted(a)))]:
        g={ids[v]:order(tuple(ids[y] for y in row)) for v,*row in raw}
        for w in W:
            c=Counter()
            for I in g.values():
                if len(I)!=2:
                    continue
                done=set()
                for cost,h,p in prefixes(g,I):
                    if p is None:
                        break
                    if len(p)<2 or sum(map(len,h.values()))>4*cost:
                        continue
                    r,d=tests(h,I,p,w,c)
                    for cap in caps:
                        for tag,num in [('r',r),('d',d)]:
                            k=tag+str(cap)
                            if cap>=num and k not in done:
                                c[k]+=cost
                                done.add(k)
                    if len(done)==10:
                        break
                for tag in 'rd':
                    for cap in caps:
                        if (k:=tag+str(cap)) not in done:
                            c[k]+=cost
            print(label,w,[c[t+str(j)] for t in 'rd' for j in caps],*[c[k] for k in ['checks','max_width','max_threats','pass1','pass2','pass3']])
if __name__=='__main__':
    main()
