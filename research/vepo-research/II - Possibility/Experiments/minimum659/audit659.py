from mixed659 import *
from random import Random
def tiny():
    D={0:(1,2)}
    B=set()
    T={(-1,),(-2,)}
    V={1,2}
    P=Projection(V,sorted(T),D)
    w=Work()
    tests=conditions(P,*joint(V,[],D,sorted(T),w),w)
    assert {frozenset(set(t)) for t in T}=={frozenset(next(iter(z))) for row in tests for z in row}
    rng=Random(659)
    total=0
    for _ in range(240):
        V=set(range(1,6))
        def row():return tuple(i*rng.choice([-1,1]) for i in rng.sample(sorted(V),2))
        D={i:row() for i in range(4)}
        B={row() for _ in range(2)}
        T={row() for _ in range(4)}-B
        universe=[dict(enumerate(bits0,1)) for bits0 in product([False,True],repeat=5)]
        def maxima(G):
            q=[labels(x,D) for x in universe if valid(x,G)]
            return {frozenset(s) for s in q if not any(s<t for t in q)}
        full=maxima(B|T)
        if not full:continue
        try:
            P=Projection(V,sorted(B|T),D)
            tests=conditions(P,*joint(V,sorted(B),D,sorted(T),w),w)
        except ValueError:
            raise
        for indicators in product([False,True],repeat=len(T)):
            selected={r for r,b in zip(sorted(T),indicators) if b}
            actual=all(any(z<=selected for z in terms) for terms in tests)
            assert actual==(maxima(B|selected)==full)
            total+=1
    print('toy',total,dict(w))
def audit(p,V,B,T,D,records):
    work=Work()
    certified=set()
    for name,kind in [('unique','private'),('pack','block')]:
        log=Path(__file__).with_name(name+'.log').read_text()
        for row in log.splitlines():
            if not row.startswith(kind+' '):continue
            key,r,q,*extra=json.loads(row[len(kind)+1:])
            if tuple(key)!=p:continue
            x={i:bool((int(extra[-1],16)>>i)&1) for i in V}
            cut={s for s in T if not valid(x,[s])}
            expected={tuple(r)} if kind=='private' else set(map(tuple,extra[0]))
            assert cut and cut==expected and not certified&cut
            assert valid(x,B) and set(q)<=labels(x,D)
            assert refuted(sorted(B|T),[tuple(t for j in q for t in D[j])],work)[0]
            certified.update(cut)
    groups=blocks(p)
    base=fixed(p)
    assert set().union(*groups)|base==certified
    full=Projection(V,sorted(B|T),D)
    tests=conditions(full,*joint(V,B|base,D,sorted(certified-base),work),work)
    allowed=[]
    for g in groups:
        U=certified-set(g)
        allowed.append([r for r in g if all(any(z<=U|{r} for z in terms) for terms in tests)])
    # A local proof term supported by all combinations is sufficient.
    certain=base|{g[0] for g in allowed if len(g)==1}
    for terms in tests:
        relevant=set().union(*terms)
        dimensions=[g for g in allowed if len(g)>1 and relevant.intersection(g)]
        for combo in product(*dimensions):
            work.charge('products',1,1000000)
            assert any(z<=certain|set(combo) for z in terms)
    print("rectangle",p,len(base)+len(groups),len(certain),list(map(len,allowed)),prod(map(len,allowed)),dict(work))
    print('family',json.dumps([p,sorted(base),allowed]))
if __name__=='__main__':
    tiny()
    for args in instances():audit(*args)
