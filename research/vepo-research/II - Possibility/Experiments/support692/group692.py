from support692 import *
def essential():
    return {6000+int(l.split()[1]) for l in Path(__file__).with_name('main.log').read_text().splitlines() if l.startswith('pair ')}
def missing(a,H,V,M,w):
    O=observation(a)
    C=sorted((a.B|O)|{tuple(map(side,q)) for q in H|{r for r in O if scope(r)&M}})
    tests=sorted(V)
    flags=refuted(C,[tuple(-i for i in q) for q in tests],w)
    bad=[q for q,ok in zip(tests,flags) if not ok]
    print('remaining',len(M),len(bad),bad[:4],dict(w))
    return bad
def run():
    a,H,out=region()
    least,keep=trim(a,H,Work())
    lists=compile_all(a,H,keep)
    V=check(a,H,keep,lists)
    S={abs(t) for r in V for t in r}
    M=essential()
    w=Work()
    bad=missing(a,H,V,M,w)
    for _ in range(6):
        if not bad:break
        hint={abs(t) for r in bad for t in r}-M
        M|=hint
        if not hint:break
        bad=missing(a,H,V,M,w)
    missing(a,H,V,S,w)
    return a,H,V,M
if __name__=='__main__':run()
