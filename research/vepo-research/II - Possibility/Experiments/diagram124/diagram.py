from paths import *
from functools import cache
import gc
class Limited(Counter):
    def add(self,key,k,limit):
        self[key]+=k
        if self[key]>limit:raise OverflowError(key)
class DD:
    def __init__(self,w):
        self.w=w
        self.nodes=[None,None]
        self.support=[0,0]
        self.whole=[False,True]
        self.unique={}
        self.cof=cache(self.cof)
        self.count=cache(self.count)
    def make(self,b,u,v):
        if u==v:return u
        key=b,u,v
        if key not in self.unique:
            self.w.add('nodes',1,200000)
            self.unique[key]=len(self.nodes)
            self.nodes.append(key)
            self.support.append(b|self.support[u]|self.support[v])
            self.whole.append(self.whole[v])
        return self.unique[key]
    def cof(self,u,b):
        self.w.add('cof',1,500000)
        if not self.support[u]&b:return u
        t,l,h=self.nodes[u]
        if b==t:return l
        return self.make(t,self.cof(l,b),self.cof(h,b))
    def restrict(self,u,drop):
        for b in bits(drop):
            if self.support[u]&b:u=self.cof(u,b)
        return u
    def count(self,u):
        self.w.add('dp',1,100000)
        if not self.whole[u]:return 0
        if u==1:return 1
        n=self.support[u].bit_count()
        self.w.add('arcs',n,5000000)
        return sum(self.lift(self.cof(u,b),n-1) for b in bits(self.support[u]))
    def lift(self,u,n):
        return self.count(u)*(factorial(n)//factorial(self.support[u].bit_count()))

def compile_rules(f,L,xmax):
    need=f.total-L
    terms=Counter()
    for i,rows in enumerate([f.old,f.new]):
        for m,w in rows.items():
            if i and m&~xmax:continue
            if m&xmax:terms[m&xmax,i]+=w
            else:need-=w
    return need,terms

def build(d,xmax,need,terms,order):
    pos={b:i for i,b in enumerate(order)}
    fail=[[0,0] for b in order]
    ends=[0]*len(order)
    n=0
    for (m,i),w in terms.items():
        block=((1<<w)-1)<<n
        n+=w
        last=0
        for b in bits(m):
            j=pos[b]
            fail[j][1-i]|=block
            last=max(j,last)
            d.w.add('terms',1,40000000)
        ends[last]|=block
    memo={}
    def visit(j,alive,need):
        if need<=0:return 1
        if alive.bit_count()<need:return 0
        key=j,alive,need
        if key in memo:return memo[key]
        d.w.add('keys',1,330000)
        d.w.add('keybytes',(alive.bit_length()+7)//8,80000000)
        def branch(v):
            rest=alive&~fail[j][v]
            return visit(j+1,rest&~ends[j],need-(rest&ends[j]).bit_count())
        memo[key]=d.make(order[j],branch(0),branch(1))
        return memo[key]
    root=visit(0,(1<<n)-1,need)
    memo.clear()
    return root

def setup(d,f,L,xmax):
    need,terms=compile_rules(f,L,xmax)
    order=sorted(bits(xmax),key=lambda b:(-sum(w for (m,i),w in terms.items() if m&b),b))
    return build(d,xmax,need,terms,order)

def dp(tag,cls=DD,compile=setup):
    f,_,L=get(tag)
    w=Limited()
    ans=0
    try:
        for b,rel,c in boundary(f,plan(tag),L,w):
            lo,avoid,*_=rel
            free=f.U&~(lo|avoid)
            assert sum(c)==1<<free.bit_count()
            sides=[]
            for i,(g,xmax) in enumerate(zip(orientations(f),(lo|free,(avoid^b)|free))):
                d=cls(w)
                u=1 if exact(g,L,0,xmax,w) else compile(d,g,L,xmax)
                sides.append((d,u))
                if u!=1:print(tag,'compiled',i,len(d.nodes),w['keys'],flush=True)
            sub=free
            while True:
                total=1
                for (d,u),hi,drop in zip(sides,[lo|sub,(avoid^b)|(free^sub)],[free^sub,sub]):
                    v=d.restrict(u,drop)
                    total*=d.lift(v,hi.bit_count())
                ans+=total
                if not sub:break
                sub=(sub-1)&free
    except OverflowError as e:
        print(tag,'cap',e,w,flush=True)
        return
    print(tag,ans,w,flush=True)
    assert ans>=json.loads((base/'blocks121'/(tag+'exact.json')).read_bytes())[1]
    return ans
if __name__=='__main__':
    for tag in cases:
        dp(tag)
        gc.collect()
