from itertools import product
from fractions import Fraction as F
from random import Random
rng=Random(276)
def targets(n,s):
    return [t for t in range(n) if all(h//4<=t%h<3*h//4 for h in s)]
def offsets(s):return product(*(range((h//8 or 1)+1) for h in s))
cases=[(8,[8],0),(16,[4,16],0),(8,[8]*3,0),(32,[8,32,32],80),(32,[8,32,32,32],40)]
cap=sum(len(targets(n,s))*len(list(offsets(s)))*(sample or (n+1)**(len(s)+1)) for n,s,sample in cases)+sum(range(1,81))
print('cap',cap)
assert cap<=450000
cost=0
for m in range(2,82):
    for k in range(1,m):
        D=F(2*k-m+1,2**(k+1)-1)
        if D>0 and 2**(k-1)*D<=1 and (k==m-1 or 2**k*D>=1):break
    y=[min(1,2**j*D) for j in range(m-1)]
    x=sum(y)+D
    assert m-x==1+sum(y)
    for j in range(m-1):
        cost+=1
        assert 2*y[j]+sum(y[j+1:])<=x
        assert x+sum(y[:j])-y[j]<=sum(y) or y[j]==1
    if m<=12:print('exponent',m,k,D,m-x)

def word(n,s,t,u,bit):
    m=len(s)+1
    labels=[];cnt=[0]*m
    for c in range(n):
        types=[0]+list(reversed(range(1,m)))
        if bit and c==t:types[:2]=types[1::-1]
        for i in types:
            r=1
            if i and c//s[i-1]==t//s[i-1]:
                h=s[i-1];v=u[i-1]
                if c%h<v:r=2
                if h-1-c%h in range(0,2*v,2):r=0
            for _ in range(r):
                labels.append((i,cnt[i]));cnt[i]+=1
    assert cnt==[n]*m
    result=[[x for x in labels if x[0]<=j] for j in range(1,m)]
    pos={x:i for i,x in enumerate(labels)}
    for i in range(m):
        assert max(pos[i,j]-pos[i,j-1] for j in range(1,n))<=8*m
    return result,pos
def first(w,q):
    prev=None
    for x in w:
        if x[1]>=q[x[0]]:prev=x
        elif prev is not None:return prev,x

def boundary(q,s,n):
    for j,h in enumerate(s,2):
        z=q[:j]
        for k in range(h,n,h):
            if min(z)<k<max(z):return (z.index(min(z)),k-1),(z.index(max(z)),k)
def simple(data,q):
    return next((v for w in data[0] if (v:=first(w,q))),None)
for n,s,sample in cases:
    m=len(s)+1
    baseline=word(n,s,0,[0]*len(s),False)
    special=set()
    different=0
    for t,u in product(targets(n,s),offsets(s)):
        data=[word(n,s,t,u,b) for b in (0,1)]
        labels=[x[0][-1] for x in data]
        cut=next(i for i,(x,y) in enumerate(zip(*labels)) if x!=y)
        for bit in (0,1):
            key=tuple(sum(x[0]==i for x in labels[bit][:cut+1]) for i in range(m))
            assert key==tuple([t+1-bit]+[t+v for v in u[:-1]]+[t+u[-1]+bit])
            special.add(key)
        queries=product(range(n+1),repeat=m) if not sample else [
            tuple(rng.randint(0,n) for i in range(m)) for _ in range(sample)]
        for q in queries:
            cost+=1;assert cost<=cap
            cross=boundary(q,s,n)
            if cross:
                x,y=cross
                assert all(0<pos[y]-pos[x]<=8*m for _,pos in data)
                continue
            exposed=False
            for j,h in enumerate(s,1):
                start=(t//h)*h
                if (all(start<=v<=start+h for v in q[:j+1])
                    and (j==1 or first(baseline[0][j-2],q) is None)):
                    exposed=True
                    for l in range(j+1,m):
                        low=(t//s[l-1])*s[l-1]
                        assert low<=q[l]<=low+s[l-1]
            base=simple(baseline,q)
            if not exposed:
                assert all(simple(w,q)==base for w in data)
            pair=[simple(d,q) for d in data]
            if pair[0]!=pair[1]:
                different+=1
                assert exposed
                if None not in pair:
                    # A joint violation exists at span at most two by collapsing
                    # the single swapped pair in the common order.
                    assert any(x[1]>=q[x[0]] and y[1]<q[y[0]] and 0<data[1][1][y]-data[1][1][x]<=2
                               for gap in (1,2) for x,y in zip(labels[0],labels[0][gap:]))
    print('layers',n,s,'separators',len(special),'raw differences',different)
print('count',cost)
