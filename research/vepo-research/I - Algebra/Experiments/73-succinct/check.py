from itertools import product,combinations
from collections import Counter
from functools import cache
from random import Random
class Grammar:
    def __init__(self):
        self.rules=[]
    def cat(self,u,v):
        self.rules.append((u,v))
        return len(self.rules)-1
    def clause_pair(self,clauses):
        @cache
        def lift(i,x,g):
            if i==len(clauses):
                return self.cat(x,g)
            a,b=lift(i+1,'a',g),lift(i+1,'b',g)
            if x=='a':
                return self.cat(a,b)
            left,right=lift(i+1,'a',i),lift(i+1,'b',i)
            return self.cat(self.cat(left,b),self.cat(a,right))
        a,b=lift(0,'a',-1),lift(0,'b',-1)
        return self.cat(a,b),self.cat(b,a)
    def eval(self,assignment,clauses=(),length=False):
        out=[]
        for x,y in self.rules:
            if type(x)==int:
                out.append(out[x]+out[y])
            else:
                active=y==-1 or not any(assignment[i]==v for i,v in clauses[y])
                word=x if active else ''
                out.append(len(word) if length else word)
        return out
    def unary(self,c,g):
        p=self.cat('a',g)
        acc=self.cat('',-1)
        while c:
            if c%2:acc=self.cat(acc,p)
            c//=2
            if c:p=self.cat(p,p)
        return acc
def sat(x,F):
    return all(any(x[i]==b for i,b in c) for c in F)
C=Counter()
rng=Random(730)
for n in range(1,6):
    V=list(combinations(range(n),2))
    for i in range(1<<len(V)):
        F=[[(u,1),(v,1)] for j,(u,v) in enumerate(V) if (i>>j)&1]
        H=Grammar()
        a,b=H.clause_pair(F)
        best=n
        vc=n
        for x in product(range(2),repeat=n):
            if len(F)<=6:
                w=H.eval(x,F)
                fail=w[a]!=w[b]
                assert len(w[a])==len(w[b])
            else:
                size=H.eval(x,F,True)
                assert size[a]==size[b]
                w=H.eval(x,F)
                fail=w[a]!=w[b]
            if fail:best=min(best,sum(x))
            if sat(x,F):vc=min(vc,sum(x))
            assert fail==sat(x,F)
            C['vc']+=1
        assert best==vc
        C['graphs']+=1
print('vertex',C,flush=True)
for rep in range(300):
    n=rng.randrange(3,7)
    F=[[(i,rng.randrange(2)) for i in rng.sample(range(n),3)] for _ in range(rng.randrange(1,7))]
    H=Grammar()
    a,b=H.clause_pair(F)
    for x in product(range(2),repeat=n):
        w=H.eval(x,F)
        assert len(w[a])==len(w[b]) and (w[a]!=w[b])==sat(x,F)
        C['sat']+=1
    k=rng.getrandbits(32)
    weights=[rng.getrandbits(32) for _ in range(n)]
    if rep%2:k=sum(weights[::2])
    G=Grammar()
    l=G.cat('',-1)
    for i,u in enumerate(weights):l=G.cat(l,G.unary(u,i))
    r=G.unary(k,-1)
    for x in product(range(2),repeat=n):
        w=G.eval(x,[[(j,0)] for j in range(n)],True)
        assert (w[l]==w[r])==(sum(z*y for z,y in zip(weights,x))==k)
        C['unary']+=1
        C['unary_equal']+=w[l]==w[r]
    assert C['unary']+C['sat']+C['vc']<=100000
print(C)
