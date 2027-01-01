def project(rows,edges,x,omega,rounds):
    h=len(rows[0])
    inc=[[] for row in rows]
    f=[[0.]*h for _ in edges]
    for k,(i,j,w) in enumerate(edges):
        inc[i].append((f[k],-1))
        inc[j].append((f[k],1))
    for t in range(1,rounds+1):
        for i,es in enumerate(inc):
            a=x[i]
            if not es:continue
            for b in range(h):
                if a==b:continue
                gap=rows[i][a]-rows[i][b]
                for r,s in es:gap+=s*(r[a]-r[b])
                if gap>0:
                    d=omega*gap/(2*len(es))
                    for r,s in es:
                        r[b]+=s*d
                        r[a]-=s*d
        for (i,j,w),r in zip(edges,f):
            for b in range(1,h):
                for a in range(b):
                    d=r[b]-r[a]-w
                    if d>0 or a==x[i] and b==x[j]:
                        r[b]-=omega*d/2
                        r[a]+=omega*d/2
        if t in (1,10,50,100,200,500,rounds):
            yield t,f

def bound(rows,edges,f,Q=2**24):
    h=len(rows[0])
    costs=[[Q*y for y in row] for row in rows]
    acc=0
    for (i,j,w),row in zip(edges,f):
        r=[round(Q*y) for y in row]
        for a in range(h):
            costs[i][a]-=r[a]
            costs[j][a]+=r[a]
        acc+=min(0,min(Q*w+r[a]-r[b] for b in range(1,h) for a in range(b)))
    return (acc+sum(map(min,costs)))/Q
