from train505 import *
from operator import or_
from functools import reduce

class Pack:
    def __init__(self,n,width):
        self.n=n
        self.width=width
        self.low=(1<<(width-1))-1
        self.ones=sum(1<<(i*width) for i in range(2*n+1))
        self.H=self.ones<<(width-1)
        self.units={1<<i:((1<<width)-1)<<((2*i+1)*width) for i in range(n)}
    def minimum(self,a,b):
        gate=((a|self.H)-b)&self.H
        mask=gate-(gate>>(self.width-1))
        return a^((a^b)&mask)
    def unpack(self,a):
        assert a>=0 and a.bit_length()<=self.width*(2*self.n+1) and not a&self.H
        return [(a>>(i*self.width))&self.low for i in range(2*self.n+1)]

def vector(t,m,g,v,P,depth,w):
    data={t.index[s]:v[s] for s in t.profile}
    assert sum(sum(max(0,a) for a in row.values()) for row in data.values())*t.n*(2<<depth)<=P.low
    unit=P.units
    @cache
    def basis(r):
        z=Counter()
        w.charge('mass',r.bit_count())
        for b in bits(r):
            w.charge('terms',len(data[b]))
            z.update(data[b])
        mean=z[0]+sum(z.values())
        slopes=sum(unit[b]*a for b,a in z.items() if b and a)
        return z,mean,slopes
    def solve(q,members,xs):
        h=len(xs)
        @cache
        def val(r):
            z,mean,slopes=basis(r)
            # Remove internal slopes, replace by correlation with each observed bit.
            w.charge('local',len(members)*(2*h+1))
            coeff=[z[b] for b in members]
            weights=[mean+sum(a if b&x else -a for b,a in zip(members,coeff)) for x in xs]
            total=sum(weights)
            raw=total*P.ones+h*slopes
            for b,a in zip(members,coeff):
                corr=sum(y if b&x else -y for x,y in zip(xs,weights))
                raw+=unit[b]*(corr-h*a)
            return raw
        @cache
        def visit(state):
            w.charge('decisions',len(g[state]))
            best=None
            for j,ch in g[state]:
                w.charge('edges',len(ch))
                cost=sum(visit(child) for child in ch)
                best=cost if best is None else P.minimum(best,cost)
            return val(state[1])+best
        result=visit(q)
        visit.cache_clear()
        val.cache_clear()
        return result
    opt=None
    rows=[]
    for col,groups in zip(t.columns,m.details):
        cur=0
        for byte,scope,_,keys in groups:
            members=tuple(bits(scope))
            assert len(members)<=depth
            groups2=defaultdict(list)
            for x,d in keys.items():groups2[d].append(x)
            for d,xs in groups2.items():
                r=t.sample&col[byte]&~d
                if d and r:
                    w.charge('groups',1)
                    cur+=solve((d,r),members,xs)<<(depth-len(members))
        rows.append(P.unpack(cur))
        opt=cur if opt is None else P.minimum(opt,cur)
    vout=P.unpack(opt)
    assert list(map(min,zip(*rows)))==vout
    return vout,rows

def main():
    pairs,stable,v=recover()
    active=reduce(or_,(a|b for a,b in providers(pairs,stable)[1].values()),0)
    n=len(pairs)
    P=Pack(n,42)
    depth=12
    w,u=Work(),Work()
    total=[0]*n
    separate=0
    base=0
    origins=[]
    gain_by={}
    for t,m in models(pairs,stable,v,w):
        g=graph(t,m,w)
        z,rows=vector(t,m,g,v,P,depth,u)
        base+=z[0]
        delta=[2*z[0]-a-b for a,b in zip(z[1::2],z[2::2])]
        assert min(delta)>=0
        total=[a+b for a,b in zip(total,delta)]
        separate+=max(delta)
        origins.append((t.n,rows,delta))
        if max(delta):gain_by[t.n]=(delta.index(max(delta)),str(Fraction(max(delta),4<<depth)))
    print('baseline negative',Fraction(base,2<<depth),'separate',Fraction(separate,4<<depth))
    order=sorted(range(n),key=lambda i:-total[i])
    print('top',[(i,str(Fraction(total[i],4<<depth))) for i in order[:12]],'active',sum(x>0 for x in total))
    print('no providers',[(i,str(Fraction(total[i],4<<depth))) for i in order if not active>>i&1 and total[i]][:8])
    print('lengths',gain_by)
    i=order[0]
    print('winner',[(n,str(Fraction(d[i],4<<depth)),[min(range(n),key=lambda j:rows[j][k]) for k in (0,1+2*i,2+2*i)]) for n,rows,d in origins if d[i]])
    print('all',total)
    print(dict(w),dict(u))
if __name__=='__main__':main()
