from collections import Counter
from itertools import combinations
from math import factorial,comb,log
units=0
def charge(n):
    global units
    assert units+n<=750000
    units+=n

def partitions(s):
    charge(1)
    if not s:
        yield ()
        return
    for p in combinations(s[1:],2):
        for tail in partitions(tuple(x for x in s[1:] if x not in p)):
            yield ((s[0],*p),)+tail

def classify(g):
    labels={}
    for x in g: labels.setdefault(x%3,x)
    c=set(labels.values())
    for x in g:
        if x not in c:
            j=next((x+k)%3 for k in (1,2) if (x+k)%3 not in labels)
            labels[j]=x
    return sum(j<<(2*x) for j,x in labels.items()),sum(1<<(x*12+y) for x,y in combinations(g,2))

for m in range(2,5):
    n=m*3
    table={g:classify(g) for g in combinations(range(n),3)}
    seen={}
    for gs in partitions(tuple(range(n))):
        charge(m)
        code=sum(table[g][0] for g in gs)
        edges=sum(table[g][1] for g in gs)
        count,mask=seen.get(code,(0,0))
        seen[code]=(count+1,edges|mask)
    hist=Counter()
    for code,(count,mask) in seen.items():
        charge(6*m)
        lanes=[[] for _ in range(3)]
        loss=[0]*3
        for x in range(n):
            j=(code>>(2*x))&3
            lanes[j].append(x)
            loss[j]+=int(j!=x%3)
        assert all(len(s)==m for s in lanes)
        def ok(j):
            def available(i):
                return {x for x in lanes[j] if any(not ((mask>>(min(x,y)*12+max(x,y)))&1) for y in lanes[i])}
            l=available((j+1)%3)
            r=available((j+2)%3)
            return bool(l and r and len(l|r)>=2)
        possible=[ok(j) for j in range(3)]
        if not min(loss): assert not any(possible)
        elif max(loss)>1: assert any(possible)
        hist[not possible[1],not any(possible),not min(loss)]+=count
    total=factorial(n)//(6**m*factorial(m))
    assert sum(hist.values())==total
    assert sum(v for k,v in hist.items() if k[2])==3*total*3**m//comb(n,m)-2*factorial(m)**2
    print(m,total,len(seen),sorted(hist.items()),units)
p=(.5,.125,.125,.125,.125)
rate=-sum(x*log(x) for x in p)+.5*log(6)+.5*log(3)-log(27)+log(3/16)/8
assert rate>log(4/9)
print('base',round(2.718281828459045**rate,7))
print('charged incl replay',2*units)
