def solve(n, factors, weights, origin):
    rank={'P':0,'U':1,'F':2}; end=[[] for _ in range(n)]; base=0
    for s,t in factors:
        if s: end[max(s)].append((s,t))
        else: base=max(base,rank[t[0]])
    front=[tuple(j for j in range(i) if any(j in s and max(s)>=i for s,t in factors)) for i in range(n+1)]
    dp={((),base):(0,0,0)}
    for i in range(n):
        out={}; nf=front[i+1]
        for (key,v),(d,u,m) in dp.items():
            vals=dict(zip(front[i],key))
            for b in (0,1):
                z=v
                for s,t in end[i]:
                    q=sum(((b if j==i else vals[j])<<k) for k,j in enumerate(s)); z=max(z,rank[t[q]])
                nk=tuple(b if j==i else vals[j] for j in nf); k=(nk,z); cand=(d+(b!=((origin>>i)&1)),u+b*weights[i],m|(b<<i)); old=out.get(k)
                if old is None or cand[0]<old[0] or (cand[0]==old[0] and (cand[1]>old[1] or (cand[1]==old[1] and cand[2]<old[2]))): out[k]=cand
        dp=out
    best=None
    for (k,v),x in dp.items():
        if v==0 and (best is None or x[0]<best[0] or (x[0]==best[0] and (x[1]>best[1] or (x[1]==best[1] and x[2]<best[2])))): best=x
    return None if best is None else best[2]
