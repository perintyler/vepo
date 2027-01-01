from posterior518 import *
from joint_profile import models
from functools import cache
from operator import add

def maximum(d,on,free):
    return sum(a for i,a in d if not i or on&i or (a>0 and free&i))

class Front:
    def __init__(self,cubes,variables,w):
        self.w=w
        self.cubes=cubes
        self.cols=(0,*sorted(variables))
        self.zero=(0,)*len(self.cols)
        m=moments(cubes,w)
        self.means=tuple(m[b] for b in self.cols)
        self.pop=m[0]
    def value(self,row):
        return sum(x*y for x,y in zip(row,self.means))
    def beats(self,a,b):
        d=[(i,x-y) for i,x,y in zip(self.cols,a,b) if x!=y]
        self.w.charge('compare',len(self.cols))
        for on,free in self.cubes:
            self.w.charge('tests',len(d))
            if maximum(d,on,free)>0:return False
        return True
    def prune(self,pool):
        if len(pool)<=1:return pool
        out=[]
        for row in sorted(set(pool),key=lambda z:(self.value(z),z)):
            if not any(self.beats(other,row) for other in out):out.append(row)
        self.w['peak']=max(self.w['peak'],len(out))
        if len(out)>2048:raise OverflowError('front')
        return out
    def plus(self,A,B):
        self.w.charge('vectors',len(A)*len(B),2000000)
        self.w.charge('add',len(A)*len(B)*len(self.cols))
        if len(A)*len(B)>100000:raise OverflowError('product')
        vals=[tuple(map(add,a,b)) for a in A for b in B]
        return vals if min(len(A),len(B))==1 else self.prune(vals)
    def integrate(self,F):
        if len(F)==1:return self.value(F[0])
        def visit(on,free,G):
            self.w.charge('integration',1,2000000)
            best=min(G,key=lambda a:sum(y*(2 if not i or i&on else 1 if i&free else 0) for i,y in zip(self.cols,a)))
            left=[best]
            rank=Counter()
            for row in G:
                if row==best:continue
                d=[(i,x-y) for i,x,y in zip(self.cols,best,row) if x!=y]
                self.w.charge('decide',len(d))
                if maximum(d,on,free)>0:
                    left.append(row)
                    for i,a in d:
                        if i&free:rank[i]+=abs(a)
            if len(left)==1:
                num=sum(y*(2 if not i or i&on else 1 if i&free else 0) for i,y in zip(self.cols,best))
                return (num<<free.bit_count())//2
            b=max(rank,key=rank.get)
            return visit(on,free^b,left)+visit(on|b,free^b,left)
        return sum(visit(x,m,F) for x,m in self.cubes)

def costs(m,d,v,cubes,w):
    t=m.table
    variables={b for s,row in v.items() for b in row if b}
    f=Front(cubes,variables,w)
    if not d:return f,[f.zero]
    values={t.index[s]:tuple(row.get(i,0) for i in f.cols) for s,row in v.items()}
    sample=sum(b for b,row in values.items() if f.value(row))
    @cache
    def mass(r):
        w.charge('mass',len(f.cols)*r.bit_count())
        return tuple(map(sum,zip(*(values[b] for b in bits(r))))) if r else f.zero
    @cache
    def rec(state):
        w.charge('visits',1,400000)
        if state is None:
            init=tuple(a+(t.n-1)*b for a,b in zip(mass(sample),mass(d&sample)))
            opts=[tuple((d&p,sample&p&~d) for p in col.values() if d&p and sample&p&~d) for col in t.columns]
        else:
            init=mass(state[1])
            opts=[ch for _,ch in m.choices(state)]
        pool=[]
        for ch in opts:
            A=[init]
            for B in sorted([rec(q) for q in ch],key=len):
                A=f.plus(A,B)
            pool.extend(A)
        return f.prune(pool)
    F=rec(None)
    rec.cache_clear()
    mass.cache_clear()
    return f,F

def setup519(pairs,stable,v,rep,cubes):
    pi={1<<(i-1):1<<(r-1) for i,r in rep.items()}
    rows=defaultdict(dict)
    for s,z in v.items():
        row=Counter()
        for i,c in z.items():row[pi[i] if i else 0]+=c
        rows[len(s)][s]=dict(row)
    return pi,rows

def main():
    w,u,a=Work(),Work(),Work()
    data=domain(w)
    pi,rows=setup519(*data)
    p,s,v,rep,cubes=data
    total=low=count=0
    hist=Counter()
    pop=moments(cubes,w)[0]
    for m in models(p,s,v,w):
        t=m.table
        n=t.n
        ds=groups(t,m,pi,cubes,w)
        loss=0
        for d,C in ds.items():
            try:f,F=costs(m,d,rows[n],C,u)
            except OverflowError:
                print('cut',n,dict(w),dict(u))
                raise
            hist[len(F)]+=1
            exact=f.integrate(F)
            shared=min(map(f.value,F))
            assert exact<=shared
            if len(F)>1:
                count+=1
                x=C[0][0]
                q={k:sum(y for b,y in r.items() if not b or x&b) for k,r in rows[n].items()}
                keys={t.words[b.bit_length()-1] for b in bits(d)}
                pt=FileDictionary(n,keys,set(),{k:y for k,y in q.items() if y},a)
                actual=pt.mass+min(pt.direct(pt.old))
                assert actual==min(sum(y for i,y in zip(f.cols,z) if not i or i&x) for z in F)
            total+=shared
            low+=exact
            loss+=shared-exact
        if loss:print('loss',n,loss,str(Fraction(loss,pop)))
    assert total==25678331680329894912
    print('hist',sorted(hist.items()),count)
    print('total',total,low,total-low,pop,str(Fraction(total-low,pop)),(total-low)/pop)
    print(dict(w),dict(u),dict(a))
if __name__=='__main__':main()
