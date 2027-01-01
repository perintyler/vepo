from functools import cache
from itertools import product
from lift import lift,spell

def make(n,secret):
    rules=[]
    @cache
    def pair(u,v):
        rules.append((u,v))
        return len(rules)-1
    def chain(*xs):
        v=xs[0]
        for i in xs[1:]:
            v=pair(v,i)
        return v
    @cache
    def expand(i,t,g):
        if i==n:
            if g is not None:
                j,b=g
                g=(j,b^1^secret[j])
            rules.append((t,g))
            return len(rules)-1
        a,b=expand(i+1,'a',g),expand(i+1,'b',g)
        if t=='a':
            return pair(a,b)
        return chain(expand(i+1,'a',(i,0)),b,a,expand(i+1,'b',(i,0)))
    def repeat(i):
        x=pair(expand(i+1,'a',(i,0)),expand(i+1,'b',(i,0)))
        # b-count difference doubles on each lift from 1.
        for _ in range(i-2):
            x=pair(x,x)
        return x
    f,g=lift(2)
    L=chain(*(expand(2,t,r) for t,r in f),*(repeat(i) for i in range(2,n)))
    R=chain(*(expand(2,t,r) for t,r in g))
    return rules,L,R

def evalword(rules,x,full):
    out=[]
    for u,v in rules:
        if type(u)==str:
            w=u if v is None or x[v[0]]==v[1] else ''
            out.append(w if full else len(w))
        else:
            out.append(out[u]+out[v])
    return out

for n in [*range(2,9),16,32,64]:
    secret=tuple(i%2 for i in range(n))
    rules,l,r=make(n,secret)
    assert len(rules)<=20*n*n
    if n<=8:
        A,B=lift(n)
        for x in product((0,1),repeat=n):
            out=evalword(rules,x,True)
            y=[a^b^1 for a,b in zip(x,secret)]
            assert out[l]==spell(A,y) and out[r]==spell(B,y)
            assert (out[l]!=out[r])==(x==secret)
    out=evalword(rules,secret,False)
    assert out[l]==out[r]==2**(n-1)
    print(n,len(rules),out[l])
