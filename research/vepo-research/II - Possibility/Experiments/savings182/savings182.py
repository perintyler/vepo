from boundary181 import *
def observe182(g,x,Q):
    domains=[tuple(range(d)) for d in g.dims]
    todo=Q
    seen=cells=asks=reads=0
    records={}
    while todo:
        j=todo&-todo
        seen|=j
        todo^=j
        g.w.charge('table',len(g.rows[j])+1)
        records[j]={}
        for p,opts in sorted(g.rows[j].items()):
            candidates=domains[p]
            value=opts[candidates[0]]
            reads+=1
            cells+=int(any(a!=opts[0] for a in opts[1:]))
            if any(opts[i]!=value for i in candidates[1:]):
                asks+=1
                value=opts[x[p]]
                domains[p]=tuple(i for i in candidates if opts[i]==value)
            records[j][p]=value
            todo|=value[1]&~seen
    files=sum(len(d)<n for d,n in zip(domains,g.dims))
    assert files<=asks<=cells and asks<=2*files
    return tuple(domains),records,(len(records),reads,cells,asks,files)
def direct(g,x):
    todo=g.q
    seen=0
    out={}
    while todo:
        j=todo&-todo
        g.w.charge('completion',len(g.rows[j])+1)
        seen|=j
        out[j]={p:v[x[p]] for p,v in g.rows[j].items()}
        todo=(todo|union(z for b,z in out[j].values()))&~seen
    return out
def check(g,x,q):
    D,F,a=observe182(g,x,g.q)
    S,T,b=observe182(g,x,q)
    assert S==D and a[-1]==b[-1] and all(F[j]==r for j,r in T.items())
    y=tuple(s[0] for s in S)
    assert direct(g,y)==F==direct(g,x)
    return a,b,x!=y
def control(n):
    # many files where a distinguishes three variants, b and c form a binary code
    def values(*x):return tuple((i,0) for i in x)
    rows={1:{p:values(0,1,2) for p in range(n)},2:{p:values(0,0,1) for p in range(n)},4:{p:values(0,1,0) for p in range(n)}}
    rows[2][n]=rows[4][n+1]=values(0,1)
    g=Boundary((3,)*n+(2,2),(0,)*(n+2),rows,[1,2,4],Work())
    g.build()
    assert hit(g.keep,g.w)==(2,1,6)
    a,b,_=check(g,g.target,6)
    assert a[3]==n+2 and b[3]==2*n+2
    print('control',n,a,b)
def tiny():
    rng=Random(18201)
    count=0
    for i in range(128):
        dims=tuple(rng.choices([2,3],k=rng.randint(1,3)))
        n=rng.randrange(2,9)
        nodes=list(bits((1<<n)-1))
        rows={j:{p:tuple((rng.randrange(2),sum(b for b in nodes if rng.random()<0.08)) for _ in range(d)) for p,d in enumerate(dims) if rng.random()<0.5} for j in nodes}
        g=Boundary(dims,(0,)*len(dims),rows,rng.sample(nodes,rng.randint(1,n)),Work())
        g.build()
        q=hit(g.keep,g.w)[2]
        for x in product(*map(range,dims)):
            check(g,x,q)
            count+=1
    print('tiny',count)
def run(args):
    data={}
    for line in (Path(__file__).parent.parent/'boundary181'/'first.log').read_text().splitlines():
        if line.startswith("kernel"):
            _,t,row=line.split()
            data[t]=json.loads(row)
    rng=Random(18202)
    for t,refs,f in chain(triples(args[0:2]),triples174(args[2:])):
        w=Work()
        g=Graph(*model(f),w)
        roots,R,_,_=data[t]
        assert roots==g.roots
        v,c,q=hit(R,w)
        A=[g.target]+[tuple(rng.randrange(d) for d in g.dims) for _ in range(12)]
        result=[check(g,x,q) for x in A]
        full,selected,other=zip(*result)
        def totals(a):return list(map(sum,zip(*a)))
        print(t,len(roots),v,totals(full),totals(selected),sum(other),sum(a[3]<b[3] for a,b in zip(full,selected)),w['table'],w['completion'],flush=True)
if __name__=='__main__':
    control(1)
    control(16)
    tiny()
    run(sys.argv[1:])
