from all676 import *
from coverage673 import inputs
from preference_cores import simplify_units
from repair_rules import toggled
from sample666 import model

def cached():
    root=Path(__file__).parent.parent/'minimum676'
    m=next(set(json.loads(l.split(' ',2)[2].split(' {')[0])) for l in (root/'pin.log').read_text().splitlines() if l.startswith("required "))
    M=[frozenset(json.loads(l[7:])) for l in (root/'all.log').read_text().splitlines() if l.startswith("choice ")]
    return m,M

def predicates(a,B,m,M,w):
    fix=lambda i:i if a.x[i] else -i
    pins=lambda s:{(fix(i),) for i in s}
    P=set(B)
    def add(r):
        w.charge("add",len(r))
        s=set(r)-{-TRUE}
        if TRUE in s or any(-t in s for t in s):return
        assert s
        P.add(tuple(sorted(s)))
    def require(q):
        if all(holds(a.x,t) for t in q):
            for t in q:add((t,))
        else:add(tuple(-t for t in q))
    for masks in a.reference.values():
        for z in masks:
            for r in a.F:add(toggled(r,z))
            for q in [*a.D.values(),*a.prices.values()]:
                if z.isdisjoint(scope(q)):continue
                require(q)
                require(toggled(q,z))
    U=sorted(set().union(*M))
    if len(U)>14:raise OverflowError('optional')
    maximal=set()
    for b in product([0,1],repeat=len(U)):
        S=frozenset(i for i,k in zip(U,b) if k)
        w.charge('contains',len(M))
        if not any(t<=S for t in M):maximal.add(S)
    rows={tuple(fix(i) for i in U if i not in S) for S in maximal if all(S|{i} not in maximal for i in U if i not in S)}
    return P,pins(m),rows,[pins(s) for s in M]

def check(a,g,w):
    assert valid(a.x,g)
    _,rows=simplify_units(sorted(g),w)
    docs=cubes(a.x,g,a.K,a.D,w)
    for free,ids in docs:
        assert whole(a.x,free,g)
        assert plans(toggle(a.x,free),a.F,a.D,a.K)==a.reference
    free,ids=docs[1]
    assert set(i for i,j in ids)==free
    for i,j in ids:
        assert set(map(abs,truth(a.x,free,a.K[j][1])))=={i}
    return len(rows),[len(f) for f,_ in docs]

def test():
    a,B=anchor()
    m,M=cached()
    V,f,d=inputs()
    w=Work()
    P,N,C,extra=predicates(a,B,m,M,w)
    print("clauses",len(P),len(N),sorted(C),dict(w))
    for name in "AB":
        for title,g in [('union',P|N|C),('single',P|N|extra[0]),('old',f['G'])]:
            v=g|f[name]
            fixed,rows=simplify_units(sorted(v),w)
            hints=[r for r in extra if r<=set((i,) for i in fixed)]
            print(name,title,len(v),len(fixed),len(hints),check(a,v,w))
        for title,g in [('post',P),('plus',P|N),('union',P|N|C)]:
            fixed,rows=simplify_units(sorted(g|f[name]),w)
            print(name,title,'missing',sum(not set(r)&fixed for r in N),[r for r in sorted(C) if not set(r)&fixed],sorted({i for s in M for i in s}-set(map(abs,fixed))))
    print("checks",dict(w))
if __name__=='__main__':test()
