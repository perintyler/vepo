from blocks import *
from functools import cache

def plan(tag):
    if tag in tags:
        return json.loads(Path(__import__('migration').__file__).with_name('migration_plans.json').read_bytes())[tag]['plan']
    return json.loads((base/'peel119'/(tag+'plan.json')).read_bytes())

def relations(f,C,b,pairs,L,w):
    X=C^b
    used={i for i,(a,n) in enumerate(zip(f.a,f.b)) if a&X and n&b}
    charge(w,len(f.a))
    assert len(used)+len(pairs)>=L
    if len(used)>L:return
    links={u:u for u in bits(f.U)}
    def imply(a,n):
        charge(w,a.bit_count())
        for u in bits(a):links[u]|=n
    for i,j in pairs:
        assert i!=j and i not in used and j not in used and f.a[i]&X and f.b[j]&b
        free=f.b[i]&f.a[j]&~C
        assert free
        z=free&-free
        imply(z,f.b[i])
        imply(f.a[j],z)
        used.update([i,j])
    if len(used)-len(pairs)>L:return
    for i,(a,n) in enumerate(zip(f.a,f.b)):
        if i not in used:imply(a,n)
    charge(w,2*f.n*f.n)
    for u in links:
        for v in links:
            if links[v]&u:links[v]|=links[u]
    back={u:sum(v for v in links if links[v]&u) for u in links}
    forced=union(links[j] for j in bits(X))
    avoid=back[b]
    if forced&avoid:return
    return forced,avoid,links,back

def counts(f,rel,w):
    forced,avoid,links,back=rel
    @cache
    def dp(R):
        w['states']+=1
        assert w['states']<=1000000
        if not R:return (1,)
        pivot=max(bits(R),key=lambda j:((R&(links[j]|back[j])).bit_count(),-j))
        selected=R&links[pivot]
        out=[0]*(R.bit_count()+1)
        for i,v in enumerate(dp(R&~selected),selected.bit_count()):out[i]+=v
        for i,v in enumerate(dp(R&~back[pivot])):out[i]+=v
        return tuple(out)
    return (0,)*forced.bit_count()+dp(f.U&~(forced|avoid))

def boundary(f,p,L,w):
    C=p['core']
    for b in bits(C):
        rel=relations(f,C,b,p['pairs'].get(str(b.bit_length()),[]),L,w)
        if rel:
            yield b,rel,counts(f,rel,w)

if __name__=='__main__':
    for tag in cases:
        f,path,L=get(tag)
        p=plan(tag)
        w=Counter()
        rows=[]
        for b,rel,c in boundary(f,p,L,w):
            lo,avoid,*_=rel
            assert f.cost(lo)==f.cost(f.U^avoid)==L
            rows.append((b.bit_length(),lo.bit_count(),f.n-avoid.bit_count(),sum(c)))
        print(tag,rows,'total',sum(q[3] for q in rows),w)
