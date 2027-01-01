from core706 import Solver,ids
from order_blocks import Work

Z=(0,0)
U=(1,0)
INF=10**9
def shift(a,t):
    return (a[0],a[1]+t) if a[0] else Z

class Map:
    def __init__(self,order):
        self.w=Work()
        self.order=list(order)
        self.pos={v:i for i,v in enumerate(order)}
        assert len(self.pos)==len(self.order)
        self.nodes=[None,None]
        self.unique={}
        self.sizes=[0,1]
        self.memo={}
    def top(self,a):
        return self.nodes[a[0]][0] if a[0]>=2 else INF
    def split(self,a,i):
        if self.top(a)>i:return a,Z
        j,l,h=self.nodes[a[0]]
        assert j==i
        return shift(l,a[1]),shift(h,a[1])
    def make(self,i,l,h):
        if not h[0]:return l
        assert i<min(self.top(l),self.top(h))
        t=min(l[1],h[1]) if l[0] else h[1]
        node=(i,shift(l,-t),shift(h,-t))
        if node not in self.unique:
            self.w.charge('nodes',1,40000)
            self.unique[node]=len(self.nodes)
            self.nodes.append(node)
            self.sizes.append(self.sizes[l[0]]+self.sizes[h[0]])
        return self.unique[node],t
    def singleton(self,m,f):
        ans=shift(U,f)
        for j in sorted((self.pos[i] for i in ids(m)),reverse=True):
            ans=self.make(j,Z,ans)
        return ans
    def op(self,tag,a,b=Z,depth=0):
        if depth>400:raise OverflowError('depth')
        self.w.charge('op',1)
        if not a[0]:return b if tag=='min' else Z
        if tag=='reduce':
            if a[0]==1:return a
            offset=a[1]
            a=shift(a,-offset)
        elif tag=='mul':
            if not b[0]:return Z
            if a[0]==1:return shift(b,a[1])
            if b[0]==1:return shift(a,b[1])
            offset=a[1]+b[1]
            a,b=(a[0],0),(b[0],0)
        else:
            if not b[0]:return a
            if tag=='min' and a[0]==b[0]:return (a[0],min(a[1],b[1]))
            if tag=='cut' and a[0]==b[0] and b[1]<=a[1]:return Z
            if a[0]==b[0]==1:
                assert tag=='cut'
                return a
            offset=min(a[1],b[1])
            a,b=shift(a,-offset),shift(b,-offset)
        if tag in ('mul','min') and a>b:a,b=b,a
        key=tag,a,b
        if key in self.memo:return shift(self.memo[key],offset)
        i=min(self.top(a),self.top(b))
        a0,a1=self.split(a,i)
        b0,b1=self.split(b,i)
        d=depth+1
        if tag=='min':
            l=self.op(tag,a0,b0,d)
            h=self.op(tag,a1,b1,d)
        elif tag=='mul':
            assert not (a1[0] and b1[0])
            l=self.op(tag,a0,b0,d)
            h=self.op(tag,a1,b0,d) if a1[0] else self.op(tag,a0,b1,d)
        elif tag=='reduce':
            l=self.op(tag,a0,Z,d)
            h=self.op('cut',self.op(tag,a1,Z,d),l,d)
        else:
            assert tag=='cut'
            l=self.op(tag,a0,b0,d)
            h=self.op(tag,self.op(tag,a1,b0,d),b1,d)
        self.w.charge("memo",1,80000)
        self.memo[key]=result=self.make(i,l,h)
        return shift(result,offset)
    def compile(self,root):
        seen={}
        def visit(t,depth):
            if depth>400:raise OverflowError('source')
            if t in seen:return seen[t]
            self.w.charge('visit',1,150000)
            if t.kind=='leaf':v=U
            elif t.kind=='shift':
                v=self.op('mul',self.singleton(t.delta,t.fee[2]),visit(t.children[0],depth+1))
            elif t.kind=='or':
                v=Z
                for child in t.children:v=self.op('min',v,visit(child,depth+1))
                v=self.op('reduce',v)
            else:
                v=U
                for child in t.children:v=self.op('mul',v,visit(child,depth+1))
            seen[t]=v
            return v
        return visit(root,0) if root else Z
    def live(self,v):
        stack=[v[0]]
        seen=set()
        while stack:
            n=stack.pop()
            if n>=2 and n not in seen:
                seen.add(n)
                i,l,h=self.nodes[n]
                stack.extend([l[0],h[0]])
        return len(seen)
    def select(self,v,k):
        assert 0<=k<self.sizes[v[0]]
        mask=0
        while v[0]!=1:
            i=self.top(v)
            l,h=self.split(v,i)
            n=self.sizes[l[0]]
            if k<n:v=l
            else:
                k-=n
                v=h
                mask|=1<<self.order[i]
        return mask,v[1]
    def rank(self,v,m):
        k=0
        while v[0]>=2:
            i=self.top(v)
            bit=1<<self.order[i]
            l,h=self.split(v,i)
            if m&bit:
                m^=bit
                k+=self.sizes[l[0]]
                v=h
            else:v=l
        assert not m and v[0]==1
        return k,v[1]

