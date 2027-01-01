from effect_compile import EffectFamily
from effect_diagram import EffectDiagram,EMPTY,UNIT
from effect_prices import EffectPrices
from image_front import signed,ImageFront
from order_blocks import Work
from collections import Counter
from repair_rules import labels

class Locked(EffectPrices):
    def __init__(self,L,*args,**kwargs):
        self.L=L
        super().__init__(*args,**kwargs)
    def _arcs(self,key):
        for j,t,c in super()._arcs(key):
            if j not in self.L:yield j,t,c

class Fail:
    def __init__(self,family):
        self.unique={}
        self.nodes=[None,None]
        self.memo={}
        self.w=Work()
        dd=family.diagram
        bad={0:1,1:0}
        for n in sorted(dd.reachable(family.root)):
            i,l,h=dd.nodes[n]
            a,b=bad[l[0]],bad[h[0]]
            bad[n]=self.make(i,self.both(a,b),a)
        self.root=bad[family.root[0]]
        self.live=set()
        todo=[self.root]
        while todo:
            n=todo.pop()
            if n<2 or n in self.live:continue
            self.live.add(n)
            todo.extend(self.nodes[n][1:])
        self.variables=sorted({self.nodes[n][0] for n in self.live})
    def make(self,i,l,h):
        if l==h:return l
        key=(i,l,h)
        if key not in self.unique:
            self.w.charge("node",1,40000)
            self.unique[key]=len(self.nodes)
            self.nodes.append(key)
        return self.unique[key]
    def both(self,a,b,depth=0):
        if depth>400:raise OverflowError("depth")
        self.w.charge("apply",1)
        if b<a:a,b=b,a
        if a==0 or a==b:return a
        if a==1:return b
        if (a,b) in self.memo:return self.memo[a,b]
        self.w.charge("memo",1,80000)
        i,l,h=self.nodes[a]
        j,u,v=self.nodes[b]
        if i<j:u=v=b
        if j<i:l=h=a
        self.memo[a,b]=r=self.make(min(i,j),self.both(l,u,depth+1),self.both(h,v,depth+1))
        return r
    def check(self,L):
        node=self.root
        while node>=2:
            i,l,h=self.nodes[node]
            node=h if i in L else l
        return bool(node)
    def successes(self,a,b):
        # each variable locked independently with probability a/b
        assert 0<=a<=b and b>0
        m=len(self.variables)
        pos={v:j for j,v in enumerate(self.variables)}
        index={0:m,1:m}
        good={0:1,1:0}
        if m>400:raise OverflowError("support")
        for node in sorted(self.live):
            i,l,h=self.nodes[node]
            k=index[node]=pos[i]
            good[node]=(b-a)*good[l]*b**(index[l]-k-1)+a*good[h]*b**(index[h]-k-1)
        return good[self.root],b**m
    def blockers(self):
        z=EffectDiagram()
        value={0:EMPTY,1:UNIT}
        for node in sorted(self.live):
            i,l,h=self.nodes[node]
            value[node]=z.choice(value[l],z.make(i,EMPTY,value[h]))
        return z,value[self.root]
    def histogram(self,z,root):
        h={0:Counter(),1:Counter({0:1})}
        for node in sorted(z.reachable(root)):
            i,l,r=z.nodes[node]
            self.w.charge("cells",len(h[l[0]])+len(h[r[0]]),2000000)
            h[node]=h[l[0]]+Counter({k+1:n for k,n in h[r[0]].items()})
        return dict(sorted(h[root[0]].items()))

def direct(args,L):
    x,B,F,D,K=args
    terms={j:K[j][1] for j in L}
    pins=signed(terms,labels(x,terms))
    return ImageFront(x,B,set(F)|pins,D,K)
