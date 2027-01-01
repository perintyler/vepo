from diagram180 import *
from savings182 import observe182,direct
class Index:
    def __init__(self,g):
        self.g=g
        self.d=DD(g.dims,g.w)
        self.allowed=[tuple(range(n)) for n in g.dims]
        self.vox=1
        self.clauses=[]
        seen=todo=g.q
        while todo:
            j=todo&-todo
            todo^=j
            for p,r in g.rows[j].items():
                z=union(a for b,a in r)
                todo|=z&~seen
                seen|=z
        self.relevant=seen
        for p,n in enumerate(g.dims):
            for i,k in combinations(range(n),2):
                env=self.allowed.copy()
                env[p]=(k,)
                self.cut(g.events.get((p,i,k),0),env)
        self.root=1
        for pred in reversed(self.clauses):
            self.root=self.d.op(pred,self.root,False)
        @cache
        def count(j,p):
            g.w.charge('counts',1,1000000)
            if p==len(g.dims):return j
            if not j:return 0
            return sum(count(h,p+1) for h in self.choices(j,p))
        self.count=count
        self.total=count(self.root,0)
    def exclude(self,D):
        d=self.d
        node=0
        for p in reversed(range(len(D))):
            if len(D[p])<d.dims[p]:
                node=d.make(p,tuple(node if j in D[p] else 1 for j in range(d.dims[p])))
        self.clauses.append(node)
        self.g.w.charge("clauses",1,100000)
    def cut(self,seed,D):
        g=self.g
        g.w.charge("boundary",1,100000)
        seen=todo=seed&self.relevant
        incoming={}
        while todo:
            if g.q&seen:return
            j=todo&-todo
            todo^=j
            g.w.charge('force',len(g.rev[j])+1)
            for p,v,lo,hi in g.rev[j]:
                if not hi&self.relevant&~seen:continue
                if len(D[p])==1:extra=v[D[p][0]]&~seen&self.relevant
                else:
                    if p not in incoming:incoming[p]=[0]*g.dims[p]
                    data=incoming[p]
                    extra=self.relevant&~seen
                    for i in D[p]:
                        data[i]|=v[i]
                        extra&=data[i]
                todo|=extra
                seen|=extra
        choices=[]
        for p,data in incoming.items():
            risk=[i for i in D[p] if data[i]&self.relevant&~seen]
            if risk:choices.append((len(risk)==len(D[p]),sum((data[i]&~seen).bit_count() for i in risk),p))
        if not choices:
            self.exclude(D)
            return
        p=max(choices)[2]
        for i in D[p]:
            child=D.copy()
            child[p]=(i,)
            self.cut(seen,child)
    def choices(self,j,p):
        q,v=self.d.nodes[j]
        assert q>=p
        return v if q==p else [j]*self.g.dims[p]
    def rank(self,x):
        c=0
        j=self.root
        for p,i in enumerate(x):
            opts=self.choices(j,p)
            c+=sum(self.count(a,p+1) for a in opts[:i])
            j=opts[i]
        assert j==1 and c<self.total
        return c
    def select(self,c):
        assert 0<=c<self.total
        x=[]
        j=self.root
        for p in range(len(self.g.dims)):
            for i,a in enumerate(self.choices(j,p)):
                size=self.count(a,p+1)
                if c<size:
                    x.append(i)
                    j=a
                    break
                c-=size
            else:raise AssertionError()
        assert c==0 and j==1
        return tuple(x)
    def encode(self,x):
        D=observe182(self.g,x,self.g.q)[0]
        rank=self.rank(tuple(s[0] for s in D))
        extra=0
        for i,s in zip(x,D):extra=extra*len(s)+s.index(i)
        return rank,extra
    def decode(self,rank,extra):
        y=self.select(rank)
        D=observe182(self.g,y,self.g.q)[0]
        out=[]
        for s in reversed(D):
            extra,k=divmod(extra,len(s))
            out.append(s[k])
        assert extra==0
        return tuple(reversed(out))
def verify(t,g,k):
    z=Index(g)
    assert z.total==k
    rng=Random(18401)
    residual=[]
    for x in [g.target,*[tuple(rng.randrange(d) for d in g.dims) for _ in range(32)]]:
        i,r=z.encode(x)
        assert z.decode(i,r)==x
        assert direct(g,x)==direct(g,z.select(i))
        residual.append(r)
    for i in [0,k-1,*[rng.randrange(k) for _ in range(32)]]:
        y=z.select(i)
        assert z.encode(y)==(i,0)
    print(t,k,(k-1).bit_length(),(prod(g.dims)-1).bit_length(),residual[0],dict(g.w),flush=True)
if __name__=='__main__':
    evidence=Path(__file__).parent.parent/'classes183'/'first.log'
    ref={s.split()[0]:int(s.split()[2]) for s in evidence.read_text().splitlines() if not s.startswith('graph')}
    for t,refs,f in chain(triples(sys.argv[1:3]),triples174(sys.argv[3:])):
        w=Work()
        try:verify(t,Graph(*model(f),w),ref[t])
        except OverflowError as er:print("abstain",t,er,dict(w),flush=True)
