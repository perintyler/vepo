from fast651 import *
from proof636 import model
from data647 import data
from pathlib import Path
import ast

def blocks(p):
    base=Path(__file__).parent.parent/'observe651'
    B={}
    pref=f'pair {p} '
    for source in ['strong','relax']:
        for row in (base/(source+'.log')).read_text().splitlines():
            if row.startswith(pref):
                key,terms=row[len(pref):].split(' ',1)
                B[int(key)]=frozenset(ast.literal_eval(terms.split(' 0x')[0]))
    assert len(set().union(*B.values()))==sum(map(len,B.values()))
    return B

def table(out):return {k:{select(v,j) for j in range(v.ways)} for k,v in out.items()}

def anchor(p,V,F,G,D,K):
    parts=pieces(F,G,D,K,Work())
    idx,H,N=index(parts,Work())
    B=blocks(p)
    assert set(B)==N and all(S&N=={i} for i,S in B.items())
    w=Work()
    def answers(x):
        assert valid(x,F)
        a=table(read(idx,{i:x[i] for i in N},w))
        b=table(solve(parts,x,w))
        assert a==b
        for k,choices in a.items():
            for L in choices:
                y=toggle(x,L)
                assert valid(y,F+G) and labels(y,D)==labels(x,D) and price(x,y,L,K)==k
        return a
    U=[g for gs,tab,P,_ in idx for g in gs]
    R=set().union(*(scope(g) for g in U))
    L=[r for gs,tab,P,_ in idx for entries in tab.values() for M,rows,terms in entries for r in rows]
    S=R|set().union(*(scope(r) for r in L))
    T=F[:]
    for M in B.values():
        T.extend(toggled(r,M) for r in F if not scope(r).isdisjoint(M))
    best=(-1,-1)
    for bad in sorted(product([True,False],repeat=len(U)),key=lambda b:-sum(b)):
        rows=T+[g for g,t in zip(U,bad) if not t]+[(-v,) for g,t in zip(U,bad) if t for v in g]
        rows+=[tuple(-t for t in r) for r in L]
        w.charge('trials',1,500)
        x=model(V,rows,(),[],Work())
        if x is None:continue
        a=answers(x)
        q=set()
        unpriced=set()
        for i,block in B.items():
            b=answers(toggle(x,block))
            if a!=b:q.add(i)
            if set().union(*a.values())!=set().union(*b.values()):unpriced.add(i)
        if (len(q),len(unpriced))>best:
            best=(len(q),len(unpriced))
            print("anchor",p,len(q),len(unpriced),sorted(N-q),sorted(S-unpriced),hex(sum(1<<j for j in V if x[j])))
        if q==N and unpriced==S:break
    print("bound",p,len(N),len(S),best,dict(w))
if __name__=='__main__':
    for p,V,F,G,D,chunks in data():
        K=[(path,(r,g),b) for path,j,r,g,b,_ in chunks]
        anchor(p,V,F,G,D,K)
