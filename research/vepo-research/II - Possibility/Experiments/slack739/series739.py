from sweep727 import Sweep,Reform,order,cases,memory
from moments729 import ratio,bounded
import gc,ast
from pathlib import Path

def precision(k):
    global ONE,END,ZERO
    ONE=(0,1)+(0,)*k
    END=(1,ONE)
    ZERO=(0,ONE)
precision(2)

def atom(f):return (f,)+ONE[1:]

def quotient(x,d):
    if d==ONE:return x
    if d==x:return ONE
    out=[x[0]-d[0]]
    for i in range(1,len(x)):
        out.append(ratio(x[i]-sum(d[j+1]*out[i-j] for j in range(1,i)),d[1]))
    return tuple(out)

def mult(a,b):
    if a==ONE:return b
    if b==ONE:return a
    return (a[0]+b[0],)+tuple(sum(a[j]*b[i+1-j] for j in range(1,i+1)) for i in range(1,len(a)))

def plus(a,b):
    if a[0]>b[0]:a,b=b,a
    gap=b[0]-a[0]
    if gap>=len(a)-1:return a
    return a[:gap+1]+tuple(a[i]+b[i-gap] for i in range(gap+1,len(a)))

def scale(a,d):
    if not a[0]:return ZERO
    return a[0],bounded(mult(a[1],d))

def divide(a,d):
    if not a[0]:return ZERO
    return a[0],bounded(quotient(a[1],d))

class Series(Sweep):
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
        factor=(a if a[0] and (not b[0] or a[1][0]<=b[1][0]) else b)[1]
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
            if a[0]==b[0]:return a[0],bounded(plus(a[1],b[1]))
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
        assert all(j>=0 for j in d)
        assert n==1 and all(t.denominator==1 for t in d)
        return tuple(map(int,d))

def run(key,args,k):
    gc.collect()
    memory()
    precision(k)
    a=Reform(args)
    seq=order(a)[0]
    z=Series(seq)
    root=Path(__file__).parent.parent
    try:
        b=z.prepare(a,seq)
        hidden=z.w['nodes']
        t=z.finish(b)
        assert t and 'ok '+str(key)+' '+str(t[:2])+' ' in (root/'tie736/final.log').read_text()
        for line in (root/'moments729/scope.log').read_text().splitlines():
            if line.startswith('ok '+str(key)+' '):assert ast.literal_eval(line[line.rindex('('):])[2:]==t[:2]
        print("ok",key,k,t,hidden,dict(z.w))
        return t
    except (OverflowError,RecursionError) as e:
        print('unknown',key,k,z.phase,z.last,str(e),dict(z.w))
if __name__=='__main__':
    for key,args in cases():
        out=run(key,args,2)
        if key in ('double',((16,0),7)):
            for k in (1,4):
                v=run(key,args,k)
                if out and v:assert v[:4]==out[:len(v)]
