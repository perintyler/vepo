from bills167 import *
from math import factorial
from itertools import combinations,permutations
def equiv(rows):
    return [(c,a,b) for c,a,b in rows if c and a&~b and b&~a]
def events(n,R):
    return Counter((sum(1<<j for j,(_,a,b) in enumerate(R) if a&i),sum(1<<j for j,(_,a,b) in enumerate(R) if b&i)) for i in bits((1<<n)-1))
def batch(n,R,w):
    D={(0,0):1}
    for (a,b),v in events(n,R).items():
        F=Counter(D)
        w.charge('batch',len(D),200000)
        for (x,y),t in D.items():
            F[x|a,y|b]+=((1<<v)-1)*t
        D=F
    masks=Counter()
    for (x,y),v in D.items():masks[x&~y,y&~x]+=v
    assert sum(masks.values())==1<<n
    return masks
def orders(n,R,w):
    C=events(n,R)
    U=(1<<len(R))-1
    @cache
    def visit(done):
        w.charge('orders',1,200000)
        if done==U:return {(0,0):Fraction(1)}
        active=sum(t for (a,b),t in C.items() if (a|b)&~done)
        out=Counter()
        for (a,b),v in C.items():
            if not (a|b)&~done:continue
            for (x,y),mass in visit(done|a|b).items():
                w.charge('arcs',1)
                out[x|(a&~b&~done),y|(b&~a&~done)]+=mass*Fraction(v,active)
        w.charge('labels',len(out),200000)
        return out
    paths=visit(0)
    assert sum(paths.values())==1
    visit.cache_clear()
    return paths
def miss(q,a,b):return (a&~q)|(b&q)
def menu(R,P,w):
    n=1<<len(R)
    tests={sum(1<<i for i in range(n) if not miss(i,a,b)) for a,b in P}
    forced=sum(m for m in tests if m.bit_count()==1)
    for k in range(n+1):
        for extra in combinations([i for i in range(n) if not forced>>i&1],k):
            w.charge('menus',1,2000000)
            chosen=forced|sum(1<<i for i in extra)
            if all(m&chosen for m in tests):
                return [i.bit_length()-1 for i in bits(chosen)]
def risk(n,R,P):
    for q in range(1<<len(R)):
        cost=[(sum(c for i,(c,a,b) in enumerate(R) if mask>>i&1),v) for (x,y),v in P.items() for mask in [miss(q,x,y)]]
        yield max(z for z,v in cost),Fraction(sum(z*v for z,v in cost),1<<n),q
def run():
    for tag,n,paths,rows in graphs():
        R=equiv(rows)
        w=Work()
        P=batch(n,R,w)
        Q=orders(n,R,w)
        best=min(risk(n,R,P))
        ave=min(risk(n,R,P),key=lambda v:v[1])
        for j in (1,2):
            load=sum(polynomial(n,[(r[0],r[j],r[j]) for r in rows]))-sum(polynomial(n,rows))
            print('global',j,round(load/(1<<n),3))
        print(tag,len(R),len(P),len(Q),menu(R,P,w),menu(R,Q,w),[(a,round(float(b),3),x) for a,b,x in (best,ave)],dict(w))
if __name__=='__main__':run()
