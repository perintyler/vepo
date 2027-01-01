from support455 import *
from priority451 import eligible
from collections import Counter,defaultdict
from math import inf

class Cap(Exception):pass
class Table(dict):
    def __missing__(self,k):
        if len(self)>=200000:raise Cap("table")
        self[k]=v=len(self)+1
        return v

class Graph:
    def __init__(self,t,R,L,keep):
        self.L=L
        D={b:[] for b in bits(t.optional)}
        for i in keep:
            free=t.optional
            for m,tab in R[i]:
                free^=m
                for b in bits(m):
                    L.charge("marginals",len(tab)//2)
                    D[b].extend(tab[x|b][0]-tab[x][0] for x in subsets(m^b))
            for b in bits(free):D[b].append(0)
        order=sorted(D,key=lambda b:(min(D[b])-max(D[b]),b))
        self.rank={b:i for i,b in enumerate(order)}
        self.order=order
        self.price={b:sorted(v)[len(v)//2] for b,v in D.items()}
        self.ev=Table()
        self.bounds=[(0,0,0)]
        self.fact=[None]
        self.candidates={}
        for i in keep:
            for sign in (-1,1):
                f=e=0
                parts=[]
                free=t.optional
                for m,tab in R[i]+[(b,{0:(0,0,0),b:(0,0,0)}) for b in bits(t.optional^reduce(or_,(m for m,_ in R[i]),0))]:
                    assert m&free==m
                    free^=m
                    a,c,p=self.encode(sorted(bits(m),key=self.rank.get),tab,0,sign)
                    f+=a
                    e+=c
                    if p:parts.append(p)
                assert not free
                self.candidates[i,sign]=(f,e,tuple(parts))
        self.mt=Table()
        self.node=[None]
        self.level=[len(order)]
    def encode(self,vs,tab,x,sign):
        if not vs:
            p,o,h=tab[x]
            return sign*p,h-p if sign<0 else p-o,0
        b=vs[0]
        a,c,l=self.encode(vs[1:],tab,x,sign)
        f,e,r=self.encode(vs[1:],tab,x|b,sign)
        df,de=f-a-sign*self.price[b],e-c
        if l==r and df==de==0:return a,c,l
        spec=self.rank[b],l,df,de,r
        v=self.ev[spec]
        if v==len(self.fact):
            self.fact.append(spec)
            u,w,z=self.bounds[l]
            p,q,s=self.bounds[r]
            self.bounds.append((min(u,p+df),max(w,q+df),max(z,s+de-df)))
        return a,c,v
    def mk(self,b,x,y):
        if x==y:return x
        k=b,x,y
        v=self.mt[k]
        if v==len(self.node):
            self.node.append(k)
            self.level.append(b)
        return v
    def pair(self,i,j):
        a,c,u=self.candidates[i,-1]
        d,g,v=self.candidates[j,1]
        cut=int(i>j)
        memo=defaultdict(list)
        saved=terms=0
        def rec(f,e,parts):
            nonlocal saved,terms
            self.L.charge("parts",len(parts)+1)
            lo=hi=z=0
            b=len(self.rank)
            for p in parts:
                x,y,w=self.bounds[p]
                lo+=x
                hi+=y
                z+=w
                b=min(b,self.fact[p][0])
            if f+hi<cut:return -inf,cut-hi-1,0
            lb=max(cut-lo,e+z)
            if f>=lb:return lb,inf,-1
            if not parts:return f,f,~(e-f)
            key=e,parts
            for x,y,w in memo[key]:
                self.L.charge("matches",1)
                if x<=f<=y:return x,y,w
            left=[]
            right=[]
            df=de=0
            for p in parts:
                k,l,h,jump,r=self.fact[p]
                if k==b:
                    df+=h
                    de+=jump
                    if l:left.append(l)
                    if r:right.append(r)
                else:
                    left.append(p)
                    right.append(p)
            x,y,l=rec(f,e,tuple(sorted(left)))
            p,q,r=rec(f+df,e+de,tuple(sorted(right)))
            item=max(x,p-df),min(y,q-df),self.mk(b,l,r)
            assert item[0]<=f<=item[1]
            saved+=1
            terms+=1+len(parts)
            if saved>200000 or terms>2000000:raise Cap("intervals")
            memo[key].append(item)
            return item
        try:return rec(a+d,c+g,tuple(sorted(u+v)))[2]
        finally:
            self.L.charge("saved",saved)
            memo.clear()

    def combine(self,x,y):
        memo={}
        def visit(a,b):
            if a==0 or b==0:return 0
            if a==-1 or a==b:return b
            if b==-1:return a
            if a<0 and b<0:return min(a,b)
            if (a,b) in memo:return memo[a,b]
            self.L.charge("join",1)
            level=min(self.level[max(a,0)],self.level[max(b,0)])
            def split(t):
                return self.node[t][1:] if t>0 and self.level[t]==level else (t,t)
            l,r=split(a)
            p,q=split(b)
            v=self.mk(level,visit(l,p),visit(r,q))
            if len(memo)>=200000:raise Cap("apply")
            memo[a,b]=v
            return v
        try:return visit(x,y)
        finally:memo.clear()

    def hist(self,v):
        def depth(v):return self.level[max(v,0)]
        weight=Counter({v:1<<depth(v)})
        seen=set()
        stack=[v]
        while stack:
            u=stack.pop()
            if u<=0 or u in seen:continue
            seen.add(u)
            stack.extend(self.node[u][1:])
        for u in sorted(seen,reverse=True):
            self.L.charge("count",1)
            for k in self.node[u][1:]:weight[k]+=weight[u]<<(depth(k)-depth(u)-1)
        return Counter({~k:c for k,c in weight.items() if k<0}),len(seen)

def count(t,R,L,verbose=False):
    P,O,H=live(t,R,L)
    A=eligible(P,t.optional,set(),L)
    B=eligible(O,t.optional,set(),L)
    keep=sorted(set(A+B))
    G=Graph(t,R,L,keep)
    totals=Counter()
    try:
        for i in A:
            if H[i]==P[i]:continue
            root=-1
            for j in sorted(keep,key=lambda k:(k==i,P.get(k,O.get(k)).get(0,0),k)):
                root=G.combine(root,G.pair(i,j))
                if not root:break
            h,s=G.hist(root)
            if verbose:print("root",t.n,i,s,len(G.mt),sum(h.values()),sum(h.values())-h[0],max(h,default=0),flush=True)
            h.pop(0,None)
            totals.update(h)
    finally:
        L.charge("nodes",len(G.mt))
        L.charge("edges",len(G.ev))
    totals[0]=(1<<t.optional.bit_count())-sum(totals.values())
    assert totals[0]>=0
    return totals

def show(t,R,L):
    h=count(t,R,L,True)
    print("result",t.n,sorted(h.items()),flush=True)
    return max(h)
if __name__=="__main__":solve(show)
