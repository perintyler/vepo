from pilot2 import *
from trim import reduce_graph
from coordinated import optimize
from real import value
from indexer import Meter,polynomial
import json
from itertools import accumulate
from bisect import bisect_right
from math import log2

def prior(tag,g,t):
    for name,weights,u,lo,hi,blocks in json.loads((root/'joint31'/'rows.json').read_bytes()):
        if tag==name and u==t:
            assert weights==list(g)
            costs=[value(x,g) for x in blocks]
            return band([abs(x) for x in costs],value(lo,g)+sum(max(x,0) for x in costs)-t,Counter())
    for name,pct,weights,m,u,k,w in json.loads((root/'balance29'/'arms.json').read_bytes()):
        if tag==name and u==t:
            assert weights==list(g)
            return band(w,m['guaranteed']+sum(w)-t,Counter())
    return 0

class Counter:
    calls=steps=coeff=packed=0
def band(w,d,b):
    k=len(w)
    width=sum(w)
    if 2*d<width: return 0
    if d>=width: return 1<<k
    b.calls+=1
    low=width-d
    if (width+1)*(k+1)<=2000000:
        if b.packed+k+low>2000000: raise OverflowError('packed')
        b.packed+=k+low
        data=1
        for x in w: data+=data<<(x*(k+1))
        mask=(1<<(k+1))-1
        lost=sum((data>>(i*(k+1)))&mask for i in range(low))
    else:
        m=Meter()
        if b.steps+len(set(w)-{0})*(width//2)>8000000: raise OverflowError('polys')
        poly=polynomial(w,m)
        b.steps+=m.updates
        lost=sum(poly[:low])
    return (1<<k)-2*lost

def dual(profile,t,k):
    def gap(a): return max(v+(i-k)*a for i,(v,_,_) in enumerate(profile))-2*t
    lo,hi=0,profile[0][0]-profile[-1][0]+1
    while lo<hi:
        mid=(lo+hi)//2
        if gap(mid)<=gap(mid+1): hi=mid
        else: lo=mid+1
    return lo,gap(lo)

class Focus(Budget):
    dropped=0
    def trim(self,laws):
        values={}
        rows=[]
        for p in laws:
            key=tuple(m for m,g in p.groups)
            v=2*p.best+sum(g for m,g in p.groups)-sum(p.losses)+len(p.losses)*self.price
            if key not in values or values[key]<v: values[key]=v
            rows.append((key,v,p))
        out=[p for key,v,p in rows if values[key]-v<=self.slack]
        self.dropped+=len(rows)-len(out)
        return out
    def cross(self,x,y): return self.trim(super().cross(x,y))

def best(core,islands,t,lower):
    extra=sum(max(0,v) for w,x,v in islands)
    costs=[w for w,x,v in islands]
    sums=list(accumulate(costs,initial=0))
    b=Counter()
    todo=[]
    for p in core:
        assert not p.groups
        k=len(p.losses)
        d=p.best+extra-t
        j=bisect_right(sums,2*d-sum(p.losses))-1
        if j>=0 and (1<<(k+j))>lower:
            todo.append((k+j,j,p))
    answer=lower
    win=None
    for size,j,p in sorted(todo,key=lambda z:-z[0]):
        while j>=0 and (1<<size)>answer:
            count=band(p.losses+tuple(costs[:j]),p.best+extra-t,b)
            if count>answer or count==answer and win is None:
                answer=count
                fixed=sum(x for w,x,v in islands[j:] if v>0)
                win=(p.low|fixed,p.high|fixed|sum(x for w,x,v in islands[:j]))
            j-=1
            size-=1
    print('bands',len(todo),b.calls,b.steps,b.packed,answer.bit_length()-1,log2(answer) if answer else None,'saved',bool(win))
    return answer,win

def focus(f,g,off,b):
    part,arcs,work=graph(g,f,off)
    steps=order(len(part),arcs,work)
    return reduce_graph(g,part,arcs,steps,b)
if __name__=='__main__':
    tag,f,g,off=next(instances())
    profile,_=optimize(g,f,off)
    t=36284
    lower=prior(tag,g,t)
    b=Focus()
    b.price,b.slack=dual(profile,t,lower.bit_length())
    print(tag,t,lower.bit_length(),b.price,b.slack)
    try:
        core,isolates=focus(f,g,off,b)
        print('core',len(core),len(isolates),b,b.dropped)
        print('opt',best(core,isolates,t,lower)[0])
    except OverflowError as e: print('abstain',e,b,b.dropped)
