from choices300 import *
def grouped(path,C,D):
    fixed={}
    units=defaultdict(dict)
    for i,(a,b)in D.items():
        if a==b:
            fixed[i]=-a-1
            units[path[i]][a]=i
    sub,S,M=collapse(path,C,union(1<<p for p in path.values()),fixed)
    rep={v:i for i,Z in M.items()for v in Z}
    S=set(S)
    for row in units.values():
        order=[rep[row[k]]for k in sorted(row)]
        S.update((-b,a)for a,b in zip(order,order[1:]))
    return sub,sorted(S),M
def domain(path,C,limits,k,w):
    D={i:(0,limits[p]-1)for i,p in path.items()}
    for step in range(30):
        sub,S,M=grouped(path,C,D)
        idx,F,down,up=index(sub,S,w)
        if any(f.bit_count()>k for f in F):return None,('width',step)
        groups=defaultdict(list)
        for i,p in sub.items():groups[p].append(i)
        E=D.copy()
        for p,row in groups.items():
            if len(row)<limits[p]:return None,('count',p)
            w.charge("dpairs",len(row)**2)
            for x,y in permutations(row,2):
                a,b=idx[x],idx[y]
                if not down[a]>>b&1:continue
                mask=down[a]&up[b]
                w.charge("interval",mask.bit_count())
                d=int(union(F[z]for z in labels(mask)).bit_count()>k)
                E[x]=max(E[x][0],D[y][0]+d),E[x][1]
                E[y]=E[y][0],min(E[y][1],D[x][1]-d)
                if any(E[i][0]>E[i][1]for i in [x,y]):return None,('conflict',step,p,x,y)
            if not all(any(E[v][0]<=b<=E[v][1]for v in row)for b in range(limits[p])):return None,('empty',p)
        if E==D:return D,('open',step,len(sub),len(S))
        D=E
    raise OverflowError("rounds")
def candidates(path,C,w):
    G=propagate(path,C,w)
    f=Ports(path,G,C,w)
    x,cores=master(f,8,w)
    for u in minimum(cores,w):
        if f.eval(f.V^u)>8:continue
        assert u>>131&1
        limits={p:1+(u>>p&1)+int(p==131)for p in sorted(set(path.values()))}
        D,r=domain(path,C,limits,8,w)
        print("test",list(labels(u)),r,flush=True)
        if D:yield limits,D
