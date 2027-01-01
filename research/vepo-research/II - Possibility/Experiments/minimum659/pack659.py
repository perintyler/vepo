from unique659 import *
def fixed(p):
    return {tuple(r) for j,r,*_ in [json.loads(l[8:]) for l in Path(__file__).with_name('unique.log').read_text().splitlines() if l.startswith('private ')] if p==tuple(j)}

def residual(p,V,B,T,D,records):
    w=Work()
    A=fixed(p)
    full=Projection(V,sorted(B|T),D)
    tiny=Projection(V,sorted(B|A),D)
    lost=list(missed(tiny,full,w))
    print('mandatory',p,len(A),len(lost),dict(tiny.work))
    Q={q for choices in records.values() for q,R in choices if R-A}
    def wrong(H,tests):
        rows=sorted(B|H)
        flags=refuted(rows,[tuple(t for j in q for t in D[j]) for q in tests],w)
        return [q for q,b in zip(tests,flags,strict=True) if not b]
    pool=sorted(Q|set(lost))
    uncovered=wrong(A,pool)
    pool=sorted(set(uncovered)-set(wrong(set(records),uncovered)))
    print('missing',len(uncovered),len(pool))
    for seq in [sorted(records.keys()-A)]:
        kept=set(records)
        for r in seq:
            if not wrong(kept-{r},pool):kept.remove(r)
        proj=Projection(V,sorted(B|kept),D)
        missing=list(missed(proj,full,w))
        assert not missing
        return kept,pool

def pack(p,V,B,T,D,records):
    kept,pool=residual(p,V,B,T,D,records)
    A=fixed(p)
    w=Work()
    h=Work()
    forbidden=set()
    print('candidate',json.dumps([p,sorted(kept)]))
    for r in sorted(kept-A):
        queries=[q for q in pool if not refuted(sorted(B|kept-{r}),[tuple(t for i in q for t in D[i])],w)[0]]
        for q in sorted(queries,key=lambda z:(len(z),z)):
            pins={t for i in q for t in D[i]}-{TRUE}
            rows=B|T-{r}
            while True:
                alt=explain(sorted(rows),pins,w)
                if alt is None:break
                free=alt-(B|kept|forbidden)
                if not free:break
                rows-=free
            if alt is not None:continue
            x=model(V,sorted(rows),tuple(-t for t in pins),[],h)
            if x is None:continue
            assert set(q)<=labels(x,D) and valid(x,B)
            failed={s for s in T if not valid(x,[s])}
            assert failed&kept=={r} and not failed&forbidden
            assert refuted(sorted(B|kept),[tuple(pins)],w)[0]
            forbidden.update(failed)
            print("block",json.dumps([p,r,q,sorted(failed),hex(sum(1<<i for i in V if x[i]))]))
            break
        else:print('open',p,r,len(queries))
    print('charges',p,len(forbidden),dict(w),dict(h))
if __name__=='__main__':
    for args in instances():pack(*args)
