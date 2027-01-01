from order_blocks import Work
from lift_constraints import components,restrict
from math import prod
from collections import Counter
class Meter(Work):
    def charge(self,key,n,limit=12000000):
        super().charge(key,n,min(limit,200000 if key in ['pairs','archive','literals','cells','branches'] else 12000000))

class Count:
    def __init__(self,V,F):
        self.w=Meter()
        self.memo={}
        self.root=self.branch(frozenset(V),frozenset(map(frozenset,F)),set(),0)
    def branch(self,V,F,pins,d):
        w=self.w
        if d>250:raise OverflowError('depth')
        if frozenset() in F:return
        return self.reduce(V,F,pins,d)
    def reduce(self,V,F,pins,d):
        w=self.w
        units=pins|{t for r in F if len(r)==1 for t in r}
        fixed=set()
        while units:
            if any(-t in units or -t in fixed for t in units):return
            fixed.update(units)
            neg={-t for t in units}
            out=set()
            for r in F:
                w.charge('reduce',len(r))
                if not r.isdisjoint(units):continue
                e=r-neg
                if not e:return
                out.add(e)
            F=frozenset(out)
            units={t for r in F if len(r)==1 for t in r}
        parts=[]
        active=set(map(abs,fixed))
        for rows in components(F,w):
            variables=frozenset(abs(t) for r in rows for t in r)
            active.update(variables)
            v=self.node(variables,rows,d)
            if v is None:return
            parts.append(v)
        assert active<=V
        free=sorted(V-active)
        w.charge('cells',len(fixed)+len(free)+len(parts))
        return prod(v[0] for v in parts)<<len(free),fixed,free,parts
    def node(self,V,F,d):
        w=self.w
        if F in self.memo:return self.memo[F]
        w.charge('nodes',1,20000)
        w.charge('cells',sum(map(len,F)))
        freq=Counter(abs(i) for r in F for i in r)
        choice=min(V,key=lambda t:(-freq[t],t))
        w.charge('branches',2)
        children=[self.branch(V,F,{i},d+1) for i in [-choice,choice]]
        size=sum(c[0] for c in children if c)
        self.memo[F]=v=(size,choice,children) if size else None
        return v
    def select(self,i):
        def visit(node,j):
            count,fixed,free,parts=node
            assert 0<=j<count
            x={abs(t):t>0 for t in fixed}
            for n,t,children in parts:
                j,k=divmod(j,n)
                a=children[0][0] if children[0] else 0
                x.update(visit(children[k>=a],k if k<a else k-a))
            x.update({v:bool(j>>k&1) for k,v in enumerate(free)})
            return x
        return visit(self.root,i)
    def rank(self,x):
        def visit(node):
            count,fixed,free,parts=node
            assert all(x[abs(t)]==(t>0) for t in fixed)
            j=sum(1<<k for k,v in enumerate(free) if x[v])
            for n,t,children in reversed(parts):
                k=visit(children[x[t]])
                if x[t] and children[0]:k+=children[0][0]
                j=j*n+k
            return j
        return visit(self.root)
