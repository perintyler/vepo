from candidates import *
class Cap(Limited):
    def add(self,k,v,m):
        super().add(k,v,min(m,{'keybytes':64000000,'keys':250000}.get(k,m)))
class Pair:
    def __init__(self,f,T,w):
        self.d=d=DD(w)
        self.f=f
        need,terms=compact(f,f.U,*compile_rules(f,T,f.U))
        w.add('terms',len(terms)*f.n,40000000)
        order=sorted(bits(f.U),key=lambda b:(-sum(v for (m,i),v in terms.items() if b&m),b))
        self.rank={b:i for i,b in enumerate(order)}
        self.root=build(d,f.U,need,terms,order)
    def mass(self,j,required=0):
        assert not required&j
        d=self.d
        rank=self.rank
        @cache
        def visit(u,v):
            d.w.add('logic',1,500000)
            if not u or not v:return 0
            if u==v==1:return 1
            mask=d.support[u]|d.support[v]
            b=min((d.nodes[t][0] for t in (u,v) if t>1),key=rank.get)
            free=mask&~(b|j|required)
            def child(t,i):
                return d.nodes[t][1+i] if t>1 and d.nodes[t][0]==b else t
            def move(i,h):
                x,y=child(u,i),child(v,h)
                return visit(x,y)<<(free&~(d.support[x]|d.support[y])).bit_count()
            if b==j:return move(0,1)
            if b&required:return move(1,1)
            return move(0,0)+move(1,1)
        v=visit(self.root,self.root)<<(self.f.U&~(d.support[self.root]|j|required)).bit_count()
        visit.cache_clear()
        return v

def run(tag,f,L,allj=False):
    pivots=[j for j in bits(f.U) if allj or min(f.cost(j),f.cost(f.U^j))>=L]
    if not pivots:return
    w=Cap()
    costs=None
    if f.n<=16:
        w.add('terms',(1<<f.n)*(len(f.old)+len(f.new)),40000000)
        costs=[f.cost(x) for x in range(1<<f.n)]
    for T in (L-1,L):
        try:
            p=Pair(f,T,w)
            ms=[]
            for j in pivots:
                val=p.mass(j)
                if costs:
                    assert val==sum(c<=T and costs[x|j]<=T for x,c in enumerate(costs) if not j&x)
                ms.append((j.bit_length(),val))
            print(tag,T,select(f).bit_length(),ms,len(p.d.nodes)-2,dict(w),flush=True)
        except OverflowError as e:
            print(tag,T,'cap',e,dict(w))
            break
    gc.collect()
if __name__=='__main__':
    for tag,f,L in corpus():run(tag,f,L)
