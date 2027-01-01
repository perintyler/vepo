from collections import Counter
from indexer import load
from guarded_reach import Diagram,digit,union,labels
from products import bits
from route_bounds import direct
from random import Random
tags=['402','513','604','615','021']

class Family:
    def __init__(self,tag=None,fixture=None):
        if fixture is None:
            _,_,g,m,n=load(tag)
        else:g,m,n=fixture
        self.g,self.m,self.n=g,m,n
        self.d=Diagram(n)
        self.U=(1<<n)-1
        self.a=direct(self,g,m,0)
        self.b=direct(self,g,m,self.U)
        self.old,self.new=Counter(),Counter()
        self.total=0
        for a,b in zip(self.a,self.b):
            if not (a or b):continue
            assert a&b
            self.total+=1
            self.old[a]+=1
            self.new[b]+=1
    def cost(self,x):
        return self.total-sum(v for a,v in self.old.items() if not a&x)-sum(v for b,v in self.new.items() if not b&~x)
    def concrete(self,x):
        y=direct(self,self.g,self.m,x)
        return sum(bool(row&x and row&~x) for row in y)
    def may(self):
        self.d.charge(sum(map(len,self.g)))
        return direct(self,[[(i,0) for i,v in row] for row in self.g],self.m,0)

def test():
    f=Family(fixture=([[(1,-1)],[]],[1,2],2))
    assert [f.cost(x) for x in range(4)]==[0,0,1,0]
    rng=Random(11201)
    for n in range(2,7):
        for _ in range(24):
            m=[rng.randrange(1<<n) for _ in range(5)]
            g=[]
            for v in m:
                guards=[0]+[i*s for i in labels(v) for s in (-1,1)]
                g.append([(rng.randrange(5),rng.choice(guards)) for _ in range(3)])
            f=Family(fixture=(g,m,n))
            for x in range(1<<n):
                assert f.cost(x)==f.concrete(x)

def analyze(tag):
    f=Family(tag)
    terms=[a for row in (f.old,f.new) for a in row if a.bit_count()>1]
    rng=Random(11202)
    may=f.may()
    samples=[b for b in bits(f.U)][:8]+[f.U^b for b in bits(f.U)][:8]+[rng.getrandbits(f.n) for _ in range(8)]
    deltas=[]
    for x in samples:
        exact=f.concrete(x)
        assert f.cost(x)==exact
        deltas.append(sum(bool(v&x and v&~x) for v in may)-exact)
    assert min(deltas)>=0
    print(tag,f.total,len(f.old),len(f.new),len(terms),max(a.bit_count() for a in terms),len(set(terms)),sum(deltas),max(deltas),f.d.visits)
    print('widths',[(w,sum(a.bit_count()>=w for a in terms)) for w in (2,5,10,20,30,40,50,80,100)])
    for order in [list(bits(f.U)),sorted(bits(f.U),key=lambda b:-sum(bool(b&a) for a in terms))]:
        left=0
        widths=[]
        for b in order:
            left|=b
            widths.append(sum(bool(a&left and a&~left) for a in terms))
        print('cross',max(widths))
if __name__=='__main__':
    test()
    for tag in tags:analyze(tag)
