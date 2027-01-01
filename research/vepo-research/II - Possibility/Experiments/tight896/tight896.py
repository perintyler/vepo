from effect_spectrum import Budget
from collections import Counter,defaultdict
from itertools import product
from random import Random
from pathlib import Path
import json,sys
E=Path(__file__).parent

def tight(lo,d,hi):
    return int(lo==d)+2*int(d==hi)

def merge(a,b):
    if a is None or a[0]>b[0]:return b
    return a if a[0]<b[0] else (a[0],a[1]+b[1])

def degrees(data):
    best={}
    for (d,f),(p,n) in data.items():
        if d not in best or p<best[d]:best[d]=p
    return {k:v for k,v in data.items() if v[0]==best[k[0]]}

def canonical(a,b):
    return bool(a&1 or b&2)

def dense(data):
    out=defaultdict(lambda:[None,0,0,0,0])
    for (d,f),(p,n) in data.items():
        a=out[d]
        assert a[0] in (None,p)
        a[0]=p
        a[1]+=n
        if f&1:a[2]+=n
        if f&2:a[3]+=n
        if f==3:a[4]+=n
    return out

def multiply(A,B,w):
    out={}
    w.charge('convolution',len(A)*len(B))
    for i,(p,n,l,h,b) in A.items():
        for j,(q,m,u,v,c) in B.items():
            k=i+j
            price=p+q
            if k in out and price>out[k][0]:continue
            count=l*m+(n-l)*v
            if not count:continue
            if k not in out or price<out[k][0]:
                out[k]=[price,count,l*u,h*v,b*c]
            else:
                z=out[k]
                z[1]+=count;z[2]+=l*u;z[3]+=h*v;z[4]+=b*c
    return out

class Node:
    def __init__(self,w,op,a,b,tag=None):
        self.op,self.a,self.b,self.tag=op,a,b,tag
        self.w=w
        if op=='leaf':
            self.explicit={(tag,):(a,b,tag[1])}
            self.full={(d,tight(a,d,b)):(tag[1],1) for d in range(a,b+1)}
            self.trim=self.full
        else:
            if op=='mul':
                assert len(a.explicit)*len(b.explicit)<=512
                self.explicit={x+y:(i+k,j+l,p+q) for x,(i,j,p) in a.explicit.items() for y,(k,l,q) in b.explicit.items()}
            else:
                assert len(a.explicit)+len(b.explicit)<=512
                self.explicit=a.explicit|b.explicit
            self.full=self.calc(False)
            self.trim=degrees(self.calc(True))
            assert self.trim==degrees(self.full)
            if op=='mul':
                assert multiply(dense(a.trim),dense(b.trim),w)==dense(self.trim)
        oracle={}
        winners=defaultdict(set)
        for x,(lo,hi,price) in self.explicit.items():
            assert 0<=lo<=hi<=1000
            for d in range(lo,hi+1):
                w.charge('brute',1)
                key=(d,tight(lo,d,hi))
                oracle[key]=merge(oracle.get(key),(price,1))
                if price==self.full[key][0]:winners[key].add(x)
        assert oracle==self.full
        for trim,table in [(False,self.full),(True,self.trim)]:
            w.charge('entries',len(table),2000000)
            for key,(p,n) in table.items():
                w.charge('rank',n)
                assert {self.select(trim,key,k) for k in range(n)}==winners[key] and len(winners[key])==n

    def pairs(self,trim):
        x,y=self.a,self.b
        A,B=(x.trim,y.trim) if trim else (x.full,y.full)
        if self.op=='add':
            for child,table in [(x,A),(y,B)]:
                for key,val in table.items():yield key,val,(child,key)
            return
        self.w.charge('checks',len(A)*len(B))
        for (i,u),(p,n) in A.items():
            for (j,v),(q,m) in B.items():
                if canonical(u,v):yield (i+j,u&v),(p+q,n*m),((i,u),(j,v),m)

    def calc(self,trim):
        result={}
        for key,val,_ in self.pairs(trim):
            self.w.charge('pairs',1)
            result[key]=merge(result.get(key),val)
        return result

    def select(self,trim,key,k):
        if self.op=='leaf':return (self.tag,)
        price=(self.trim if trim else self.full)[key][0]
        for point,(p,n),data in self.pairs(trim):
            self.w.charge('probe',1)
            if key!=point or price!=p:continue
            if k>=n:
                k-=n
            elif self.op=='add':return data[0].select(trim,data[1],k)
            else:
                x,y,m=data
                return self.a.select(trim,x,k//m)+self.b.select(trim,y,k%m)
        assert False

def test():
    rng=Random(896)
    w=Budget()
    def build(n,ident):
        if n==1:
            lo=rng.randrange(3)
            return Node(w,'leaf',lo,lo+rng.randrange(4),(ident,rng.randint(-2,2)))
        k=rng.randrange(1,n)
        return Node(w,rng.choice(['mul','add']),build(k,ident),build(n-k,ident+k))
    a=Node(w,'leaf',0,1,(0,-1))
    b=Node(w,'leaf',0,1,(1,1))
    p=Node(w,'mul',a,b)
    assert p.full[1,0]==(0,1)
    assert sum(i+j==1 for i,j in product(range(2),repeat=2))==2
    for i in range(300):
        node=build(rng.randrange(2,11),0)
        # Convert a band into one exact degree by a single zero-cost slack interval.
        slack=Node(w,'leaf',0,rng.randrange(4),(99,0))
        z=Node(w,'mul',node,slack)
    long=Node(w,'leaf',0,1,(1,0))
    for i in range(2,33):
        long=Node(w,'mul',long,Node(w,'leaf',0,1,(i,0)))
    assert all(k==1 for p,k in long.trim.values())
    print(json.dumps(w,sort_keys=True))

if __name__=='__main__':test()
