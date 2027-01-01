from clamp227 import *
from functools import cache

def counter(g,w):
    @cache
    def count(m):
        if not m:return 1
        w.charge('states',1,200000)
        w.charge('rank',m.bit_count())
        b=max(bits(m),key=lambda x:((g.pred[x]|g.succ[x])&m).bit_count())
        return count(m&~(b|g.pred[b]))+count(m&~(b|g.succ[b]))
    return count

def upper(g,T):
    plus=union(y for a,b,c,y in T if c and a&~b)
    minus=union(y for a,b,c,y in T if c and b&~a)
    U=union(y|g.pred[y]for y in bits(plus))
    L=g.universe^union(y|g.succ[y]for y in bits(minus))
    return U&~L

if __name__=='__main__':
    for t,n,g,R,C in fixtures():
        w=Work()
        f=Flow()
        T=[r[:4]for r in R]
        B,D,Y=prepare(g,T,n,w)
        count=counter(g,w)
        _,A=linear(g,T,[1<<i for i in range(n)],w)
        L,U=interval(g,A,f)
        low=U&~L
        high=upper(g,T)
        assert not low&~high
        assert len(B)>1 or not low
        hist=[]
        for line in (Path(__file__).parent.parent/'clamp227'/'main.log').read_text().splitlines():
            if line.startswith('graph '+t+' '):
                l,u=json.loads(line.split(' ',3)[-1])[:2]
                hist.append(count(u&~l))
        print(t,len(B),count(g.universe),hist,len(set(map(tuple,A))),low.bit_count(),high.bit_count(),
              count(low),count(high),hex(low),hex(high),f.subproblems,f.arc_visits,dict(w))
