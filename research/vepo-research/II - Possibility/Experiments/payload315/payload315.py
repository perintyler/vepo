from split314 import *
from functools import lru_cache
def companions(sizes,G,anchor,k,w):
    group=next(set(row)for row in scc(G)if anchor in row)
    assert len(group)==k-2
    possible=set()
    for x in sorted(G.keys()-group):
        g={v:set(row)for v,row in G.items()}
        g[x].add(anchor);g[anchor].add(x)
        w.charge("ties",len(g)+sum(map(len,g.values())))
        core=tuple(sorted(next(row for row in scc(g)if anchor in row)))
        if len(core)<=k and len(core)==len({p for p,j in core}):
            possible.add((sum(sizes[v]for v in core),core))
    return sorted(possible)
def sufficient(path,C,Q,A,w):
    by={}
    time={}
    jobs=defaultdict(list)
    for j,row in enumerate(Q):
        for v in row:
            e=path[v],A[v][0]
            by[v]=e;time[e]=j;jobs[e].append(v)
    G={e:({(e[0],e[1]-1)}if e[1]else set())for e in jobs}
    for c in C:
        w.charge('choices',len(c)**2)
        opt=[(by[-x],by[y])for x in c for y in c if x<0<y and time[by[-x]]>=time[by[y]]]
        a,b=max(opt,key=lambda ab:(time[ab[0]]-time[ab[1]],ab[0]==ab[1]))
        G[a].add(b)
    return G,jobs
def packing(G,size,jobs,tie,rng,trial,limit,w):
    g={v:set(row)for v,row in G.items()}
    for a in tie:g[a].add(tie[0]);g[tie[0]].add(a)
    L=scc(g)
    ix={e:j for j,row in enumerate(L)for e in row}
    P={j:{ix[v]for e in row for v in g[e]}-{j}for j,row in enumerate(L)}
    S={j:set()for j in P}
    mass=[sum(size[e]for e in row)for row in L]
    files=[{p for p,b in row}for row in L]
    if max(mass)>limit:return
    for j,row in P.items():
        for v in row:S[v].add(j)
    if trial%2:P,S=S,P
    @lru_cache(None)
    def depth(j):return 1+max((depth(v)for v in S[j]),default=0)
    priority={}
    for j in P:
        a,b,c,d=depth(j),len(L[j]),mass[j],rng.random()
        priority[j]=[(a,b,c,d),(b,a,c,d),(b,c,a,d),(c,b,a,d),(a,c,b,d),(a,b,d),(b,a,d),(b,d),(a,d),(d,)][trial//2%10]
    left=set(P);Q=[]
    while left:
        active=set();batch=[];current=0
        while left and len(active)<8:
            w.charge('list',len(left))
            j=max((j for j in left if len(active)+len(L[j])<=8 and mass[j]+current<=limit and not files[j]&active and not P[j]&left),key=priority.get,default=None)
            if j is None:break
            current+=mass[j];active.update(files[j]);left.remove(j)
            for e in L[j]:batch.extend(jobs[e])
        if len(active)<7:return
        Q.append(batch)
    if len(Q)==21:return Q[::-1]if trial%2 else Q
if __name__=='__main__':
    D,path,B,C,F,cores=load310(sys.argv[1])
    w=Work()
    V=options310(path,C,F,cores,w)
    anchor=(104,1)
    lower=[]
    for u in V:
        n=counts(path,u,131)
        Z,r=domain(path,C,n,8,w)
        a,g=necessary(path,B,C,n,Z,w)
        options=companions(a,g,anchor,8,w)
        print("lower",len(options),options[:4])
        lower.append(options[0][0])
    Q=json.loads((Path(__file__).parent.parent/'split314'/'steps0.json').read_bytes())
    n,A=assigned(path,Q)
    size,_=necessary(path,B,C,n,A,w)
    G,J=sufficient(path,C,Q,A,w)
    opts=companions(size,G,anchor,8,w)
    print('fixed',len(opts),opts[:4],flush=True)
    rng=Random(315)
    best=None
    for j in range(300):
        i=(j//20)%min(5,len(opts))
        cost,tie=opts[i]
        limit=max(cost,[0,450000,490000][j//100])
        plan=packing(G,size,J,tie,rng,j,limit,w)
        if not plan:continue
        verify(path,C,plan,w)
        assert assigned(path,plan)==(n,A)
        peak=max(sum(size[e] for e in {(path[v],A[v][0])for v in row})for row in plan)
        if best is None or peak<best[0]:
            best=peak,plan
            print("improve",j,limit,peak)
        if peak==opts[0][0]:break
    print("done",min(lower),w)
    if best:
        R,_=generate(D,path,B,C,best[1])
        data=(json.dumps(R,sort_keys=True,separators=(',',':'))+'\n').encode()
        print('route',len(data),sha256(data).hexdigest())
        (Path(sys.argv[2])/'route.json').write_bytes(data)
        (Path(sys.argv[2])/'steps.json').write_text(json.dumps(best[1]))
        verify311(D,R)
