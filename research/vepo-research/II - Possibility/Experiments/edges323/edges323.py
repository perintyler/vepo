from incidence322 import *
from math import gcd
from itertools import chain
ONE=(1,0)
ZERO=(0,0)
def scale(k,z):
    u=k*z[0]
    if u.bit_length()>8192:raise OverflowError("bits")
    return (u,z[1])if u else ZERO
def common(a,b):
    d=gcd(a,b)
    return -d if (a or b)<0 else d
class ADD:
    def __init__(self,w):
        self.nodes=[(10**6,None,None)]
        self.unique={}
        self.memo={}
        self.w=w
    def mk(self,v,a,b):
        if a==b:return a
        d=common(a[0],b[0])
        key=v,(a[0]//d,a[1]),(b[0]//d,b[1])
        j=self.unique.get(key)
        if j is None:
            j=len(self.nodes)
            if j>200000:raise OverflowError("live")
            self.w.charge('nodes',1,2000000)
            self.w['peak']=max(self.w['peak'],j)
            self.unique[key]=j
            self.nodes.append(key)
        return d,j
    def branch(self,a,v,side):
        k,i=a
        top,lo,hi=self.nodes[i]
        return scale(k,hi if side else lo)if v==top else a
    def apply(self,mul,a,b,depth=0):
        if depth>200:raise OverflowError("depth")
        self.w.charge('apply',1)
        if a[1]>b[1]:a,b=b,a
        (x,i),(y,j)=a,b
        if mul:
            if not i:return scale(x,b)
            d=x*y;key=(i,j)
            a,b=(1,i),(1,j)
        else:
            if not x:return b
            if not y:return a
            if i==j:return scale(x+y,(1,i))
            d=common(x,y)
            a,b=(x//d,i),(y//d,j)
            key=(i,j,a[0],b[0])
        if key in self.memo:return scale(d,self.memo[key])
        v=min(self.nodes[i][0],self.nodes[j][0])
        lo=self.apply(mul,self.branch(a,v,0),self.branch(b,v,0),depth+1)
        hi=self.apply(mul,self.branch(a,v,1),self.branch(b,v,1),depth+1)
        z=self.mk(v,lo,hi)
        if len(self.memo)>=400000:raise OverflowError("memo")
        self.memo[key]=z
        return scale(d,z)
    def remove(self,a,v,depth=0):
        if depth>200:raise OverflowError("depth")
        self.w.charge("remove",1)
        x,i=a
        t,lo,hi=self.nodes[i]
        if t>v:return scale(2,a)
        key=(v,i,0)
        if key not in self.memo:
            if t==v:z=self.apply(False,lo,hi)
            else:z=self.mk(t,self.remove(lo,v,depth+1),self.remove(hi,v,depth+1))
            if len(self.memo)>=400000:raise OverflowError("memo")
            self.memo[key]=z
        return scale(x,self.memo[key])
    def collect(self,pool):
        self.memo.clear()
        self.unique.clear()
        old=self.nodes
        self.nodes=[old[0]]
        remap={0:0}
        def visit(z,depth=0):
            if depth>200:raise OverflowError("depth")
            d,i=z
            if i not in remap:
                v,a,b=old[i]
                key=v,visit(a,depth+1),visit(b,depth+1)
                remap[i]=self.unique[key]=len(self.nodes)
                self.nodes.append(key)
            return d,remap[i]
        for p,batch in pool.items():
            pool[p]=[(scope,visit(z))for scope,z in batch]
        self.w.charge('kept',len(remap))
def count323(V,C,t,order,reverse,w):
    rank={i:k for k,i in enumerate(order)}
    idx={i:k for k,i in enumerate(order[::-1]if reverse else order)}
    f=ADD(w)
    pool=defaultdict(list)
    def add(S,z):
        pool[min(S,key=rank.get)].append((S,z))
    def clause(seq):
        z=ZERO
        for v,positive in sorted(seq,key=lambda r:-idx[r[0]]):
            z=f.mk(idx[v],z,ONE)if positive else f.mk(idx[v],ONE,z)
        add(frozenset(v for v,b in seq),z)
    for j,c in enumerate(C,1):
        if len(c)<=t:clause([(abs(i),i>0)for i in c])
        else:
            add(frozenset([-j]),f.mk(idx[-j],ONE,(-1,0)))
            for x in c:clause([(-j,False),(abs(x),x<0)])
    total=1
    for pos,v in enumerate(order):
        w["step"]=pos
        batch=pool.pop(v,[])
        if not batch:total*=2;continue
        value=ONE;scope=set()
        for s,z in sorted(batch,key=lambda p:len(p[0])):
            value=f.apply(True,value,z)
            scope.update(s)
        scope.remove(v)
        value=f.remove(value,idx[v])
        if scope:add(frozenset(scope),value)
        else:
            assert value[1]==0
            total*=value[0]
        if len(f.nodes)>65000 or len(f.memo)>120000:f.collect(pool)
    assert not pool and total>=0
    return total
if __name__=='__main__':
    V,C=reduced322()
    for t in [3,100]:
        order,width=order322(graph322(V,C,t),True,Work())
        for reverse in [False,True]:
            w=Work()
            try:
                z=count323(V,C,t,order,reverse,w)
                print('result',t,reverse,z,w,flush=True)
            except OverflowError as e:print("cap",t,reverse,e,w,flush=True)
