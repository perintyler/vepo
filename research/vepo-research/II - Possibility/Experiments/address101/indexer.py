from guarded_reach import *
from dictionary_proof import FIXED,ONES,B_NAMES,M,F
from dictionaries import Path,json
from collections import Counter
from random import Random
base=Path(__file__).resolve().parent.parent

def load(tag):
    spec=json.loads((Path(__import__('dictionaries').__file__).with_suffix('.json')).read_bytes())[tag]
    graph=json.loads((base/f'moment88/{tag}.json').read_bytes())
    _,rows,var=json.loads((base/f'whole87/{tag}B.json').read_bytes())
    rows.sort()
    return spec,{v[0].encode():i for i,v in enumerate(rows)},graph,[v[1] for v in rows],len(var)

def ev(d,node,x):
    while node>1:
        i,l,h=d.nodes[node]
        node=h if x&digit(i) else l
    return node
def mask(d,terms,x):
    return sum(ev(d,v,x)<<j for j,v in enumerate(terms))

class Index:
    def __init__(self,d,node):
        self.d=d
        self.node=node
        self.counts={0:0,1:1}
        self.total=self.count(node,1)
    def count(self,u,i):
        j,l,h=self.d.nodes[u]
        if u not in self.counts:
            self.counts[u]=self.count(l,j+1)+self.count(h,j+1)
        return self.counts[u]<<(j-i)
    def branch(self,u,i):
        j,l,h=self.d.nodes[u]
        return (l,h) if i==j else (u,u)
    def rank(self,x):
        if not 0<=x<1<<self.d.n:raise ValueError
        rank=0
        u=self.node
        for i in range(1,self.d.n+1):
            l,h=self.branch(u,i)
            if digit(i)&x:rank+=self.count(l,i+1);u=h
            else:u=l
        if not u:raise ValueError
        return rank
    def read(self,k):
        if not 0<=k<self.total:raise IndexError
        x=0
        u=self.node
        for i in range(1,self.d.n+1):
            l,h=self.branch(u,i)
            count=self.count(l,i+1)
            if k<count:u=l
            else:
                u=h
                k-=count
                x|=digit(i)
        assert u==1 and k==0
        return x
def canonical(d,terms,guard=1):
    for i in range(d.n,0,-1):
        if terms[i-1]!=1:
            guard=d.apply(guard,d.apply(terms[i-1],d.literal(-i),True))
    return Index(d,guard)
class Dictionary:
    def __init__(self,tag):
        spec,self.ids,self.g,self.m,n=load(tag)
        self.d=d=Diagram(n)
        self.forms={digit(int(i)):v for i,v in spec['rows'].items()}
        self.A,_=d.reveals(self.ids[b'main'],self.g,self.m)
        self.primary=canonical(d,self.A)
        assert self.primary.total==d.moment(self.A)
        self.cells=None
        self.size=self.primary.total
        if tag=='021':
            h=clamp(d,self.g,FIXED|digit(133),ONES|digit(133))
            a,_=d.reveals(self.ids[b'main'],h,self.m)
            b,_=d.reveals(self.ids[B_NAMES[0]],h,self.m)
            same=d.cube(FIXED,ONES)
            self.J=[0 if digit(i)&(M|F) else v for i,v in enumerate(a,1)]
            for i,(x,y) in enumerate(zip(a,b),1):
                if not digit(i)&(M|F) and x!=y:
                    assert x==1
                    same=d.apply(same,y)
            self.cells=canonical(d,self.J,same)
            self.size+=2*self.cells.total
        assert self.size==spec['expected']
    def fill(self,x,seen):
        y=sum(b for b,r in self.forms.items() if (x&r).bit_count()%2)
        if self.cells:
            v=bool(x&digit(60)&seen)^bool(x&digit(84) and not x&digit(15))
            if v:y^=digit(104)
        return y
    def anchor(self,k):
        if k<self.primary.total:
            x=self.primary.read(k)
            seen=mask(self.d,self.A,x)
            return x|(self.fill(x,seen)&~seen)
        j,u=divmod(k-self.primary.total,2)
        if not self.cells:raise IndexError
        x=self.cells.read(j)
        parity=(self.fill(x,mask(self.d,self.J,x))&M).bit_count()%2
        return x|digit(133)|(u*digit(104))|((parity^u)*digit(121))
    def address(self,x):
        if x<0 or x>=1<<self.d.n:raise ValueError
        seen=mask(self.d,self.A,x)
        j=self.primary.rank(x&seen)
        if self.anchor(j)==x:return j
        if self.cells:
            z=x&mask(self.d,self.J,x)
            j=self.primary.total+2*self.cells.rank(z)+int(bool(x&digit(104)))
            if self.anchor(j)==x:return j
        raise ValueError
if __name__=='__main__':
    rng=Random(10101)
    for tag in ['021','402','513','604','615']:
        try:t=Dictionary(tag)
        except OverflowError as exc:print(tag,'abstain',exc);continue
        sample=[0,t.primary.total-1,t.size-1]+[rng.randrange(t.size) for _ in range(128)]
        if t.cells:sample.extend(t.primary.total+j for j in [0]+[rng.randrange(2*t.cells.total) for _ in range(128)])
        for j in sample:
            x=t.anchor(j)
            assert t.address(x)==j
        print(tag,t.size,'primary',len(t.primary.counts),'extra',len(t.cells.counts) if t.cells else 0,'work',len(t.d.nodes),len(t.d.ops),t.d.visits,'samples',len(sample))
