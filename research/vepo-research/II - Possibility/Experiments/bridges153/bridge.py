from eventdp import *
from functools import cache
from math import inf

class Bridge:
    def __init__(self,U,A,B,w):
        assert all(m and not m&~U and v>0 for m,v in A+B)
        if len(A)+len(B)>14:raise OverflowError('events')
        self.U,self.A,self.B,self.w=U,A,B,w
        self.Q=Q=1<<(len(A)+len(B))
        self.end=Q-1
        charge(w,'masks',Q,4000000)
        op=[0]*Q
        cl=[0]*Q
        price=[0]*Q
        for i,(m,v) in enumerate(A):
            op[1<<i]=m
            price[1<<i]=v
        for i,(m,v) in enumerate(B,len(A)):
            cl[1<<i]=m
            price[1<<i]=-v
        for k in range(1,Q):
            b=k&-k
            if k!=b:
                op[k]=op[k^b]|op[b]
                cl[k]=cl[k^b]|cl[b]
                price[k]=price[k^b]+price[b]
        self.op,self.cl,self.price=op,cl,price
        self.valid=[not cl[k]&op[self.end^k] for k in range(Q)]
        self.eligible=[U&~(cl[k]|op[self.end^k]) for k in range(Q)]
    def peak(self):
        a=[inf]*self.Q
        a[0]=0
        for t in range(1,self.Q):
            if not self.valid[t]:continue
            s=t
            while s:
                s=(s-1)&t
                charge(self.w,'links',1)
                gap=t^s
                if a[s]<a[t] and (self.op[gap]&self.cl[gap]).bit_count()<=1:
                    a[t]=max(a[s],self.price[t])
        return a[-1]
    def solve(self,P):
        if P<max(0,self.price[-1]):return inf,None
        d={}
        def visit(s,t):
            if (s,t) in d:return d[s,t][0]
            charge(self.w,'intervals',1,1000000)
            left=max(s,0)
            gap=min(t,self.end)^left
            need=(self.U if s<0 else self.op[gap])&(self.U if t==self.Q else self.cl[gap])
            best=(inf,None)
            if not need:best=0,None
            else:
                one=not need&(need-1)
                k=gap
                while True:
                    j=left|k
                    charge(self.w,'splits',1)
                    if s!=j!=t and self.valid[j]:
                        placed=self.eligible[j]&need
                        cost=self.price[j]*placed.bit_count()
                        if one:
                            if placed and cost<best[0]:best=cost,(j,placed,True)
                        elif self.price[j]<=P:
                            score1=visit(s,j)
                            if score1!=inf:
                                value=score1+cost+visit(j,t)
                                if value<best[0]:best=value,(j,placed,False)
                    if not k:break
                    k=(k-1)&gap
            d[s,t]=best
            return best[0]
        def decode(s,t):
            r=d[s,t][1]
            if r:
                j,mask,leaf=r
                if not leaf:yield from decode(s,j)
                yield from bits(mask)
                if not leaf:yield from decode(j,t)
        try:
            ans=visit(-1,self.Q)
            if ans==inf:return ans,None
            seq=list(decode(-1,self.Q))
            assert sorted(seq)==list(bits(self.U))
            curve=[score(x,self.A,self.B) for x in accumulate(seq,or_,initial=0)]
            assert max(curve)<=P and sum(curve)==ans-sum(v for m,v in self.B)
            return sum(curve),seq
        finally:d.clear()

def compare(n,A,B,w,brute=False):
    U=(1<<n)-1
    G=Bridge(U,A,B,w)
    P=G.peak()
    c=[score(x,A,B) for x in range(1<<n)]
    p=[0]
    for x in range(1,U+1):
        p.append(max(c[x],min(p[x^j] for j in bits(x))))
    assert P==p[-1]
    Z=G.solve(P)[0]
    if brute:
        assert (P,Z)==min((max(v),sum(v)) for q in permutations(bits(U)) for v in [[c[x] for x in accumulate(q,or_,initial=0)]])
    for L in set((P-1,P,P+1,max(c))):
        a=[0 if L>=0 else inf]
        for x in range(1,U+1):
            a.append(c[x]+min(a[x^j] for j in bits(x)) if c[x]<=L else inf)
        got=Z if L==P else G.solve(L)[0]
        assert got==a[-1],(n,A,B,L,got,a[-1])
    w['cases']+=1
    w['subsets']+=len(c)
    return P,Z
def run():
    rng=Random(15301)
    w=Counter()
    for n in range(1,9):
        for k in range(36 if n<7 else 8):
            A,B=[[(rng.randint(1,(1<<n)-1),rng.randrange(1,9)) for _ in range(rng.randint(0,4))] for _ in range(2)]
            compare(n,A,B,w,True)
    print('random',w)
    for n in [2,3,4]:
        for x in range(1,1<<n):
            for y in range(1,1<<n):
                compare(n,[(x,1)],[(y,1)],w)
    for n in [1,2,3]:
        print('full',n,compare(n,[((1<<n)-1,1)],[((1<<n)-1,1)],w))
    print('combined',w)
    for n in (40,151,1000):
        w=Counter()
        x=(1<<n)-1
        masks=[rng.getrandbits(n) for i in range(12)]
        a,b=[[(masks[i+k]|(1<<i),v) for i,v in enumerate([4,2,7,3,5,6])] for k in (0,6)]
        G=Bridge(x,a,b,w)
        p=G.peak()
        print(n,p,G.solve(p)[0],w)
if __name__=='__main__':run()
