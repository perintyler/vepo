from functools import lru_cache
def chain(h,F,m,d,c):
    from progress import _bits
    from forced import _requirements
    req=_requirements(d,50000)
    moves=[]
    for i in range(len(m)):
        prefix=(1<<i)-1
        loc={x:j for j,x in enumerate(req[i])}
        moves.append([(loc[x&prefix],-1 if x>>i else loc[x|d[i]&prefix]) for x in req[i+1]])
    def price(counts):
        v=(1,)
        for k,r,arcs in zip(counts,m,moves):
            v=tuple(v[a] if b<0 else (v[a]<<k)+(v[b] if k<r else 0) for a,b in arcs)
        return v[0]
    @lru_cache(None)
    def visit(counts):
        if visit.cache_info().misses>50000:raise OverflowError()
        t=sum(counts)
        if not t:return ()
        if (price(counts)-1).bit_length()>(c.plans[t][0]-1).bit_length():return None
        for i,k in enumerate(counts):
            if k:
                prefix=visit(counts[:i]+(k-1,)+counts[i+1:])
                if prefix is not None:return prefix+(list(_bits(h.groups[F[i]]))[k-1],)
    a=visit(c.plans[20][1])
    print('path',a,visit.cache_info(),flush=True)
    return a
