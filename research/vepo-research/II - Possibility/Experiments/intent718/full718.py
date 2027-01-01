from effect_compile import encode,EffectFamily
from effect_diagram import EffectDiagram,EMPTY,UNIT,shift
from lift_constraints import components,restrict
from order_blocks import Work
from repair_rules import holds,labels,valid
from attached_rules import TRUE
from collections import Counter
from math import prod
from bisect import bisect_right

def exact(args,w):
    x,B,F,D,K=args
    rows,mismatch,effects,old=encode(*args,w)
    extra=set()
    for flag,j in effects.items():
        terms={-abs(t) if holds(x,t) else abs(t) for t in K[j][1] if t!=TRUE}
        if max(terms)<0:extra.add(frozenset({-flag}|{-t for t in terms}))
        else:extra.update(frozenset((-flag,t)) for t in terms)
    w.charge("reverse",sum(map(len,extra)),2000000)
    return rows|extra,mismatch,effects

class Full:
    def __init__(self,args):
        self.w=Work()
        self.z=EffectDiagram()
        self.memo={}
        self.args=args
        rows,self.cost,self.flags=exact(args,self.w)
        units={t for row in rows if len(row)==1 for t in row}
        s=None if frozenset() in rows else restrict(rows,units,self.w)
        self.parts=[]
        self.roots=[EMPTY]
        if s is None:return
        fixed,tail=s
        self.parts=list(components(tail,self.w))
        self.roots=[self.leaf(fixed)]
    def compile(self):
        for part in self.parts:self.roots.append(self.visit(part,0))
        self.total=prod(self.z.sizes[n] for n,h in self.roots)
    def leaf(self,fixed):
        return self.z.singleton([self.flags[i] for i in fixed if i in self.flags],len(self.cost & fixed))
    def visit(self,rows,depth):
        if depth>400:raise OverflowError("depth")
        if not rows:return UNIT
        if rows in self.memo:return self.memo[rows]
        self.w.charge("states",1,150000)
        self.w.charge("cells",sum(map(len,rows)),2000000)
        parts=list(components(rows,self.w))
        if len(parts)>1:
            r=UNIT
            for part in parts:
                r=self.z.product(r,self.visit(part,depth+1))
                if not r[0]:break
        else:
            freq=Counter(abs(t) for row in rows for t in row)
            if self.flags.keys().isdisjoint(freq) and all(min(row)<0 for row in rows):r=UNIT
            else:
                pivot=min(freq,key=lambda i:(-freq[i],i))
                r=EMPTY
                for t in (pivot,-pivot):
                    s=restrict(rows,{t},self.w)
                    if s is not None:
                        fixed,tail=s
                        edge=self.z.product(self.leaf(fixed),self.visit(tail,depth+1))
                        r=self.z._apply("min",r,edge,0)
        self.memo[rows]=r
        return r
    def domains(self):
        self.dom=[]
        self.all=set()
        for root in self.roots:
            d={self.z.nodes[n][0] for n in self.z.reachable(root)}
            assert not self.all & d
            self.all.update(d)
            self.dom.append(d)
    def globalize(self,roots):
        r=UNIT
        for a in sorted(roots,key=self.z.top,reverse=True):
            r=self.z.product(a,r)
        return r
    def constrain(self,yes,no,reduce=True):
        z=self.z
        if not yes<=self.all or yes&no:return [EMPTY]
        result=[]
        for root,d in zip(self.roots,self.dom,strict=True):
            must=sorted(yes&d)
            value={0:EMPTY,1:UNIT}
            def child(edge):
                k=bisect_right(must,i)
                if k<len(must) and must[k]<z.top(edge):return EMPTY
                return shift(value[edge[0]],edge[1])
            for node in sorted(z.reachable(root)):
                self.w.charge("restrict",1)
                i,l,h=z.nodes[node]
                value[node]=z.make(i,EMPTY if i in yes else child(l),EMPTY if i in no else child(h))
            a=shift(value[root[0]],root[1])
            if not a[0]:return [EMPTY]
            if reduce:a=z._apply("reduce",a,EMPTY,0)
            if a!=UNIT:result.append(a)
        return result
