from lazy302 import *
from prefix308 import Index308,chain,root,src,lines
from visit_route import targets,replay
def emit(g,pre,post,w):
    for guard in product(*pre):
        for goals in post:
            w.charge("emit",1,200000)
            if 0 in goals:continue
            row=set(goals)|{-x for x in (g,*guard)if x}
            if any(-x in row for x in row):continue
            yield tuple(sorted(row))
def compile309(D,B,w):
    P=sorted(set().union(*D))
    f=Index308(D,w)
    edges=defaultdict(set)
    guards=defaultdict(set)
    for i,p in enumerate(P):
        if not src(p):continue
        for g,b in B[i]:
            w.charge("read309",len(b))
            for opt in targets(p,b):
                q,=[q for q in opt if q in P]
                assert f.par[q][0]==p
                edges[q].add(g)
            for ln in lines(b):
                for k in chain(p,ln,f.tab):
                    guards[p,ln,*k].add(g)
    assert set(guards)==f.keep
    def ancestors(p):
        while not root(p):
            assert edges[p]
            yield sorted(edges[p])
            p=f.par[p][0]
    rows=defaultdict(set)
    for k,G in guards.items():
        p,_,q,*_=k
        for g in G:
            for c in emit(g,list(ancestors(p)),list(ancestors(q)),w):
                assert c and min(c)<0<max(c)
                rows[c].add(k)
    print('prefix',Counter(map(len,edges.values())),Counter(map(len,rows)),w)
    return rows,f
def validate(D,path,C,rows,f):
    Q=json.loads((Path(__file__).parent.parent/'lazy302'/'steps.json').read_bytes())
    verify(path,C,Q,Work())
    X=[]
    replay(*D,json.loads(Path("research/possibility/visits.json").read_bytes()),Work(),X.append)
    active=set()
    for S,batch in zip(X,[[]]+Q,strict=True):
        active.update(batch)
        bad=set()
        for c,K in rows.items():
            if not any((abs(x)in active)==(x>0)for x in c):bad.update(K)
        assert bad==f.observe(S)
    print('verified',len(X))
def lower309(path,C,w):
    H=propagate(path,C,w)
    w.charge("stored",sum(map(len,H.values())),200000)
    f=Ports(path,H,C,w)
    print('forced',f.base,'all',f.eval(f.V),'old',f.eval(f.V^cohort()),flush=True)
    u,cores=master(f,f.base,w)
    check297_at=[direct(path,H,C,c,w)for c in cores]
    assert min(check297_at)>f.base
    print('lower',u.bit_count(),list(labels(u)),len(cores),w,flush=True)
    return f,u,cores
if __name__=='__main__':
    D,path,B,L,C=build(sys.argv[1],Work())
    rows,f=compile309(D,B,Work())
    validate(D,path,C,rows,f)
    R=sorted(set(C)|set(rows))
    print("relation",len(C),len(R))
    F,u,cores=lower309(path,R,Work())
    for v in [F.V,u]:
        w=Work()
        try:
            Q,k=lift(path,R,v,w)
            print('schedule',k,len(Q),sha256(json.dumps(Q).encode()).hexdigest())
        except OverflowError as e:print('limited',e,w)
