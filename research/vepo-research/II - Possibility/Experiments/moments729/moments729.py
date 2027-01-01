from sweep727 import *
from fractions import Fraction
ONE=atom(0)
END=(1,ONE)
ZERO=(0,ONE)
def ratio(a,b):
    if b==1:return a
    if a==b:return 1
    v=Fraction(a,b)
    return v.numerator if v.denominator==1 else v

def quotient(x,d):
    if d==ONE:return x
    if d==x:return ONE
    u,s,v,w=x
    n,h,r,t=d
    k=ratio(u,n)
    return k,ratio(s-h*k,n),v-r,ratio(w,t)

def mult(a,b):
    if a==ONE:return b
    if b==ONE:return a
    return times(a,b)

def bounded(x):
    if any(max(t.numerator.bit_length(),t.denominator.bit_length())>8192 for t in x):
        raise OverflowError("bits")
    return x

def scale(a,d):
    if not a[0]:return ZERO
    return a[0],bounded(mult(a[1],d))

def divide(a,d):
    if not a[0]:return ZERO
    return a[0],bounded(quotient(a[1],d))

class Moments(Sweep):
    def convert(self,buckets):
        # Normalize by the low-first assignment of minimum fee. Hidden
        # fee diagrams already use this convention with unit multiplicity.
        def lift(e):return (e[0],atom(e[1]))
        self.memo.clear()
        self.unique.clear()
        for n in range(2,len(self.nodes)):
            i,l,h=self.nodes[n]
            self.nodes[n]=node=(i,lift(l),lift(h))
            self.unique[node]=n
        return [[lift(e) for e in b] for b in buckets]
    def mk(self,i,a,b):
        if a==b:return a
        factor=(a if a[0] and (not b[0] or a[1][2]<=b[1][2]) else b)[1]
        l,h=divide(a,factor),divide(b,factor)
        return self.intern((i,l,h),self.pos[i]),factor
    def fork(self,edge,i):
        n,d=edge
        if self.first[n]>self.pos[i]:return edge,edge
        j,a,b=self.nodes[n]
        assert j==i
        return scale(a,d),scale(b,d)
    def op(self,product,a,b,depth=0):
        if depth>400:raise OverflowError("moment depth")
        self.w.charge("moment",1)
        if not a[0] or not b[0]:return ZERO if product else a if a[0] else b
        if a>b:a,b=b,a
        if product:
            if a[0]==1:return scale(b,a[1])
            common=bounded(mult(a[1],b[1]))
            a,b=(a[0],ONE),(b[0],ONE)
        else:
            if a[0]==b[0]:return a[0],bounded(combine(a[1],b[1],False))
            common=a[1]
            a,b=(a[0],ONE),divide(b,common)
        key=(product,a,b)
        if key not in self.memo:
            self.w.charge("memo",1)
            i=self.seq[min(self.first[a[0]],self.first[b[0]])]
            x,y=self.fork(a,i)
            l,h=self.fork(b,i)
            self.memo[key]=self.mk(i,self.op(product,x,l,depth+1),self.op(product,y,h,depth+1))
        return scale(self.memo[key],common)
    def prod(self,edges):
        if ZERO in edges:return ZERO
        layer=sorted(e for e in edges if e!=END)
        while len(layer)>1:
            layer=[self.op(True,layer[i],layer[i+1]) if i+1<len(layer) else layer[i] for i in range(0,len(layer),2)]
        return layer[0] if layer else END
    def finish(self,buckets):
        if buckets is None:return None
        buckets=self.convert(buckets)
        start=len(self.seq)-len(buckets)+1
        for p,factors in enumerate(buckets[:-1],start):
            i=self.seq[p]
            self.last=p,i,len(self.nodes)
            parts=[self.fork(edge,i) for edge in factors]
            left=scale(self.prod([l for l,h in parts]),atom(self.cost[-i]))
            right=scale(self.prod([h for l,h in parts]),atom(self.cost[i]))
            r=self.op(False,left,right)
            if not r[0]:return None
            assert self.first[r[0]]>p
            self.w.charge("factors",1,2000000)
            buckets[self.first[r[0]]-start].append(r)
        n,d=self.prod(buckets[-1])
        if not n:return None
        assert n==1 and all(t.denominator==1 for t in d)
        return tuple(map(int,d))
def trial(key,args):
    gc.collect()
    memory()
    a=Reform(args)
    seq=order(a)[0]
    z=Moments(seq)
    expected=set()
    for line in (Path(__file__).parent.parent/"residency725/scope.log").read_text().splitlines():
        if line.startswith('ok '+str(key)+' '):expected.add(ast.literal_eval(line[line.rindex('('):]))
    try:
        b=z.prepare(a,seq)
        t=z.finish(b)
        assert t
        print("ok",key,dict(z.w),t)
        assert not expected or t in expected
    except (OverflowError,RecursionError) as e:
        print('unknown',key,z.last,str(e),dict(z.w))
if __name__=='__main__':
    prior=(Path(__file__).parent.parent/"fuse726/scope.log").read_text()
    for key,args in cases():
        if 'unknown '+str(key)+' hidden ' not in prior:trial(key,args)
