from double689 import *
def copyblock(a,out,C,f,w):
    k=2
    (c,d),[(m,_)]=max(out.items())
    assert 2199 in m and a.B<=a.F
    L=set().union(*(scope(q) for q in a.obs.values() if 2199 in scope(q)))-{2199}
    print('block',sorted(L),sorted(L&m))
    assert not m&L
    def u(i):return literal(i if abs(i) not in m else -i,4 if abs(i) in L else 5)
    def v(i):return literal(i,4 if abs(i) in L else 5)
    f=f|{TRUE}
    todo={}
    for old,fun,base,touch in [(True,u,a.B,L|m),(False,v,a.F,L)]:
        def add(tag,r):
            if f.intersection(r) or any(-i in r for i in r):return
            q=tuple(sorted({i for i in r if -i not in f}))
            todo[q]=(old,tag)
        for r in sorted(base):
            if scope(r)&touch:add(r,tuple(map(fun,r)))
        for j,r in a.obs.items():
            if not scope(r)&touch:continue
            b=key(j) if old or j not in d else -key(j)
            for i in r:add(j,(-b,fun(i)))
            add(j,(b,*(-fun(i) for i in r)))
    hits=refuted(sorted(C),[tuple(-t for t in q) for q in todo],w)
    missing=[(q,t) for (q,t),ok in zip(todo.items(),hits) if not ok]
    print('copy',len(todo),len(missing),missing[:10],dict(w))
    return missing
if __name__=='__main__':
    a,S,out=active()
    C,f,free=infer(a,out,Work(),1,False)
    w=Work()
    f=undo(a,out,C,w)
    assert all(k==2 for k,q,tag in probe(a,out,C,f,w))
    assert not copyblock(a,out,C,f,w)
