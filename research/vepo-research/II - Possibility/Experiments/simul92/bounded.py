from pat import *
budget=7900000
def direct(x,r,g,m):
    global budget
    reached={r}
    q=[r]
    mask=0
    while q:
        u=q.pop()
        mask|=m[u]
        budget-=len(g[u])
        if budget<0:raise OverflowError
        for v,t in g[u]:
            if v not in reached and (not t or bool(x>>(abs(t)-1)&1)==(t>0)):
                reached.add(v)
                q.append(v)
    return mask
from functools import lru_cache
def joint(d):
    @lru_cache(None)
    def exists(u,f):
        if u<=1:return u
        i,l,h=d.node[u]
        a,b=exists(l,f),exists(h,f)
        return d.op(a,b,True) if f>>(i-1)&1 else d.mk(i,a,b)
    @lru_cache(None)
    def masks(v):
        if masks.cache_info().misses>100000:raise OverflowError
        if all(x<=1 for x in v):return {sum(x<<i for i,x in enumerate(v)):0}
        j=min(d.node[x][0] for x in v)
        out={}
        for p in [0,1]:
            w=tuple(d.node[x][p+1] if d.node[x][0]==j else x for x in v)
            for s,z in masks(w).items():out.setdefault(s,z|(p<<(j-1)))
        return out
    def collect(row,f):
        keys=sorted(row)
        v=tuple(exists(row[k],f) for k in keys)
        return {sum(k for i,k in enumerate(keys) if s>>i&1):z for s,z in masks(v).items()}
    return collect,masks
def test(folder):
    tag='021'
    g,rows,n=inputs(base/'moment88',tag)
    r=1384
    assert rows[r][0]=='main'
    d=Relative(n)
    m=[t[1] for t in rows]
    a=d.reach(r,g,m)
    E=d.relative(r,g,m,a)
    size,H,old,F,_=json.loads((base/'relative91/021main.json').read_bytes())
    assert E==old
    collect,dp=joint(d)
    dist=Counter()
    groups=set()
    witnesses=[]
    for i,(e,f) in enumerate(zip(E,F)):
        if e.bit_count()<=f.bit_count():
            if e:groups.add((e,f))
            continue
        row=d.pattern[i]
        raw=collect(row,0)
        guarded=collect(row,f)
        b=max(raw,key=int.bit_count)
        z=raw[b]
        assert direct(z,i,g,m)&~direct(z,r,g,m)==b
        for mask,x in guarded.items():
            union=0
            for k in [0,*bits(f),f]:
                y=(x&~f)|k
                union|=sum(j for j,v in row.items() if d.value(y,[v]))
            assert mask==union
            if mask:groups.add((mask,f))
        c=max(guarded,key=int.bit_count)
        dist[e.bit_count(),b.bit_count(),c.bit_count()]+=1
        witnesses.append([i,b,z,c,guarded[c]])
    print('direct visits',7900000-budget,file=sys.stderr)
    print(dist)
    print(dp.cache_info(),d.stats(),len(groups))
    print('examples',sorted(witnesses,key=lambda t:-t[1].bit_count())[:3])
    linear=design(H,groups,Counter())
    print('linear',linear is not None)
    (folder/'pred.json').write_text(json.dumps([n,d.node,d.pattern,a,witnesses,sorted(groups),linear]))
if __name__=='__main__':test(Path(sys.argv[1]))
