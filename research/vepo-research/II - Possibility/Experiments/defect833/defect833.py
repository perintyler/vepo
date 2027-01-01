from collections import Counter
from factored_spectrum import FactoredSpectrum
from factored_query import choose,bounded
from effect_spectrum import Budget
from math import comb

def reachable(z,root,w,allowed=None):
    live=set()
    uses=Counter()
    todo=[root.proof]
    while todo:
        p=todo.pop()
        if not p or p in live:continue
        w.charge('live',1,200000)
        live.add(p)
        op,x,y=z.nodes[p]
        if op=='power':continue
        for e in (x,y):
            if op=='mul' or allowed is None or e in allowed[p]:
                todo.append(e.proof)
                uses[e.proof]+=1
    return sorted(live),uses

def prices(z,w,b):
    offset=sum(b[j] for j in z.on)
    cost=Counter()
    for j,s in z.signs.items():
        if s<0:offset+=b[j]
        cost[abs(s)]+=b[j] if s>0 else -b[j]
    def price(mask):
        w.charge('bits',mask.bit_count())
        total=0
        while mask:
            b=mask&-mask
            total+=cost[z.names[b.bit_length()-1]]
            mask-=b
        return total
    return offset,price

def full(z,w,bills):
    off,price=prices(z,w,bills)
    order,uses=reachable(z,z.root,w)
    done={0:{0:(0,1)}}
    for p in order:
        op,x,y=z.nodes[p]
        row=done[p]={}
        def put(d,k,n):
            if d not in row:
                w.charge('states',1,2000000)
                row[d]=k,bounded(n)
            elif k<row[d][0]:row[d]=k,bounded(n)
            elif k==row[d][0]:row[d]=k,bounded(row[d][1]+n)
        if op=='power':
            for d,(val,n,m) in choose(x,y,range(0,len(x)*y+1,y or 1),price,w).items():
                put(d,val,n)
            continue
        if op=='add':
            for e in (x,y):
                k=price(e.bits)
                w.charge('extend',len(done[e.proof]))
                for d,(a,n) in done[e.proof].items():put(d+e.shift,a+k,n)
        else:
            a,b=done[x.proof],done[y.proof]
            w.charge('pairs',len(a)*len(b))
            for i,(s,n) in a.items():
                for j,(t,m) in b.items():put(i+j,s+t,m*n)
        for e in (x,y):
            uses[e.proof]-=1
            if not uses[e.proof]:del done[e.proof]
    off+=price(z.root.bits)
    return {d+z.root.shift:(off+k,n) for d,(k,n) in done[z.root.proof].items()}

from fractions import Fraction
from bisect import bisect_left

def defect(row,w):
    z=[]
    w.charge('order',len(row)*len(row).bit_length())
    for d in sorted(row):
        v=row[d][0]
        while len(z)>1:
            a,b=z[-2];x,y=z[-1]
            if (y-b)*(d-x)<(v-y)*(x-a):break
            z.pop()
        z.append((d,v))
    slopes=[Fraction(t-y,r-x) for (x,y),(r,t) in zip(z,z[1:])]
    def value(p):
        w.charge('lookup',1+len(slopes).bit_length())
        a,b=z[bisect_left(slopes,p)]
        return b+p*(d-a)
    out={}
    j=0
    for d in sorted(row):
        while j+1<len(z)-1 and z[j+1][0]<d:j+=1
        x,y=z[j]
        slope=slopes[j] if slopes else Fraction(0)
        floor=slope.numerator//slope.denominator
        lower=y+(d-x)*slope
        integer=max(value(floor),value(floor+1))
        v=row[d][0]
        assert v>=lower>=integer
        out[d]=v-lower,v-integer
    return out,len(z)
