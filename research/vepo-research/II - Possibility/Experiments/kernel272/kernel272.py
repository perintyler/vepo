from uniform271 import *
def observe(args):
    root=Path(__file__).parent.parent
    hist=(root/'midpoint174'/'history.txt').read_text().splitlines()
    data={};groups=[]
    for a,folder in zip(['transfer139','midpoint174','history118'],args,strict=True):
        ix=json.loads((root/a/'sources.json').read_bytes())
        groups.append(set(ix))
        for ref in ix:data[ref]=fetch(ix,folder,ref)
    tables=reader(list(dict.fromkeys(v for r in sorted(data)for v in data[r].values()if v)))
    for label,G in zip('ABCD',[*groups[:2],groups[0]|groups[1],groups[2]]):
        refs=sorted(G,key=hist.index,reverse=True)
        w=Work()
        donors=[data[r]for r in refs]
        raw=scan_once(donors,w)
        paths=sorted(set().union(*donors))
        level=audit(raw,paths,tables,w)
        D,d,u=raw
        print('cohort',label,w)
        for cut in [3,0,-1]:yield label,cut,(D,d,{k:m for k,m in u.items()if level.get(k,-1)>=cut}),paths,Work()

def reduced(Q,Z):
    return {ij:{(a,b):m for (a,b),m in T.items()if Q[ij[0]]>>a&1 and Q[ij[1]]>>b&1}for ij,T in Z.items()}
def image(x,L):
    r=list(x)
    for i,a,b in L:
        if r[i]==a:r[i]=b
    return tuple(r)
def incidence(T):
    groups=defaultdict(int)
    p=defaultdict(list)
    for c,m in enumerate(m for z in T.values()for m in z.values()):
        for h in indices(m):groups[h]|=1<<c
    for h,signature in groups.items():p[signature].append(h)
    return list(p.values())
def query(S,Z,m,X,w):
    V=[x for x in product(*(list(indices(q))for q in S))if active(x,Z,m)]
    idx=[V.index(x)for x in X]
    varying=list(residual(S))
    P=list(range(len(V)))
    G=defaultdict(list)
    for i,j in combinations(P,2):
        w.charge('distance',len(varying))
        G[sum(V[i][h]!=V[j][h]for h in varying)].append((i,j))
    def root(a):
        while P[a]!=a:
            P[a]=P[P[a]];a=P[a]
        return a
    R={}
    for k in [0]+sorted(G):
        for a,b in G[k]:P[root(a)]=root(b)
        for i,j in combinations(range(len(X)),2):
            if root(idx[i])==root(idx[j]):R.setdefault((i,j),k)
    assert len(set(map(root,range(len(V)))))==1
    return len(V),R
if __name__=='__main__':
    for label,cut,raw,paths,w in observe(sys.argv[1:]):
        S,A,Z,keys,defs=explain(raw,w)
        hi=(1<<len(keys))-1
        Q,L=contract(S,Z,0,hi,w)
        T=reduced(Q,Z)
        n=prod(m.bit_count()for m in Q)
        H=incidence(T)
        print('model',label,cut,len(keys),len(L),residual(Q),n,'live',sum(map(len,H)),len(H))
        if n<=1024:
            X=[tuple(v.index(v[j])for v in raw[0])for j in range(len(raw[0][0]))]
            a,R=query(Q,T,hi,[image(x,L)for x in X],w)
            print('full',a,dict(sorted(Counter(max(int(X[i]!=X[j]),v)for (i,j),v in R.items()).items())))
        print('work',w,flush=True)
