from dataclasses import dataclass
from contexts import graph,value,_bits

@dataclass(frozen=True)
class Law:
    s:int=0
    a:int=0
    w:tuple=()
    low:int=0
    high:int=0

    def seal(self):
        return Law(self.s+max(0,self.a),0,tuple(sorted(self.w+(abs(self.a),))),self.low,self.high)
    def add(self,p):
        return Law(self.s+p.s,self.a+p.a,tuple(sorted(self.w+p.w)),self.low|p.low,self.high|p.high)
    def center2(self): return 2*self.s+self.a-sum(self.w)

@dataclass
class Budget:
    mode:str='match'
    states:int=0
    products:int=0
    saved:int=0
    peak:int=0
    tests:int=0
    work:int=0
    packed:int=0
    def ops(self,n):
        if self.work+n>20000000: raise OverflowError('spectrum')
        self.work+=n
    def charge(self,k):
        if getattr(self,k)>={'states':2000000,'products':1000000,'tests':3000000,'saved':50000}[k]:
            raise OverflowError(k)
        setattr(self,k,getattr(self,k)+1)
    def dominates(self,p,q):
        self.charge('tests')
        diff=p.s-q.s+min(0,p.a-q.a)
        if diff<0: return False
        if self.mode=='exactkey': return p.w==q.w
        self.ops(len(p.w))
        if sum(max(0,x-y) for x,y in zip(p.w,q.w))<=diff: return True
        if self.mode!='quantile' or len(p.w)>12: return False
        self.ops(3<<len(p.w))
        def expand(w):
            a=[0]
            for x in w: a+=[v+x for v in a]
            return sorted(a)
        return all(x-y<=diff for x,y in zip(expand(p.w),expand(q.w)))
    def add(self,out,t,p):
        key=t,len(p.w)
        row=out.setdefault(key,[])
        if any(self.dominates(q,p) for q in row): return
        self.charge('saved')
        out[key]=[q for q in row if not self.dominates(p,q)]+[p]
        self.peak=max(self.peak,len(out[key]))
    def count(self,p,t):
        assert not p.a
        k=len(p.w)
        limit=p.s-t
        width=sum(p.w)
        start=max(0,width-limit)
        stop=min(width,limit)
        if start>stop: return 0
        if start==0: return 1<<k
        bits=(width+1)*(k+1)
        if width>30000 or bits>2000000: raise OverflowError('packed')
        self.packed=max(self.packed,bits)
        words=1
        for x in p.w:
            self.ops(1)
            words+=words<<(x*(k+1))
        mask=(1<<(k+1))-1
        self.ops(stop-start+1)
        return sum((words>>(j*(k+1)))&mask for j in range(start,stop+1))

def merge(a,b,direction,budget):
    out={}
    for (t,_),xs in a.items():
        for (u,_),ys in b.items():
            if (t-u)*direction>0: continue
            for x in xs:
                for y in ys:
                    budget.charge('products')
                    budget.add(out,t,x.add(y.seal() if u==1 and t!=1 else y))
    return out

def forest(g,f,off,budget,axis='any'):
    part,arcs,_=graph(g,f,off)
    edges=[[] for _ in part]
    for i,j in arcs:
        edges[i].append((j,1))
        edges[j].append((i,-1))
    seen=set()
    def solve(i,parent):
        if i in seen: raise ValueError('cycle')
        seen.add(i)
        mask=part[i]
        gain=value(mask,g)
        out={(0,0):[Law()],(2,0):[Law(gain,0,(),mask,mask)]}
        if axis!='raw' or mask.bit_count()==1: out[1,0]=[Law(0,gain,(),0,mask)]
        kids=[(solve(j,i),d) for j,d in edges[i] if j!=parent]
        for (_,table),d in sorted(kids,key=lambda x:x[0][0]):
            budget.charge('states')
            if axis=='any':
                out=merge(out,table,d,budget)
            else:
                tmp={}
                for key,row in out.items():
                    use={k:v for k,v in table.items() if key[0]!=1 or k[0]!=1}
                    res=merge({key:row},use,d,budget)
                    for (t,_),ys in res.items():
                        for y in ys: budget.add(tmp,t,y)
                out=tmp
        return 1+sum(x[0][0] for x in kids),out
    roots=[]
    for i in sorted(range(len(part)),key=lambda j:-len(edges[j])):
        if i in seen: continue
        n,table=solve(i,None)
        reduced={}
        for (t,_),row in table.items():
            for x in row: budget.add(reduced,0,x.seal() if t==1 else x)
        roots.append((n,reduced))
    result={(0,0):[Law()]}
    for n,table in sorted(roots,key=lambda x:x[0]):
        result=merge(result,table,0,budget)
    return {k:row for (_,k),row in result.items()}

def choose(profile,t,b):
    best=(0,None)
    for k in sorted(profile,reverse=True):
        if 1<<k<=best[0]: break
        for p in profile[k]:
            if p.center2()<2*t: continue
            count=b.count(p,t)
            if count>best[0]: best=(count,p)
    return best
