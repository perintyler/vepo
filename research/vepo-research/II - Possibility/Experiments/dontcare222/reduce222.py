from route221 import *
from statistics import mean

class Selector:
    def __init__(self,p,L,w,mode):
        self.p,self.L,self.w,self.mode=p,L,w,mode
        self.k=len(L)
        self.nodes=[(p.n+1,0,0)]*len(L)
        self.unique={}
        self.good={}
        self.memo={}
        self.root=self.build(tuple(L))
        self.memo.clear()
        self.good.clear()
        # Verify that every leaf is valid over its whole reached region.
        assert self.accept(self.root,tuple(L))
        self.good.clear()

    def accept(self,r,x):
        if r<self.k:return not x[r]
        key=r,x
        if key not in self.good:
            self.w.charge('accept',1,200000)
            i,a,b=self.nodes[r]
            j=min(self.p.nodes[t][0] for t in x)
            h=min(i,j)
            u,v=split(self.p,x,h)
            self.good[key]=self.accept(a if i==h else r,u) and self.accept(b if i==h else r,v)
        return self.good[key]

    def build(self,x):
        if not self.mode:
            for j,t in enumerate(x):
                if not t:return j
                if t!=1:break
        elif 0 in x:return x.index(0)
        if x in self.memo:return self.memo[x]
        self.w.charge("build",1,200000)
        h=min(self.p.nodes[t][0] for t in x)
        assert h<=self.p.n
        u,v=split(self.p,x,h)
        a,b=self.build(u),self.build(v)
        if a==b or self.mode==2 and self.accept(a,v):r=a
        elif self.mode==2 and self.accept(b,u):r=b
        else:
            key=h,a,b
            if key not in self.unique:
                if len(self.nodes)>=150000:raise OverflowError("selector")
                self.unique[key]=len(self.nodes)
                self.nodes.append(key)
            r=self.unique[key]
        self.memo[x]=r
        return r

    def stats(self):
        used=set()
        @cache
        def cost(t):
            if t<self.k:return 0
            used.add(t)
            i,l,r=self.nodes[t]
            return 1+max(cost(l),cost(r))
        height=cost(self.root)
        return len(used),height

    def ask(self,m):
        v=self.root
        n=0
        while v>=self.k:
            i,a,b=self.nodes[v]
            v=b if m>>(i-1)&1 else a
            n+=1
        return v,n

def split(p,x,i):
    return tuple(zip(*(branch(p,t,i)for t in x)))

def report(t,n,g,R,A,J,p,L,mode):
    w=Work()
    try:d=Selector(p,L,w,mode)
    except OverflowError as e:
        print(t,mode,"stop",str(e),w,flush=True)
        return
    means=[]
    rng=Random(222)
    for k in [1,10,n]:
        times=[]
        for m in ([1<<i for i in range(n)] if k==1 else [(1<<n)-1] if k==n else [sum(1<<i for i in rng.sample(range(n),k))for _ in range(128)]):
            j,c=d.ask(A.hit(m))
            vals=[value(R,x,m)for x in A.B]
            assert vals[j]==min(vals)
            times.append(c)
        means.append((round(mean(times),3),max(times)))
    print(t,mode,d.stats(),means,w,flush=True)
if __name__=='__main__':
    for (t,n,g,R,c),(tag,(J,_))in zip(fixtures(),saved(),strict=True):
        assert t==tag
        A=Model(n,g,R,Work())
        p,L=project(A,J)
        for mode in range(3):report(t,n,g,R,A,J,p,L,mode)
