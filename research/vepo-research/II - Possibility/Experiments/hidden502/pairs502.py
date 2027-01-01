from circuit501 import *

def invisible(pairs,stable,masks):
    fixed,clauses=providers(pairs,stable)
    visible=0
    for a,b in clauses.values():
        if (a|b).bit_count()==1:visible|=a|b
    free=(1<<len(pairs))-1-visible
    flips=[]
    for x in masks:
        d=assemble(pairs,stable,x)
        flips.append(sum(b for b in bits(free) if assemble(pairs,stable,x^b)==d))
    return free,flips

def build(t,g,v,w):
    pos={t.index[s]:row for s,row in v.items() if s in t.profile}
    @cache
    def weight(r):
        z=Counter()
        w.charge('rows',r.bit_count())
        for b in bits(r):
            w.charge('coeff',len(pos[b]))
            z.update(pos[b])
        return {i:a for i,a in z.items() if a}
    @cache
    def roots(d):
        w.charge('root',sum(map(len,t.columns)))
        return [(j,tuple((d&p,t.sample&p&~d) for p in col.values() if d&p and t.sample&p&~d)) for j,col in enumerate(t.columns)]
    def solve(x,d,flips):
        @cache
        def rec(state):
            if state is None:
                opts=roots(d)
                mass={}
            else:
                opts=g[state]
                mass=weight(state[1])
            w.charge('eval',len(opts))
            base=sum(m for i,m in mass.items() if not i or x&i)
            children=[[rec(z) for z in ch] for j,ch in opts]
            scores=[sum(a for a,_ in ch) for ch in children]
            best=min(scores)
            avail=flips if state is None else (flips&sum(mass))
            for ch in children:
                for _,dif in ch:avail|=sum(dif)
            out={}
            w.charge('scan',avail.bit_count()*sum(len(ch)+1 for ch in children))
            for b in bits(avail):
                u=joint=float('inf')
                for cost,ch in zip(scores,children):
                    extra=cost-best+sum(dif.get(b,(0,0))[0] for _,dif in ch)
                    both=2*(cost-best)+sum(dif.get(b,(0,0))[1] for _,dif in ch)
                    u=min(u,extra)
                    joint=min(joint,both)
                delta=mass.get(b,0)*(-1 if x&b else 1)
                assert joint>=u
                if delta+u or delta+joint:out[b]=(delta+u,delta+joint)
            return base+best,out
        ans=rec(None)[1] if d else {}
        rec.cache_clear()
        return {b:j-u for b,(u,j) in ans.items() if j>u}
    return solve

def direct(d,n,c,w):
    if not d:return 0
    q=FileDictionary(n,d,set(),{s:a for s,a in c.items() if a},w)
    return q.mass+min(q.direct(q.old))

def compare(t,d,v,x,b,w):
    a=profile(t,v,x)
    z=profile(t,v,x^b)
    keys={s for s in t.words if d&t.index[s]}
    return tuple(direct(keys,t.n,c,w) for c in (a,z,Counter(a)+Counter(z)))

def run():
    pairs,stable,v=recover()
    rng=random.Random(502)
    masks=[0,(1<<len(pairs))-1]+[rng.getrandbits(len(pairs)) for _ in range(10)]
    free,flips=invisible(pairs,stable,masks)
    print('hidden',free.bit_count(),list(map(int.bit_count,flips)))
    gaps=Counter()
    witness={}
    w,u=Work(),Work()
    for t,m in models(pairs,stable,v,w):
        g=graph(t,m,w)
        solve=build(t,g,v,w)
        for k,(x,ff) in enumerate(zip(masks,flips)):
            d=t.encode({s for s in assemble(pairs,stable,x) if len(s)==t.n})
            losses=solve(x,d,ff)
            for b,gap in losses.items():
                gaps[k,b]+=gap
                if b not in witness:
                    a,z,j=compare(t,d,v,x,b,u)
                    assert j-a-z==gap
                    witness[b]=(k,t.n,a,z,j,gap)
            if ff and k in (0,1):
                b=ff&-ff
                a,z,j=compare(t,d,v,x,b,u)
                assert j-a-z==losses.get(b,0)
        del solve
    print('conflicts',len(gaps),sum(gaps.values()),max(gaps.values(),default=0))
    print('necessary',len(witness),'unresolved',[b.bit_length()-1 for b in bits(free) if b not in witness])
    for b,row in sorted(witness.items()):print(b.bit_length()-1,*row)
    print(dict(w),dict(u))
if __name__=='__main__':run()
