import json
from pathlib import Path
from collections import Counter
from products import bits
from order_blocks import Work
from atomic_groups import union
W=Work()
Z=(0,0)
INF=(0,1)
def plus(h,k):return h if h[1]==1 else (h[0]+k,h[1])
def inputs():
    for line in (Path(__file__).parent.parent/'words193'/'second.log').read_text().splitlines():
        if line.startswith("graph "):
            _,t,row=line.split()
            pred,_,rr=json.loads(row)
            yield t,{1<<i:m for i,m in enumerate(pred)},rr
def inverse(pred):
    return {b:sum(i for i,m in pred.items() if b&m) for b in pred}
def orders(pred,succ):
    upper={i:sum(j for j in bits(m) if not m&pred[j]) for i,m in succ.items()}
    lower=inverse(upper)
    g={b:upper[b]|lower[b] for b in pred}
    def choose(m):
        if not m:return []
        c=q=m&-m
        while q:
            b=q&-q
            q^=b
            h=g[b]&m&~c
            q|=h
            c|=h
        if c!=m:return choose(c)+choose(m^c)
        b=max(bits(c),key=lambda j:(g[j]&c).bit_count())
        return [b]+choose(c^b)
    return upper,lower,choose(sum(pred))

class DD:
    def __init__(self,order):
        self.order=order
        self.pos={b:i for i,b in enumerate(order)}
        self.var=[len(order)]*2
        self.edges=[None,None]
        self.high=[0,0]
        self.unique={}
        self.entries=0
    def mk(self,i,ls):
        if ls[0]==ls[1]==ls[2]==ls[3]:return ls[0]
        h=min(c for c,t in ls if t!=1)
        a=tuple(plus(e,-h) for e in ls)
        k=i,a
        if k not in self.unique:
            if len(self.edges)>=175000:raise OverflowError('nodes')
            self.unique[k]=len(self.edges)
            self.edges.append(a)
            self.var.append(i)
            self.high.append(max(c+self.high[t] for c,t in a if t!=1))
        return (h,self.unique[k])
    def cube(self,conditions,value):
        out=value
        for i,mask in sorted(((self.pos[b],m) for b,m in conditions.items()),reverse=True):
            out=self.mk(i,[out if mask>>k&1 else Z for k in range(4)])
        return out
    def add(self,A,B):
        cache={}
        def rec(a,b):
            if a==1 or b==1:return INF
            if not a or not b:return (0,a|b)
            k=a,b
            if k not in cache:
                self.charge()
                i=min(self.var[a],self.var[b])
                ls=[]
                for j in range(4):
                    x,t=self.edges[a][j] if self.var[a]==i else (0,a)
                    y,u=self.edges[b][j] if self.var[b]==i else (0,b)
                    ls.append(plus(rec(t,u),x+y))
                cache[k]=self.mk(i,ls)
            return cache[k]
        return plus(rec(A[1],B[1]),A[0]+B[0])
    def charge(self):
        W.charge('entries',1)
        self.entries+=1
        if self.entries>400000:raise OverflowError("entries")
    def direct(self,upper,lower):
        # k = 2*x+y
        terms=[]
        for b in self.order:
            terms.append(self.cube({b:2,**{j:5 for j in bits(upper[b])}},(1,0)))
            terms.append(self.cube({b:4,**{j:10 for j in bits(lower[b])}},(1,0)))
            for j in bits(upper[b]):
                terms.extend([self.cube({j:12,b:3},INF),self.cube({j:10,b:5},INF)])
        root=Z
        for e in sorted(terms,key=lambda e:self.var[e[1]],reverse=True):
            root=self.add(root,e)
        return root
    def step(self,H,mask,value):
        cache={}
        last=max(self.pos[b] for b in bits(mask))
        def meet(a,b,d):
            # First value or second plus d, with first's legal domain.
            if a==1 or b==1 or self.high[a]<=d:return (0,a)
            i=min(self.var[a],self.var[b])
            if i>last and a==b:return (min(d,0),a)
            k=a,b,d
            if k not in cache:
                self.charge()
                ls=[]
                for j in range(4):
                    q=(value*2+(j&1)) if self.order[i]&mask else j
                    x,t=self.edges[a][j] if self.var[a]==i else (0,a)
                    y,u=self.edges[b][q] if self.var[b]==i else (0,b)
                    ls.append(plus(meet(t,u,d+y-x),x))
                cache[k]=self.mk(i,ls)
            return cache[k]
        return plus(meet(H[1],H[1],1),H[0])
    def evaluate(self,H,x,y):
        c,v=H
        while v>1:
            b=self.order[self.var[v]]
            h,v=self.edges[v][2*bool(b&x)+bool(b&y)]
            c+=h
        return None if v else c
    def histogram(self,H):
        # Propagate counts of unnormalized prefixes. Also count nodes needed
        # if distance values were terminal labels and sharing kept this order.
        levels=[{} for i in range(len(self.order)+1)]
        levels[self.var[H[1]]][H]=4**self.var[H[1]]
        seen=set()
        raw=0
        hist=Counter()
        for i,cur in enumerate(levels):
            for (v,t),n in cur.items():
                if t==0:hist[v]+=n;continue
                seen.add(t)
                raw+=1
                if raw>250000:raise OverflowError('hist')
                W.charge('hist',4)
                for c,u in self.edges[t]:
                    if u==1:continue
                    k=v+c,u
                    dest=levels[self.var[u]]
                    dest[k]=dest.get(k,0)+n*4**(self.var[u]-i-1)
        return len(seen),raw,dict(sorted(hist.items()))
def solve(pred,rev=False):
    succ=inverse(pred)
    up,lo,order=orders(pred,succ)
    if rev:order.reverse()
    d=DD(order)
    H=init=d.direct(up,lo)
    initnodes=len(d.edges)
    moves=[(r|b,v) for v,M in enumerate((succ,pred)) for b,r in M.items()
           if any(r&~(j|succ[j]|pred[j]) for j in bits(r))]
    moves.sort(key=lambda m:-m[0].bit_count())
    for lap in range(len(pred)+1):
        old=H
        for r,v in moves:H=d.step(H,r,v)
        if old==H:break
    else:raise AssertionError()
    return d,H,init,(len(moves),lap+1,initnodes,len(d.edges),d.entries)
