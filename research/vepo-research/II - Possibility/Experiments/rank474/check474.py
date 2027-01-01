from rank474 import *
from itertools import product
class Lazy(Dictionary):
    def compile_root(self,col):return []
    def direct(self,d):
        return [(self.n-1)*self.weight(d)+sum(self.negative_cost(d&p,self.sample&p&~d) for p in col.values()) for col in self.columns]
L=Work()
rng=Random(474)
count=0
for n in range(1,7):
    words=list(map(''.join,product('ab',repeat=n)))
    for _ in range(12):
        def part():return set(rng.sample(words,rng.randrange(1+min(3,len(words)))))
        D=[(part(),part()) for _ in range(5)]
        f,C=discover(D,set(),L)
        lo={s.encode() for s in f}
        hi=lo|{s.encode() for s in C}
        if not hi:continue
        c={s.encode():rng.randint(1,7) for s in words if rng.randrange(2)}
        t=Lazy(n,lo,hi,c,L)
        M=make(t,C,L)
        choice=select(M,L)
        viable=set(range(1,1<<n))
        for x in range(32):
            d=t.encode(s.encode() for s in assemble(D,set(),x))
            assert d==keys(t,M.logic,x)
            v=[sum(u[x&m] for m,u in terms) for terms in M.roots]
            assert v==t.direct(d)
            hit=sum(1<<i for i,w in enumerate(v) if w==min(v))
            viable={a for a in viable if a&hit}
            count+=1
        sizes=[sum(len(set(tab.values())) for b,m,k,tab in row) for row in M.details]
        assert sum(1<<i for i in choice) in viable
        assert sum(sizes[i] for i in choice)==min(sum(sizes[i] for i in range(n) if a>>i&1) for a in viable)
print(count,dict(L))
