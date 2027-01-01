from inspect709 import *
def record(filename):
    tset,s=json.loads(next(l[5:] for l in Path(__file__).with_name(filename+'.log').read_text().splitlines() if l.startswith('cert ')))
    y,B,F,D,K=get()[:5]
    x={i:i in tset for i in y}
    assert valid(x,B)
    return x,B,F,D,K,s
def test(x,B,F,D,K,s):
    w=Work()
    sw={abs(t):abs(a) for a,b,r in s for t in (a,b)}
    assert len(sw)==2*len(s)
    assert all(tuple(r) in F and not valid(x,[r]) and a in r and b in r for a,b,r in s)
    y=toggle(x,{abs(a) for a,b,r in s})
    universal(y,sw,F,w)
    assert not any(scope(q)&sw.keys() for q in D.values())
    obs={j:q for j,(p,q,n) in enumerate(K)}
    old=labels(x,obs)
    calls=signed(D,labels(x,D))
    fixed={}
    variable=defaultdict(dict)
    for j,q in obs.items():
        v=term(y,sw,q)
        if v:
            if len(v)==1:variable[abs(next(iter(v)))][j]=q
        elif (v is None)==(j not in old):fixed[j]=q
    certified=[]
    for a,b,r in s:
        i=abs(a)
        local=variable[i]
        if simplify_units(sorted(F|calls|signed(fixed|local,old)),w) is None:certified.append(i)
        else:print('gap',a,b,r,local)
    print("certificate",len(s),len(certified),len(fixed),sum(map(len,variable.values())),dict(w))
    return certified
def exact(x,B,F,D,K,s):
    try:
        ix=Solver(x,B,F,D,K)
        print("solver",dict(ix.work))
        z=Map(range(len(K)))
        a=z.compile(ix.root)
        n=z.sizes[a[0]]
        print("symbol",n,z.live(a),a[1],dict(z.w))
        for t in [0,n//2,n-1]:
            m,f=z.select(a,t)
            assert z.rank(a,m)==(t,f)
            print("rank",t,f,m.bit_count())
        return n
    except OverflowError as e:print('unknown',str(e))
if __name__=='__main__':
    args=record("fast")
    ids=test(*args)
    n=exact(*args)
    assert n is None or n>=1<<len(ids)
