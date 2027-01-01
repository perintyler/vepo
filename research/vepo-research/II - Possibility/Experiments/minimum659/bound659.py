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
    for seq in [sorted(records.keys()-A),sorted(records.keys()-A,reverse=True)]:
        kept=set(records)
        for r in seq:
            if not wrong(kept-{r},pool):kept.remove(r)
        proj=Projection(V,sorted(B|kept),D)
        missing=list(missed(proj,full,w))
        print('first',p,len(kept),len(missing),sorted(kept-A),dict(w))
if __name__=='__main__':
    for args in instances():residual(*args)
