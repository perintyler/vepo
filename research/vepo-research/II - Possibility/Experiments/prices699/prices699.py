from index698 import *
from collections import defaultdict
from itertools import product
def minus(a,b):return tuple(i-j for i,j in zip(a,b))
def plus(a,b):return tuple(i+j for i,j in zip(a,b))
def normal(costs):
    z=min(costs)
    return tuple(sorted(minus(c,z) for c in costs)),z
def collect(ix):
    groups=defaultdict(list)
    for j,i in enumerate(ix.U):
        p,_,n=ix.p.chunks[ix.opts[i][1]]
        groups[p].append((j,n))
    return sorted(groups.values(),key=lambda g:(sum(n for j,n in g),g))
def add(T,steps,w):
    nxt=defaultdict(int)
    for (a,c),bits in T.items():
        for (x,b,z),_ in steps:
            w.charge('shifts',1)
            w.charge('words',(bits.bit_length()+b+63)//64)
            nxt[a+x,c+z]|=bits<<b
    w.charge('packed',sum(i.bit_length() for i in nxt.values()),100000000)
    return dict(nxt)
def read(T,q):
    a,b,c=q
    return b>=0 and bool((T.get((a,c),0)>>b)&1)
def recover(T,steps,q):
    for cost,index in steps:
        prev=minus(q,cost)
        if read(T,prev):return prev,index
    raise ValueError
class Prices:
    def __init__(self,ix):
        self.ix=ix
        self.w=w=Work()
        self.tables=[{(0,0):1}]
        self.steps=[]
        for g in collect(ix):
            if len(g)>14:raise OverflowError('path alternatives')
            w.charge('sparse',1<<len(g),2000000)
            choices=[((int(bool(s)),sum(n for j,n in s),len(s)),sum(1<<j for j,n in s)) for s in subsets(g)]
            self.steps.append(choices)
            self.tables.append(add(self.tables[-1],choices,w))
        groups=defaultdict(list)
        for k in range(71):
            s,t=normal({c for c,d in ix.select(k,w)})
            groups[s].append((t,k))
        self.data={}
        self.size=0
        self.cache={}
        for s,steps in sorted(groups.items()):
            key=tuple(sorted(set(t for t,k in steps)))
            if key not in self.cache:self.cache[key]=add(self.tables[-1],[(t,None) for t in key],w)
            table=self.cache[key]
            n=sum(i.bit_count() for i in table.values())
            self.size+=n
            self.data[s]=(n,steps,table)
    def rank(self,costs):
        shape,(a,b,c)=normal(costs)
        index=0
        for s,(n,steps,T) in self.data.items():
            if s!=shape:index+=n;continue
            if not read(T,(a,b,c)):raise ValueError
            for pair,bits in sorted(T.items()):
                if pair<(a,c):index+=bits.bit_count()
                elif pair==(a,c):return index+(bits&((1<<b)-1)).bit_count()
        raise ValueError
    def select(self,index):
        if type(index)!=int or not 0<=index<self.size:raise ValueError
        for s,(n,steps,T) in self.data.items():
            if n<=index:index-=n;continue
            for (a,c),bits in sorted(T.items()):
                count=bits.bit_count()
                if count<=index:index-=count;continue
                lo,hi=0,bits.bit_length()
                while lo+1<hi:
                    mid=(lo+hi)//2
                    if (bits&((1<<mid)-1)).bit_count()<=index:lo=mid
                    else:hi=mid
                q=(a,lo,c)
                assert read(T,q)
                costs=frozenset(plus(t,q) for t in s)
                target,k=recover(self.tables[-1],steps,q)
                for prev,options in reversed(list(zip(self.tables,self.steps))):
                    target,mask=recover(prev,options,target)
                    k+=71*mask
                assert target==(0,0,0)
                return costs,k
        raise AssertionError
def test(ix):
    P=Prices(ix)
    print('groups',list(map(len,collect(ix))),len(P.data),len(P.cache),Counter(n for n,t,T in P.data.values()))
    print('count',P.size,sum(t.bit_count() for t in P.tables[-1].values()),dict(P.w))
    rng=Random(699)
    w=Work()
    for k in [0,1,P.size-1]+[rng.randrange(P.size) for _ in range(500)]:
        costs,r=P.select(k)
        assert P.rank(costs)==k and {c for c,d in ix.select(r,w)}==costs
        if k in [0,P.size-1]:print('price',k,r,sorted(costs))
    for k in range(500):
        key=rng.randrange(ix.size)
        costs={c for c,d in ix.select(key,w)}
        assert P.select(P.rank(costs))[0]==costs
    print('checks',dict(w))
if __name__=='__main__':test(Index(*join()))
