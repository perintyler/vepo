from quotient184 import *
def cases(args):
    E=Path(__file__).parent
    indices=[(json.loads((E.parent/k/'sources.json').read_bytes()),p) for k,p in zip(['obligations11','search14','history118','transfer139'],args,strict=True)]
    def read(ref):
        for ix,p in indices:
            if ref in ix:return fetch(ix,p,ref)
        raise KeyError(ref)
    for tag,refs in json.loads(Path('research/possibility/order_pairs.json').read_bytes()).items():
        yield tag,[read(r) for r in refs]
def binary(files,w):
    old,new=files
    a=Groups.compile(old,new)
    dims,_,rows,Q=model([old,new,new])
    paths=sorted(old.keys()|new.keys())
    assert [p for p,d in zip(paths,dims) if d>1]==a.paths
    n=len(a.ids)
    owner={a.paths[b.bit_length()-1]:i for i,m in enumerate(a.units) for b in bits(m)}
    grouped={}
    for j,r in rows.items():
        by=defaultdict(list)
        for p,v in sorted(r.items()):by[owner.get(paths[p],n)].append((p,v))
        grouped[j]={p:tuple((tuple((q,v[i][0]) for q,v in vals),union(v[i][1] for q,v in vals)) for i in range(1 if p==n else 2)) for p,vals in by.items()}
    return Graph((2,)*n+(1,),(1,)*n+(0,),grouped,Q,w),a
def number(x):return sum(i<<j for j,i in enumerate(x))
def vector(x,n):return tuple((x>>i)&1 for i in range(n))
class Legal(Index):
    def __init__(self,g,a):
        self.a=a
        self.banned=[]
        super().__init__(g)
        self.raw=self.root
        rules=[]
        for j in a.pred:
            for b in bits(a.pred[j]):
                guard=self.cube(j,b,False)
                rules.append(guard)
        self.legal=1
        for rule in reversed(rules):self.legal=self.d.op(self.legal,rule,False)
        naive=self.d.op(self.raw,self.legal,False)
        self.shortcut=self.count(naive,0)
        self.root=self.legal
        for clause in reversed(self.banned):self.root=self.d.op(self.root,clause,False)
        self.total=self.count(self.root,0)
        self.states=self.count(self.legal,0)
        assert 1<=self.shortcut<=self.total<=min(self.states,self.count(self.raw,0))
    def cube(self,on,off,positive=True):
        if on&off:return int(not positive)
        out=int(positive)
        for b in reversed(list(bits(on|off))):
            other=int(not positive)
            out=self.d.make(b.bit_length()-1,(other,out) if on&b else (out,other))
        return out
    def cut(self,seed,D):
        ones=sum(1<<i for i,d in enumerate(D) if d==(1,))
        zeros=sum(1<<i for i,d in enumerate(D[:-1]) if d==(0,))
        if (ones|zeros).bit_count()==1:self.event=ones
        super().cut(seed,D)
    def exclude(self,D):
        super().exclude(D)
        on=sum(1<<i for i,d in enumerate(D) if d==(1,))
        off=sum(1<<i for i,d in enumerate(D[:-1]) if d==(0,))
        assert self.event&on
        self.banned.append(self.cube(on,off|self.a.succ[self.event],False))
    def use(self,root):
        self.root=root
        self.total=self.count(root,0)
        return self
    def canonical(self,x):
        D=observe182(self.g,x,self.g.q)[0]
        on=sum(1<<i for i,d in enumerate(D) if d==(1,))
        off=sum(1<<i for i,d in enumerate(D[:-1]) if d==(0,))
        need=on|union(self.a.pred[b] for b in bits(on))
        deny=off|union(self.a.succ[b] for b in bits(off))
        assert not need&deny
        return vector(need,len(D)),self.d.op(self.legal,self.cube(need,deny),False)
    def encode(self,x):
        root=self.root
        y,sub=self.canonical(x)
        a=self.rank(y)
        b=self.use(sub).rank(x)
        self.use(root)
        return a,b
    def decode(self,a,b):
        root=self.root
        y=self.select(a)
        z,sub=self.canonical(y)
        assert y==z
        out=self.use(sub).select(b)
        self.use(root)
        return out

def verify185(t,g,a):
    z=Legal(g,a)
    root=z.root
    rng=Random(18501)
    for i in [0,z.states-1,*[rng.randrange(z.states) for _ in range(32)]]:
        x=z.use(z.legal).select(i)
        z.use(root)
        rank,res=z.encode(x)
        y=z.select(rank)
        assert z.decode(rank,res)==x
        assert direct(g,x)==direct(g,y)
        for s in (x,y):
            m=union(mask for bit,mask in zip(s,a.units) if bit)
            assert all(any(bool(m&(1<<(abs(j)-1)))==(j>0) for j in clause) for clause in a.clauses)
    for i in [0,z.total-1,*[rng.randrange(z.total) for _ in range(32)]]:
        assert z.encode(z.select(i))==(i,0)
    print(t,len(a.paths),len(a.ids),len(g.roots),z.states,z.total,z.count(z.raw,0),z.shortcut,dict(g.w),flush=True)
if __name__=='__main__':
    for t,f in cases(sys.argv[1:]):
        w=Work()
        try:verify185(t,*binary(f,w))
        except OverflowError as er:print('abstain',t,er,dict(w),flush=True)
