from single187 import *
def explicit_edges(g,a):
    z=Single(g,a)
    A=[z.classify(i) for i in a.pred]
    counts=Counter()
    trials=0
    for i,b in enumerate(a.pred):
        w=a.universe&~(b|a.pred[b]|a.succ[b])
        s=w
        edge={}
        any_r=0
        all_r=g.q
        while True:
            x=s|b|a.pred[b]
            if not any(a.pred[u]&~x for u in bits(x)):
                env=dict(enumerate(vector(x,len(g.dims))))
                r=g.bounds(g.events.get((i,0,1),0),env,True)&g.q
                if len(a.ids)<=8:
                    actual=0
                    for j in g.roots:
                        left=observe182(g,vector(x,len(g.dims)),j)[1]
                        right=observe182(g,vector(x^b,len(g.dims)),j)[1]
                        if left!=right:actual|=j
                    assert r==actual
                edge[x]=r
                any_r|=r
                all_r&=r
                trials+=1
            if not s:break
            s=(s-1)&w
        assert A[i][:2]==(any_r,all_r)
        changing=0
        for x,r in edge.items():
            for j in bits(w):
                if x^j in edge:changing|=r^edge[x^j]
        assert changing==any_r^all_r
    return trials
def tiny():
    rng=Random(18701)
    cases=0
    for _ in range(128):
        n=rng.randint(1,8)
        a=Groups(list(range(n)),[(-i,j) for i in range(1,n+1) for j in range(1,i) if rng.random()<0.18])
        dims=(2,)*n+(1,)
        nodes=list(bits((1<<rng.randrange(2,10))-1))
        rows={j:{p:tuple((rng.randrange(2),sum(b for b in nodes if rng.random()<0.16)) for _ in range(d)) for p,d in enumerate(dims) if rng.random()<0.31} for j in nodes}
        g=Graph(dims,(0,)*len(dims),rows,rng.sample(nodes,rng.randint(1,len(nodes))),Work())
        cases+=explicit_edges(g,a)
    print("tiny",cases,flush=True)
if __name__=='__main__':
    tiny()
    for t,f in cases(sys.argv[1:]):
        if t in ('174','198','222'):
            w=Work()
            try:print(t,explicit_edges(*binary(f,w)),dict(w),flush=True)
            except OverflowError as er:print('abstain',t,er,dict(w),flush=True)
