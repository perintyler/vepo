from union582 import *
from random import Random
from math import log2
def domains():
    path=Path(__file__).parent.parent/'union582/main.log'
    assert sha256(path.read_bytes()).hexdigest()=='e55381c4902522727d04e7790c7d0c90c2c9b47996c31f351a386cb1dd119452'
    for line in path.read_text().splitlines():
        if not line.startswith('json '):continue
        name,D,F,L,e,S=json.loads(line[5:])
        assert S==[e,e]
        F={int(i):v for i,v in F.items()}
        P={D[k]:sum(1<<(i-pay) for i,b in F.items() if i>=pay and b>>k&1) for k in bits(e)}
        M={D[k]:sum(1<<i for i,b in F.items() if i<pay and b>>k&1) for k in bits(e)}
        yield name,P,M
def blocks(P):
    B=[]
    for j,m in sorted(P.items()):
        if not m:continue
        rows={j}
        kept=[]
        for h,L in B:
            if h&m:
                m|=h
                rows|=L
            else:kept.append((h,L))
        B=kept+[(m,rows)]
    return sorted(B,key=lambda z:min(z[1]))
def join(L):
    h=0
    for m in L:h|=m
    return h
class Image:
    def __init__(self,P,w):
        self.P=P
        self.free={j for j,m in P.items() if not m}
        self.tables=[]
        self.size=1
        self.part=Counter({1<<len(self.free):1})
        self.stats=Counter()
        for h,L in blocks(P):
            A=Counter({0:1})
            mult=Counter(P[j] for j in L)
            for m,k in sorted(mult.items()):
                B=A.copy()
                w.charge('extend',len(A))
                for s,c in A.items():
                    if s|m not in B:w.charge('cells',1,150000)
                    B[s|m]+=c*((1<<k)-1)
                A=B
            assert sum(A.values())==1<<len(L)
            self.size*=len(A)
            self.tables.append((h,sorted(A),dict(A)))
            irreducible=[m for m in mult if join(n for n in mult if n!=m and n&m==n)!=m]
            chain=all(m&n in (m,n) for m in irreducible for n in irreducible)
            self.stats[len(L),len(mult),len(irreducible),len(A),chain]+=1
            part=Counter()
            R=Counter(A.values())
            w.charge('convolve',len(R)*len(self.part),400000)
            for c,n in self.part.items():
                for d,v in R.items():part[c*d]+=n*v
            self.part=part
        assert sum(self.part.values())==self.size
        assert sum(c*n for c,n in self.part.items())==1<<len(P)
    def select(self,k):
        assert 0<=k<self.size
        u=0
        for h,T,A in self.tables:
            k,t=divmod(k,len(T))
            u|=T[t]
        return {j for j,m in self.P.items() if m&u==m}
    def rank(self,S):
        u=join(self.P[j] for j in S)
        k=0
        size=1<<len(self.free)
        for h,T,A in reversed(self.tables):
            k=k*len(T)+T.index(u&h)
            size*=A[u&h]
        return k,size
def main():
    for name,P,M in domains():
        print('case',name,len(P))
        w=Work()
        a=Image(P,w)
        b=Image(M,w)
        print('stats',sorted(a.stats.items()))
        print('size',a.size,log2(a.size),b.size,len(a.part),'free',len(a.free),'minmax multiples',min(a.part),max(a.part))
        r=Random(583)
        samples=[0,1,a.size-1]+[r.randrange(a.size) for _ in range(150)]
        for k in samples:
            S=a.select(k)
            assert a.rank(S)[0]==k
        print('work',dict(w))
if __name__=='__main__':main()
