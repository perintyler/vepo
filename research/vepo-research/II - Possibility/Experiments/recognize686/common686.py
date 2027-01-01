from masks686 import *
def implies(a,src,dst,w):
    l,_=simplify_units(sorted(src),w)
    r,_=simplify_units(sorted(dst),w)
    assert l<=r
    extra=r-l
    change=set(map(abs,extra))
    f,rows=simplify_units(sorted(src),w)
    f.add(TRUE)
    rows=set(map(frozenset,rows))
    def reduce(q):
        if f.intersection(q) or any(-i in q for i in q):return True
        if frozenset(i for i in q if -i not in f) in rows:return True
        return simplify_units(sorted(src|{(-i,) for i in q}),w) is None
    def write(q):
        if extra.intersection(q):return (TRUE,)
        return tuple(i for i in q if -i not in extra)
    obligations={write(q) for q in dst}
    for q in a.obs.values():
        for t in q:
            if abs(t) in change:
                forward=tuple(-i for i in q)+(t if t in extra else -TRUE,)
                backward=write(tuple(-i for i in q))+(t,)
                obligations.update([forward,backward])
    bad=[q for q in sorted(obligations) if not reduce(q)]
    print('map',len(src),len(dst),len(extra),len(obligations),len(bad),bad[:6],dict(w))
    return bad
if __name__=='__main__':
    a,S,out=active()
    whole=set().union(*(q for [(m,q)] in out.values()))
    for t,[(m,q)] in sorted(out.items()):
        print('source',t[0])
        implies(a,q,whole,Work())
