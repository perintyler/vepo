from itertools import product
from fractions import Fraction as F
from functools import cache
count=0
def tick(v):
    global count
    count+=v
    assert count<69000
def k(h,multi):
    return (4*(h+1)**2-1).bit_length() if multi else 1
def layout(h,b,multi):
    g=[]
    def job():
        i=len(g)
        g.append([{i-1:1}] if i else [])
        return i
    def build(t):
        if t==0:return job()
        entry=[job() for _ in range(k(t,multi))]
        for _ in range(b):end=build(t-1)
        g.append([{r:0,end:1} for r in entry])
        return len(g)-1
    build(h)
    return g
def height(g):
    @cache
    def solve(j,zero,one):
        ans=1
        for p in g[j]:
            tick(len(p)+1)
            z,o=(sum(1<<i for i,v in p.items() if v==a) for a in (0,1))
            if z&one or o&zero:continue
            for i in p:
                mask=(1<<i)-1
                ans=max(ans,1+solve(i,(zero|z)&mask,(one|o)&mask))
        return ans
    return max(solve(j,0,0) for j in range(len(g)))
def span(g,x):
    finish=[]
    for guards in g:
        tick(1+len(guards))
        r=0
        for p in guards:
            a=[finish[i] for i in p if x[i]!=p[i]]
            r=max(r,min(a) if a else max(finish[i] for i in p))
        finish.append(1+r)
    return finish[-1],max(finish)
for multi,b in [(False,2),(False,4),(False,8),(True,2)]:
    e=F(1)
    for h in range(1,4 if multi else 2):
        if b**h>1024:break
        g=layout(h,b,multi)
        n=len(g)
        s=k(h,multi)
        e=s+1+(1-F(1,2**s))*b*e
        H=height(g)
        assert H<=2+2*sum(b*(k(t,multi)+1) for t in range(1,h+1))
        assert span(g,[0]*n)==(n,n)
        if n<=10:
            a=[span(g,x) for x in product((0,1),repeat=n)]
            assert sum(v[0] for v in a)==2**n*e
            print('exact',multi,b,h,n,e,F(sum(v[1] for v in a),2**n))
        print('layout',multi,b,h,n,H,float(e/n))
print('charged',count)
