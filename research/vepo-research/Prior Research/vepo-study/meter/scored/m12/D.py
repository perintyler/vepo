def solve(n, factors, weights, origin):
    rank={'P':0,'U':1,'F':2}; end=[[] for _ in range(n)]; base=0
    for s,t in factors:
        if s: end[max(s)].append((s,t))
        else: base=max(base,rank[t[0]])
    front=[tuple(j for j in range(i) if any(j in s and max(s)>=i for s,t in factors)) for i in range(n+1)]
    dp={((),base):(1,[0]*n)}
    for i in range(n):
        out={}; nf=front[i+1]
        for (key,v),(cnt,vec) in dp.items():
            vals=dict(zip(front[i],key))
            for b in (0,1):
                z=v
                for s,t in end[i]:
                    q=sum(((b if j==i else vals[j])<<k) for k,j in enumerate(s)); z=max(z,rank[t[q]])
                nk=tuple(b if j==i else vals[j] for j in nf); k=(nk,z); old=out.get(k)
                nv=vec.copy()
                if b: nv[i]+=cnt
                if old is None: out[k]=(cnt,nv)
                else:
                    old[0]+=cnt
                    for h in range(n): old[1][h]+=nv[h]
        dp=out
    ans=[0]*n
    for (k,v),(cnt,vec) in dp.items():
        if v==0:
            for i in range(n): ans[i]+=vec[i]
    return tuple(ans)
