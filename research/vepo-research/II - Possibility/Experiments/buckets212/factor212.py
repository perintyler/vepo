from face211 import *
from paired_costs import layout

def rows(m,w):
    if m.bit_count()>12:raise OverflowError('width')
    w.charge('rows',1<<m.bit_count(),200000)
    w['width']=max(w['width'],m.bit_count())
    s=m
    while True:
        yield s
        if not s:return
        s=(s-1)&m

class Tables:
    def __init__(self,d,n,gates):
        self.d=d
        self.w=d.work
        self.n=n
        self.f=[]
        self.gates=gates

    def term(self,m,k,h):
        # Add h if assignment restricted to m equals k. None means forbidden.
        while self.gates and m.bit_count()>2:
            b=m&-m
            c=(m^b)&-(m^b)
            p=b|c
            v=1<<self.n
            self.n+=1
            self.w.charge("gates",1,2048)
            self.f.append((p|v,{s:ZERO for s in rows(p|v,self.w) if bool(s&v)==(s&p==k&p)}))
            m=m^p|v
            k=k&~p|v
        self.f.append((m,{s:(h if s==k else ZERO) for s in rows(m,self.w) if s!=k or h is not None}))

    def join(self,F,s):
        refs=[]
        self.w.charge("lookups",len(F))
        for m,t in F:
            h=t.get(s&m)
            if h is None:return
            if h!=ZERO:refs.append(h)
        root=ZERO
        for h in sorted(refs,key=lambda z:-self.d.level[z[1]]):
            root=self.d._add(root,h)
        return root

    def eliminate(self):
        while True:
            scopes={}
            for m,_ in self.f:
                self.w.charge('scan',1+m.bit_count())
                for b in bits(m):scopes[b]=scopes.get(b,0)|m
            if not scopes:return self.join(self.f,0)
            v=min(scopes,key=lambda b:(scopes[b].bit_count(),b))
            M=scopes[v]
            B=[f for f in self.f if f[0]&v]
            self.f=[f for f in self.f if not f[0]&v]
            T={}
            for s in rows(M,self.w):
                h=self.join(B,s)
                if h is not None:
                    r=s&~v
                    T[r]=minimum(self.d,T[r],h) if r in T else h
            self.f.append((M^v,T))

def local(g,gains,w,gates=True):
    z=face(g,gains,w)
    s,a,c,C,visits=z
    d=Total(g.pred,w)
    T=Tables(d,len(C),gates)
    domain=a|c|union(C)
    var={b:1<<i for i,m in enumerate(C) for b in bits(m)}
    def cube(yes,no,h):
        if yes&c or no&a:return False
        k=union(var[b] for b in bits(yes&~a))
        l=union(var[b] for b in bits(no&~c))
        if k&l:return False
        T.term(k|l,k,h)
        return True
    upper,lower,_=layout({b:g.pred[b]&domain for b in bits(domain)},{b:g.succ[b]&domain for b in bits(domain)})
    P=N=0
    for b in bits(domain):
        for j in bits(upper[b]):cube(j,b,None)
        if cube(b,upper[b],d._cube({b:3},(1,0))):P|=b
        if cube(lower[b],b,d._cube({b:12},(1,0))):N|=b
    h=T.eliminate()
    assert h is not None
    actions=[]
    for v,M,G in ((0,g.succ,N),(1,g.pred,P)):
        for b,m in M.items():
            w.charge("effects",1)
            if ((b|m)&G).bit_count()>=2:actions.append((b|m,v,1))
    w.charge("moves",len(actions))
    return d,d.close(h,sorted(actions,key=lambda t:(-t[0].bit_count(),t))),z
