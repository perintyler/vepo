from part661 import *
from math import comb
from fractions import Fraction

def components(C):
    out=[]
    pending=set(C)
    while pending:
        rows={min(pending,key=sorted)}
        while True:
            U=set().union(*rows)
            add={r for r in pending if r&U}
            if rows==add:break
            rows=add
        pending-=rows
        yield sorted(U),rows
def book(C,T,w):
    free=sorted(T-set().union(*C))
    options=[]
    counts=Counter({0:1})
    thin=1
    inclusion=Counter({0:1})
    for U,rows in components(C):
        w.charge('states',2**len(U),200000)
        choices=[{r for j,r in enumerate(U) if b>>j&1} for b in range(2**len(U))]
        values=[s for s in choices if all(e&s for e in rows)]
        assert values
        smallest=min(map(len,values))
        mins=[s for s in values if len(s)==smallest]
        irr=[s for s in values if all(any(e&s=={r} for e in rows) for r in s)]
        thin*=sum(any(u<=s for u in mins) for s in values)
        for hist,items in [(counts,values),(inclusion,irr)]:
            h=Counter()
            for s in items:
                for k,v in hist.items():h[k+len(s)]+=v
            hist.clear()
            hist.update(h)
        options.append((set(U),values))
    def unrank(i):
        assert 0<=i<total
        s=set()
        for U,values in options:
            i,j=divmod(i,len(values))
            s.update(values[j])
        return s|{r for j,r in enumerate(free) if i>>j&1}
    def rank(s):
        assert s<=T
        i=sum(1<<j for j,r in enumerate(free) if r in s)
        for U,values in reversed(options):i=i*len(values)+values.index(s&U)
        return i
    total=sum(counts.values())<<len(free)
    assert total==prod(len(v) for _,v in options)<<len(free)
    return total,rank,unrank,counts,inclusion,len(free),thin,Counter(len(u) for u,v in options)
def verify(p,V,F,T,D,G,prior):
    B=F|G
    A,U=seed(p)
    path=Path(__file__).parent
    log=(path/'part.log').read_text().splitlines()
    R=next(json.loads(l[6:]) for l in log if l.startswith("cover ") and tuple(json.loads(l[6:])[0])==p)
    assert set(map(tuple,R[1]))==A
    C={frozenset(map(tuple,e)) for e in R[3]}|{frozenset([r]) for r in A}
    w=Work()
    assert C==minimize(C,w)
    checked=set()
    for f,key in [('part','witness'),('../minimum659/unique','private'),('../minimum659/pack','block'),('../unpinned660/extra','witness')]:
        for l in (path/(f+'.log')).read_text().splitlines():
            if not l.startswith(key+' '):continue
            d=json.loads(l[len(key)+1:])
            if tuple(d[0])!=p:continue
            q=d[2 if key!='witness' else 1]
            x={i:bool(int(d[4 if key=='block' else 3],16)>>i&1) for i in V}
            c=frozenset(r for r in T if not valid(x,[r]))
            if c not in C:continue
            assert valid(x,B) and set(q)<=labels(x,D)
            assert refuted(sorted(B|T),[tuple(t for j in q for t in D[j] if t!=TRUE)],w)[0]
            checked.add(c)
    assert C==checked
    total,rank,unrank,hist,irr,free,thin,sizes=book(C,T,w)
    print("profile",p,len(T),len(C),Counter(map(len,C)),len(T)-free,free,sizes)
    print("counts",p,sum(hist.values()),thin,Fraction(thin,sum(hist.values())),Fraction(sum(hist.values()),1<<(len(T)-free)),total)
    print("minimal",p,sorted(irr.items()),sum(irr.values()),sorted(hist.items()))
    assert (min(hist),hist[min(hist)])==((32,96) if p[1] else (28,640))
    for i in [0,total//2,total//3,total-1]:
        s=unrank(i)
        assert all(s&e for e in C) and rank(s)==i
        if i in [0,total//3]:
            test=Projection(V,sorted(B|s),D)
            full=Projection(V,sorted(B|T),D)
            assert not list(missed(test,full,w)) and not list(missed(full,test,w))
    for e in C:
        for r in e:
            s=(T-e)|{r}
            assert unrank(rank(s))==s
    assert sum(sum(v*comb(free,k-j) for j,v in hist.items() if 0<=k-j<=free) for k in range(len(T)+1))==total
    print("work",p,dict(w))
if __name__=='__main__':
    for args in docs():verify(*args)
