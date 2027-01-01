from itertools import permutations
from random import Random
def coords(s):
    return [[j for j,v in enumerate(s) if (x>>(v//2))%2==v%2] for x in range(16)]
def check(s,t,S,T):
    n=len(s)
    p=list(range(n+len(t)))
    def find(i):
        while i!=p[i]:
            p[i]=p[p[i]]
            i=p[i]
        return i
    for A,B in zip(S[:-1],T[:-1]):
        if len(A)!=len(B):return
        for i,j in zip(A,B):
            p[find(i)]=find(n+j)
    for i,j in zip(S[-1],T[-1]):
        if find(i)!=find(n+j):
            color=lambda k:'a' if find(k)==find(i) else 'b'
            print('hit',s,t,''.join(map(color,range(n))),''.join(map(color,range(n,n+len(t)))))
            for a,b in zip(S,T):
                print(''.join(map(color,a)),''.join(color(n+k) for k in b))
            raise SystemExit

rng=Random(711)
for n in range(100000):
    s=list(range(8))+rng.choices(range(8),k=rng.randrange(0,11))
    rng.shuffle(s)
    t=rng.sample(s,len(s))
    for i in range(rng.randrange(4)):
        a=rng.choice([j for j in range(4) if 2*j in t and 2*j+1 in t])
        b=rng.randrange(4)
        k=t.index(2*a)
        l=t.index(2*a+1)
        t[k],t[l]=2*b,2*b+1
    check(s,t,coords(s),coords(t))
print('end',n+1)
