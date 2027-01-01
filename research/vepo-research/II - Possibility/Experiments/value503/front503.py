from pairs502 import *
from spelling_cost import subsets
from fractions import Fraction
from operator import add

def fiber(pairs,stable,x):
    fixed,clauses=providers(pairs,stable)
    visible=active=0
    for a,b in clauses.values():
        active|=a|b
        if (a|b).bit_count()==1:visible|=a|b
    hidden=active^visible
    assert hidden.bit_count()<=10
    d=assemble(pairs,stable,x)
    rows=[y for y in subsets(hidden) if assemble(pairs,stable,x^y)==d]
    free=sum(b for b in bits(hidden) if b in rows)
    assert set(subsets(free))==set(rows)
    return d,x&active&~free,free|(((1<<len(pairs))-1)^active)

def plus(a,b):return tuple(map(add,a,b))
def twice(a):return a[0]+sum(a)
def beats(a,b):
    dif=a[0]-b[0]
    if dif>0:return False
    for i in range(1,len(a)):
        if a[i]>b[i]:
            dif+=a[i]-b[i]
            if dif>0:return False
    return True
def prune(pool,w):
    out=[]
    for a in sorted(set(pool),key=lambda a:(twice(a),a)):
        w.charge('compare',len(out))
        if not any(beats(b,a) for b in out):out.append(a)
    w['peak']=max(w['peak'],len(out))
    return out

def product(A,B,w):
    w.charge('vectors',len(A)*len(B),2000000)
    pool=[plus(a,b) for a in A for b in B]
    if min(len(A),len(B))==1:return pool
    return prune(pool,w)

def front(t,g,d,v,x,free,w):
    zero=(0,)*(1+free.bit_count())
    if not d:return [zero]
    assert not x&free
    pos={t.index[s]:(sum(c for i,c in v[s].items() if not i or x&i),*(v[s].get(i,0) for i in bits(free))) for s in t.profile}
    @cache
    def weight(r):
        ans=zero
        w.charge('mass',r.bit_count())
        for b in bits(r):ans=plus(ans,pos[b])
        return ans
    @cache
    def visit(state):
        w.charge('visits',1,400000)
        if state is None:
            rows=weight(t.sample)
            initial=plus(rows,tuple((t.n-1)*a for a in weight(t.sample&d)))
            opts=[(j,tuple((d&p,t.sample&p&~d) for p in col.values() if d&p and t.sample&p&~d)) for j,col in enumerate(t.columns)]
        else:
            initial=weight(state[1])
            opts=g[state]
        pool=[]
        for j,ch in opts:
            terms=[visit(q) for q in ch]
            cur=[initial]
            for B in sorted(terms,key=len):cur=product(cur,B,w)
            pool.extend(cur)
        return prune(pool,w)
    ans=visit(None)
    visit.cache_clear()
    return ans

def diffset(F):
    return [i for i in range(1,len(F[0])) if any(f[i]!=F[0][i] for f in F)]
def stats(F,w):
    cols=diffset(F)
    w.charge('rows',1<<len(cols),2000000)
    first=min(F,key=twice)
    diffs=[(f[0]-first[0],tuple(f[i]-first[i] for i in cols)) for f in F]
    w.charge('checks',len(F)<<len(cols))
    hist=Counter()
    for x in range(1<<len(cols)):
        loss=-min(c+sum(v for i,v in enumerate(row) if x>>i&1) for c,row in diffs)
        hist[loss]+=1
    return Fraction(twice(first),2),Fraction(sum(k*v for k,v in hist.items()),1<<len(cols)),max(hist)
def run():
    pairs,stable,v=recover()
    cases=[fiber(pairs,stable,x) for x in (0,(1<<len(pairs))-1)]
    print('dimensions',[(len(d),f.bit_count()) for d,x,f in cases])
    w,u,a=Work(),Work(),Work()
    total=[[0,0,0] for case in cases]
    for t,m in models(pairs,stable,v,w):
        g=graph(t,m,w)
        for k,(keys,x,free) in enumerate(cases):
            d=t.encode({s for s in keys if len(s)==t.n})
            F=front(t,g,d,v,x,free,u)
            if len(F)>1:print('front',t.n,k,len(F),len(diffset(F)))
            common,gap,peak=stats(F,u)
            if gap:print('gap',t.n,k,gap,peak)
            for i,z in enumerate([common,gap,peak]):total[k][i]+=z
            p=profile(t,v,x)
            q=profile(t,v,x|free)
            small={s for s in keys if len(s)==t.n}
            assert min(f[0] for f in F)==direct(small,t.n,p,a)
            assert min(sum(f) for f in F)==direct(small,t.n,q,a)
            assert common*2==direct(small,t.n,Counter(p)+Counter(q),a)
    print('totals',total)
    print('work',dict(w),dict(u),dict(a))
if __name__=='__main__':run()
