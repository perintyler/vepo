from collections import Counter
from pathlib import Path
from random import Random
rng=Random(860)
C=Counter()
def test(p,q):
    n=0
    def make(t):
        nonlocal n
        w=[]
        for i,a,b in t:
            w.append((i,list(range(n,n+a)),list(range(n+a,n+a+b))))
            n+=a+b
        return w
    l=make(p)
    r=make(q)
    def emit(row,m):return [x for i,a,b in row for x in (b if m>>i&1 else a)]
    par=list(range(n))
    def find(i):
        while par[i]!=i:
            par[i]=par[par[i]]
            i=par[i]
        return i
    pairs=list(zip(emit(l,15),emit(r,15)))
    if len(pairs)<7:return False
    C['eligible']+=1
    for mask in (14,13,11,7,12,10,9,6,5,3,8,4,2,1,0):
        x,y=emit(l,mask),emit(r,mask)
        assert len(x)==len(y)
        for a,b in zip(x,y):
            par[find(b)]=find(a)
        if not any(find(a)!=find(b) for a,b in pairs):
            C[mask]+=1
            return False
    for a,b in pairs:
        if find(a)!=find(b):break
    def render(w):return ''.join('a' if find(i)==find(a) else 'b' for i in w)
    def code(t):return [(i,render(u),render(v)) for i,u,v in t]
    print('WITNESS',code(l),code(r),flush=True)
    return True
def candidates():
    for s in Path(__file__).with_name('cycles.txt').read_text().splitlines()[:-1]:
        if len(s)!=16:continue
        for i in range(16):
            w=s[i:]+s[:i]
            if all(w[:8].count(t)==2 for t in '0123'):
                yield list(map(int,w[:8])),list(map(int,w[8:][::-1]))
def generate(t,u,d):
    out=[]
    for w in (t,u):
        p=[]
        for i in w:
            v=d[i].pop()
            p.append([i,max(0,-v),max(0,v)])
        out.append(p)
    def weight(p):return sum(g[1] for g in p)
    a,b=out
    p=a if weight(a)<weight(b) else b
    for _ in range(abs(weight(a)-weight(b))):
        g=rng.choice(p)
        g[1]+=1
        g[2]+=1
    return a,b
if __name__=='__main__':
    cases=list(candidates())
    print(len(cases),flush=True)
    for j in range(60000):
        vals=[-4,-3,-2,-1,1,2,3,4]
        x,y=rng.choice(cases)
        d=[]
        for i in range(4):
            a,b,c=rng.choices(vals,k=3)
            if j%2==0:b=-a
            d.append([a+b-c,c,b,a])
        p,q=generate(x,y,d)
        if test(p,q):break
    print(j,C)
