from partition412 import *
from functools import lru_cache
from collections import Counter

class Lim(Counter):
    def add(self,key,n):
        self[key]+=n
        if self[key]>dict(states=200000,table=2000000).get(key,40000000):
            raise OverflowError((key,dict(self)))

def masks(m):
    yield 0
    s=0
    while s!=m:
        s=(s-m)&m
        yield s

class Table:
    def __init__(self,k,a,b,c,L):
        self.k=k
        self.keys=keys=sorted(a|b|c.keys())
        self.index=idx={s:1<<i for i,s in enumerate(keys)}
        self.fixed=fixed=sum(idx[x] for x in a&b)
        self.opt=opts=sum(idx[x] for x in a^b)
        self.queries=q=sum(idx[x] for x in c)
        self.weights=tuple((1<<j,sum(idx[s] for s,w in c.items() if w>>j&1)) for j in range(max(c.values(),default=0).bit_length()))
        self.parts=[]
        self.strategy={}
        for i in range(k):
            g=defaultdict(int)
            for s,v in idx.items():
                g[s[i]]|=v
            self.parts.append(dict(g))
            L.add("index",len(keys))
        self.costs=[]
        for col,g in enumerate(self.parts):
            terms=[]
            for mask in g.values():
                F,O,Q=fixed&mask,opts&mask,q&mask
                if not Q or not (F|O):continue
                L.add("table",1<<O.bit_count())
                tab={}
                for x in masks(O):
                    D=F|x
                    tab[x]=self.dp(D,Q&~D,L)+(k-1)*self.mass(D)
                terms.append((O,tab))
            self.costs.append(terms)

    def mass(self,r):
        return sum(w*(r&m).bit_count() for w,m in self.weights)

    def dp(self,d,r,L):
        if not d or not r:return 0
        key=d,r
        if key in self.strategy:return self.strategy[key][0]
        L.add("states",1)
        todo=[]
        for i,g in enumerate(self.parts):
            L.add("cells",len(g))
            children=[]
            left=0
            for m in g.values():
                if m&d and m&r:
                    children.append((m&d,m&r))
                    left|=m&r
            if not left:
                self.strategy[key]=self.mass(r),i
                return self.strategy[key][0]
            if children!=[key]:
                todo.append((self.mass(left),i,children))
        best=float("inf")
        for low,i,children in sorted(todo):
            if low>=best:break
            v=0
            for x,y in children:
                v+=self.dp(x,y,L)
                if v>=best:break
            if v<best:
                best=v
                which=i
        assert best<float("inf")
        self.strategy[key]=self.mass(r)+best,which
        return self.strategy[key][0]

    def choose(self,d):
        assert d&self.fixed==self.fixed and d&~(self.fixed|self.opt)==0
        if not d:return 0,None
        return min((self.mass(self.queries)+sum(t[d&o] for o,t in terms),i) for i,terms in enumerate(self.costs))

    def test(self,d,s,i):
        assert len(s)==self.k
        r=self.queries&~d
        used=0
        while d and used.bit_count()<self.k:
            if i is None:
                i=self.strategy[d,r][1] if r else next(j for j in range(self.k) if not used>>j&1)
            assert not used>>i&1
            m=self.parts[i].get(s[i],0)
            d&=m
            r&=m
            used|=1<<i
            i=None
        return used.bit_count(),bool(d)

    def replay(self,d,c):
        v,i=self.choose(d)
        z=0
        for s,w in c.items():
            n,h=self.test(d,s,i)
            assert h==bool(d&self.index[s])
            z+=n*w
        assert z==v
        return z

def study(a,b,c):
    L=Lim()
    result=Counter()
    rng=Random(412)
    for k in sorted(a.keys()|b.keys()):
        tab=Table(k,a[k],b[k],c[k],L)
        for j,words in enumerate((a[k],b[k],a[k]&b[k],a[k]|b[k])):
            d=sum(tab.index[s] for s in words)
            result[j]+=tab.replay(d,c[k])
        for j in range(4,8):
            d=tab.fixed|(tab.opt&rng.getrandbits(len(tab.keys)))
            result[j]+=tab.replay(d,c[k])
        if k%10==0:
            print("prefix",k,dict(L))
    print("totals",dict(result),dict(L))
    return result
if __name__=="__main__":
    (a,_),(b,c)=acquire(sys.argv[1])
    study(a,b,c)
