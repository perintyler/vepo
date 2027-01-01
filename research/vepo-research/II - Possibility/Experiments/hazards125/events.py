from fast import *
from itertools import permutations,combinations
hard=['513','604','615','021']
class Gates(DD):
    def __init__(self,f,L,x,w):
        super().__init__(w)
        need,terms=compact(f,x,*compile_rules(f,L,x))
        self.order=sorted(bits(x),key=lambda b:(-sum(w for (m,i),w in terms.items() if m&b),b))
        self.rank={b:i for i,b in enumerate(self.order)}
        self.u=build(self,x,need,terms,self.order)
        self.x=x
        self.mem={}
        assert self.whole[self.u] and f.cost(x)<=L
        self.H=sum(j for j in bits(x) if f.cost(x^j)>f.cost(x))
    def op(self,k,u,v=0):
        if k in ['&','|']:
            if u>v:u,v=v,u
            if u==v:return v
            if u<2:return (v if u else 0) if k=='&' else (1 if u else v)
        elif u<2:return 1-u if k=='!' else u
        if k in (0,1) and not self.support[u]&v:return u
        key=k,u,v
        if key in self.mem:return self.mem[key]
        self.w.add('logic',1,600000)
        b,l,h=self.nodes[u]
        if k=='D':
            high=self.op('D',h)
            ans=self.make(b,self.op('|',self.op('D',l),high),high)
        elif k=='!':ans=self.make(b,self.op(k,l),self.op(k,h))
        elif k in (0,1):
            ans=(l,h)[k] if b==v else self.make(b,self.op(k,l,v),self.op(k,h,v))
        else:
            a,p,q=self.nodes[v]
            if self.rank[a]<self.rank[b]:b,l,h=a,u,u
            elif b!=a:p=q=v
            ans=self.make(b,self.op(k,l,p),self.op(k,h,q))
        self.mem[key]=ans
        return ans
    def events(self):
        self.event={j:self.op('&',self.op(1,self.u,j),self.op('!',self.op(0,self.u,j))) for j in bits(self.H)}
    def words(self,root=1,prefix=(),left=None):
        if left==None:left=self.H
        self.w.add('words',1,150000)
        yield prefix
        if left:
            down=self.op('D',root)
            for j in bits(left):
                node=self.op('&',self.op(1,down,j),self.event[j])
                if node:
                    post=self.op('&',node,self.make(j,1,0))
                    yield from self.words(post,prefix+(j,),left^j)
def data(tag):
    f,_,L=get(tag)
    (b,rel,c),=boundary(f,plan(tag),L,Counter())
    lo,avoid,*_=rel
    hi=f.U^avoid
    assert sum(c)==1<<(hi^lo).bit_count()
    assert exact(orientations(f)[1],L,0,f.U^(lo|b),Counter())
    return f,L,lo,hi
def tiny():
    rng=Random(12501)
    for n in range(2,8):
        for _ in range(8):
            m=[rng.randrange(1<<n) for i in range(6)]
            g=[]
            for v in m:
                guards=[0]+[j*s for j in labels(v) for s in (-1,1)]
                g.append([(rng.randrange(6),rng.choice(guards)) for _ in range(2)])
            f=Family(fixture=(g,m,n))
            L=rng.randrange(f.total+1)
            yield f,L,f.U,f.U
def oracle(f,L,x):
    ctr=Counter()
    for order in permutations(bits(x)):
        t=x
        ups=[]
        for j in order:
            if f.cost(t)<=L<f.cost(t^j):ups.append(j)
            t^=j
        for r in range(len(ups)+1):ctr.update(combinations(ups,r))
    return ctr
if __name__=='__main__':
    for f,L,lo,x in tiny():
        d=Gates(f,L,x,Limited())
        d.events()
        assert set(d.words())==set(oracle(f,L,x))
    for tag in hard:
        f,L,lo,x=data(tag)
        w=Limited()
        try:
            d=Gates(f,L,x,w)
            d.events()
            print(tag,'H',list(labels(d.H)),'free',list(labels(x^lo)),'events',[(j.bit_length(),d.support[u].bit_count()) for j,u in d.event.items()],w,flush=True)
            print(tag,Counter(map(len,d.words())),w,flush=True)
        except OverflowError as ex:print(tag,ex,w,flush=True)
        del d
        gc.collect()
