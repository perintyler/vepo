import ast,sys
from pathlib import Path
study=Path(__file__).resolve().parent
old=study.parent/'sensitivity18'
sys.path.insert(0,str(old))
from bounded import Manager,Stop,Circuit,source,simplify,support
from closure import ranked

def setup(n,f,seq=None):
    bits=range(1,n+1)
    reach={i:{i} for i in bits}
    for x,y in f: reach[-x].add(y)
    for k in bits:
        for i in bits:
            if k in reach[i]: reach[i]|=reach[k]
    rep={x:min(i for i in reach[x] if x in reach[i]) for x in bits}
    pos={i:[x for x in bits if rep[x]==i] for i in sorted(set(rep.values()))}
    reduced,_,_=simplify(f,(),set(bits))
    seq=(seq or [])+[x for x in pos if not seq or x not in seq]
    order=[v for i in seq for v in pos[i]]
    assert sorted(order)==list(bits)
    manager=Manager(order)
    seq=[i for i in seq if i in support(reduced) or len(pos[i])>1]
    def single(f):
        c=Circuit()
        root=c.compile(f)
        root=c.product([root]+[c.both(i) for i in seq if i not in support(f)])
        val={1:(0,0)}
        for k,(op,i,j) in enumerate(c.nodes[2:],2):
            if op=='lit':
                val[k]=(0,0)
                if i>0:
                    for v in pos[i]:
                        val[k]=manager.apply('+',val[k],manager.node(manager.level[v],(-1,0),(1,0)))
            else: val[k]=manager.apply('+' if op=='*' else 'max',val[i],val[j])
        return val[root]
    root=single(reduced)[1]
    manager.memo.clear()
    manager.table.clear()
    return manager,root,reach,set(order)-{j for i in seq for j in pos[i]}

class Membership:
    def __init__(self,m):
        self.m=m
        self.n=len(m.level)
        self.nodes=[(self.n,i,i) for i in (0,1)]
        self.mass=[0,1<<self.n]
        self.table={}
        self.memo={}
        self.calls=0
        self.limit=2_000_000
        self.flushes=0
    def node(self,k,x,y):
        if x==y: return x
        key=k,x,y
        if key not in self.table:
            if len(self.table)>=100000: raise Stop("nodes")
            self.table[key]=len(self.nodes)
            self.nodes.append(key)
            self.mass.append((self.mass[x]+self.mass[y])//2)
        return self.table[key]
    def remember(self,key,result):
        if len(self.memo)>=100000:
            self.memo.clear()
            self.flushes+=1
        self.memo[key]=result
        return result
    def tick(self):
        if self.calls>=self.limit: raise Stop("calls")
        self.calls+=1
    def compare(self,i,j,d,force):
        self.tick()
        m=self.m
        k=min(m.nodes[i][0],m.nodes[j][0])
        force=force>>k<<k
        if i==j and not force: return int(d>0)
        if d+m.bounds[i][0]>m.bounds[j][1]: return 1
        if d+m.bounds[i][1]<=m.bounds[j][0]: return 0
        key=(i,j,d,force)
        if key in self.memo: return self.memo[key]
        (a,l),(b,h)=m.expand(k,i)
        (x,p),(y,q)=m.expand(k,j)
        if force>>k&1: y,q=x,p
        lo=self.compare(l,p,d+a-x,force)
        hi=self.compare(h,q,d+b-y,force)
        return self.remember(key,self.node(k,lo,hi))
    def join(self,op,a,b):
        self.tick()
        if op=='or':
            if a==b or not b or a==1: return a
            if not a or b==1: return b
        elif op=='diff':
            if a==b or not a or b==1: return 0
            if not b: return a
        elif op=='both':
            if a==b or b==1 or not a: return self.mass[a]
            if a==1 or not b: return self.mass[b]
        else: raise ValueError(op)
        if op!='diff' and a>b: a,b=b,a
        key=(op,a,b)
        if key in self.memo: return self.memo[key]
        k,x,y=self.nodes[a]
        h,v,w=self.nodes[b]
        if k<h: v=w=b
        if k>h: x=y=a
        l=self.join(op,x,v)
        r=self.join(op,y,w)
        ans=(l+r)//2 if op=='both' else self.node(min(k,h),l,r)
        return self.remember(key,ans)
    def derive(self,root,reach,free,method):
        out={}
        for i in reach:
            if i in free:
                out[i]=self.node(self.m.level[i],0,1)
                continue
            force=1<<self.m.level[i]
            if method=='cone':
                force=sum(1<<self.m.level[t] for t in reach if i in reach[t])
            out[i]=self.compare(root,root,0,force)
        if method=='single':
            for i in reach:
                for j in sorted(reach[i]-{i}):
                    out[j]=self.join('or',out[i],out[j])
        return out
    def winner(self,out,mask):
        order=list(self.m.level)
        def bit(v):
            while v>=2:
                k,x,y=self.nodes[v]
                v=y if mask>>(order[k]-1)&1 else x
            return v
        return sum(bit(v)<<(i-1) for i,v in out.items())

def data():
    n,r,e=source(sys.argv[1])
    row=next(x for x in (old/'layout.txt').read_text().splitlines() if x.startswith('layout file'))
    return n,r,e,ast.literal_eval(row[row.index('['):])[::-1]

if __name__=='__main__':
    n,r,e,seq=data()
    m,root,reach,free=setup(n,r,seq)
    print('score',len(m.nodes),m.calls,root)
    for method in ['single','cone']:
        b=Membership(m)
        try:
            out=b.derive(root,reach,free,method)
            print(method,'ok',len(b.table),b.calls,b.flushes)
        except Stop as ex: print(method,'stop',ex,len(b.table),b.calls,b.flushes)
