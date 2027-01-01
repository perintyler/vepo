from itertools import product
from math import log,fsum,prod
from collections import defaultdict
def transcript(x,i,r):
    a=[i]
    if x[i]:
        for j in list(range(i+1,len(x)))+list(range(i)):
            a.append(j)
            r-=x[j]
            if not r: break
    return tuple((j,x[j]) for j in a)
def reveal(x,r):
    if not r:return list(range(len(x)))
    order=[]
    for j in reversed(range(len(x))):
        order.append(j)
        r-=x[j]
        if not r: return order+list(range(j))
    return order
def kl(rows,key):
    p=defaultdict(float)
    q=defaultdict(float)
    for x,(a,b) in rows.items():
        k=key(x)
        p[k]+=a
        q[k]+=b
    return fsum(q[k]*log(q[k]/p[k]) for k in q if q[k])
charge=sum(60*n*(1<<n) for n in range(2,9))
assert charge<250000
bad=None
for n in range(2,9):
    rates=[(i+2)/(2*n+5) for i in range(n)]
    words=list(product((0,1),repeat=n))
    raw=[2+sum((j+1)*b for j,b in enumerate(x))**2 for x in words]
    z=sum(raw)
    rows={x:(prod(r if b else 1-r for b,r in zip(x,rates)),a/z) for x,a in zip(words,raw)}
    d=kl(rows,lambda x:x)
    first=kl(rows,lambda x:next((j for j in range(n) if x[j]),None))
    last=kl(rows,lambda x:next((j for j in reversed(range(n)) if x[j]),None))
    roots=sum(kl(rows,lambda x:x[i]) for i in range(n))
    joint=sum(kl(rows,lambda x:transcript(x,i,1)) for i in range(n))
    assert joint<=roots+2*d-first-last+1e-10
    print(n,'ratio',joint/(2*d),'refined upper',(roots+2*d-first-last)/(2*d))
    for x in words:
        pos=[{j:t for t,j in enumerate(reveal(x,r))} for r in range(3)]
        for h in [1,2]:
            load=[[0]*n for r in range(h+1)]
            for i in range(n):
                path=transcript(x,i,h)
                for t,(j,b) in enumerate(path[1:],1):
                    r=0 if i<j else sum(x[i:])
                    assert 0<=r<=h
                    def covers(p):
                        return all(p[k]<p[j] for k,_ in path[:t])
                    assert covers(pos[r])
                    if bad is None and h==2 and not any(covers(p) for p in pos[:2]):
                        bad=x,i,j
                    load[r][j]+=1
            assert max(load[0])<=h and all(max(a)<=1 for a in load[1:])
print('missed by first two strategies for h=2',bad)
assert bad
print('charge',charge)
