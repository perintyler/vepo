from cert709 import *
from core706 import ids
def measures(args):
    x,B,F,D,K,s=args
    y=toggle(x,{abs(a) for a,b,r in s})
    sw={abs(t):abs(a) for a,b,r in s for t in [a,b]}
    observed=defaultdict(list)
    for m,(p,q,n) in enumerate(K):
        g=scope(q)&sw.keys()
        if not g:continue
        assert len(g)==1
        i=next(iter(g))
        assert truth(x,{i},q)
        observed[i].append(m)
    print('readers',Counter(map(len,observed.values())))
    assert set(observed)==sw.keys() and all(len(g)==1 for g in observed.values())
    steps=[(observed[abs(a)][0],observed[abs(b)][0]) for a,b,r in s]
    paths=Counter(K[i][0] for row in steps for i in row)
    hist=Counter({(frozenset(),0):1})
    w=Work()
    lo=hi=0
    for row in steps:
        lo+=min(K[i][2] for i in row)
        hi+=max(K[i][2] for i in row)
        for i in row:paths[K[i][0]]-=1
        new=Counter()
        for (paid,n),cnt in hist.items():
            for i in row:
                w.charge('arcs',1)
                allp=paid|{K[i][0]}
                keep=frozenset(p for p in allp if paths[p])
                new[keep,n+len(allp-keep)]+=cnt
        hist=new
    assert sum(hist.values())==1<<len(s)
    print('files',len(paths),sorted((n,cnt) for (paid,n),cnt in hist.items()),lo,hi,dict(w))
    ix=Solver(x,B,F,D,K)
    m=Map(range(len(K)))
    z=m.compile(ix.root)
    print("symbol",m.sizes[z[0]],m.live(z),dict(m.w))
    assert m.sizes[z[0]]==1<<len(s) and z[1]==len(s)
    expected=(1,0)
    for left,right in steps:
        expected=m.op('mul',expected,m.op("min",m.singleton(1<<left,1),m.singleton(1<<right,1)))
    assert expected==z
    print("map equality",len(s),dict(m.w))
if __name__=='__main__':
    for name in ["fast","filtered"]:
        args=record(name)
        verified=test(*args)
        n=exact(*args)
        if len(verified)==len(args[-1]):measures(args)
