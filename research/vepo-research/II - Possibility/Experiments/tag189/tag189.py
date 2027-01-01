from guard188 import *
def project(index,C):
    d,a=index.d,index.a
    root=index.cube(0,a.universe^C)
    for b in bits(C):
        for p in bits(a.pred[b]&C):
            root=d.op(root,index.cube(b,p,False),False)
    return root

def act(a,x,b,add):
    return (x|b|a.pred[b]) if add else (x&~(b|a.succ[b]))

class Machine:
    def __init__(self,g,a,z,C):
        self.g,self.a,self.z,self.C=g,a,z,C
        self.lang=project(z,C)
        self.total=z.count(self.lang,0)
    def tag(self,x):
        return self.z.use(self.lang).rank(vector(x&self.C,len(self.g.dims)))
    def answer(self,x,Q):
        return observe182(self.g,vector(x,len(self.g.dims)),Q)[1]
    def advance(self,Q,saved,b,add):
        tag,obs=saved
        known=number(self.z.use(self.lang).select(tag))
        assert not known&~self.C
        for j,data in obs.items():
            self.g.w.charge("infer",len(data)+1)
            for p,value in data.items():
                opts=self.g.rows[j][p]
                if value!=opts[0]:
                    assert value==opts[1]
                    known|=1<<p
        x=known|union(self.a.pred[t] for t in bits(known))
        assert x&self.C==number(self.z.use(self.lang).select(tag))
        y=act(self.a,x,b,add)
        return self.tag(y),self.answer(y,Q)

def real(t,g,a,A):
    z=Legal(g,a)
    C=sum(1<<i for i,r in enumerate(A) if r[0]!=r[1])
    E=sum(1<<i for i,r in enumerate(A) if r[0])
    assert z.count(project(z,E),0)==z.total
    full=z.total
    machine=Machine(g,a,z,C)
    upper=[r[1] for r in A if r[0]!=r[1]]
    v,c,m=hit(upper,g.w)
    vals=[]
    for picks in combinations(bits(union(upper)),v):
        q=sum(picks)
        if all(q&h for h in upper):
            visible=sum(1<<i for i,r in enumerate(A) if r[0]&q)
            assert not C&~visible
            vals.append(z.count(project(z,visible),0))
    assert len(vals)==c
    rng=Random(18901)
    change=union(r[0]^r[1] for r in A)
    focus=(change&-change) if change else g.roots[0]
    for Q in [0,focus,union(rng.sample(g.roots,min(10,len(g.roots)))),g.q]:
        x=number(z.use(z.legal).select(rng.randrange(z.states)))
        cache=machine.tag(x),machine.answer(x,Q)
        for k in range(6):
            b=rng.choice(list(a.pred))
            add=bool(rng.randrange(2))
            cache=machine.advance(Q,cache,b,add)
            x=act(a,x,b,add)
            mask=union(a.units[i.bit_length()-1] for i in bits(x))
            assert all(any(bool(mask&(1<<(abs(j)-1)))==(j>0) for j in clause) for clause in a.clauses)
            assert cache==(machine.tag(x),machine.answer(x,Q))
    def width(m):return (m-1).bit_length()
    print(t,C.bit_count(),machine.total,min(vals),full,z.states,*map(width,(machine.total,min(vals),full,z.states)),dict(g.w),flush=True)
if __name__=='__main__':
    for (t,f),(tag,ids,A) in zip(cases(sys.argv[1:]),kernels(),strict=True):
        w=Work()
        try:
            g,a=binary(f,w)
            assert t==tag and ids==g.roots
            real(t,g,a,A)
        except OverflowError as er:print('abstain',t,er,dict(w),flush=True)
