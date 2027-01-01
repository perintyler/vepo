def solve(n, factors, weights, origin):
    rank={'P':0,'U':1,'F':2}
    end=[[] for _ in range(n)]
    base=0
    for scope,table in factors:
        if scope:
            end[max(scope)].append((scope,table))
        else:
            base=max(base,rank[table[0]])
    front=[tuple(j for j in range(i) if any(j in s and max(s)>=i for s,t in factors)) for i in range(n+1)]
    dp={((),base):(1,0,0)}
    for i in range(n):
        nf=front[i+1]; out={}
        for (key,v),cnt in dp.items():
            vals=dict(zip(front[i],key))
            for b in (0,1):
                z=v
                for s,t in end[i]:
                    q=sum(((b if j==i else vals[j])<<k) for k,j in enumerate(s))
                    z=max(z,rank[t[q]])
                nk=tuple(b if j==i else vals[j] for j in nf); k=(nk,z)
                a=out.get(k,(0,0,0)); out[k]=tuple(a[x]+cnt[x] for x in range(3))
        dp=out
    return tuple(sum(c[j] for (k,v),c in dp.items() if v==j) for j in range(3))
