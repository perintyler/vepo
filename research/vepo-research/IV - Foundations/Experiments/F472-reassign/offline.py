from itertools import combinations
from collections import Counter
units=0
def charge(n=1):
    global units
    assert units+n<=600000
    units+=n

def tail(n):
    return (0,4,5 if n==5 else 8)[n%3]
def groups(n):
    start=n-tail(n)
    for g in range(0,start,3):
        yield tuple(tuple(3*g+3*e+i for e in range(3) if e!=i)+(3*g+4*i,) for i in range(3))
    base=3*start
    if tail(n)==4:
        yield tuple(tuple(base+x for x in row) for row in ((3,6,9),(1,7,10),(2,5,8),(0,4,11)))
    if tail(n) in (5,8):
        sched=('012 304 314 423 012' if tail(n)==5 else '012 102 013 342 345 467 576 657')
        count=Counter()
        block=[]
        for row in sched.split():
            files=[]
            for e in map(int,row):
                files.append(base+3*e+count[e])
                count[e]+=1
            block.append(tuple(files))
        yield tuple(block[:4])
        yield tuple(block[4:])

def records(n):
    rows=[]
    pairs=set()
    for block in groups(n):
        for i,j in combinations(range(len(block)),2):
            a,b=block[i][j-1],block[j][i]
            assert a//3!=b//3
            pairs.add(tuple(sorted((a,b))))
        rows.extend(block)
    assert len(rows)==n and sorted(sum(rows,()))==list(range(3*n))
    assert len(set(sum(tuple(pairs),())))==2*len(pairs)
    assert all(len({v//3 for v in row})==3 for row in rows)
    return rows,pairs

from functools import cache
from itertools import permutations,product
for n in (5,8):
    old,p=records(n-1)
    mid,q=records(n)
    new,r=records(n+1)
    def owner(rows):
        return {x:i for i,t in enumerate(rows) for x in t}
    a,b,c=map(owner,(old,mid,new))
    @cache
    def opts(e,rows):
        prefs=[]
        for order in permutations(range(3*e,3*e+3)):
            charge()
            x=sum(a.get(v)!=j and v in a for v,j in zip(order,rows))
            y=sum(c[v]!=j for v,j in zip(order,rows))
            prefs.append((x+y,x,y,order))
        d=min(z[0] for z in prefs)
        return tuple(z for z in prefs if z[0]==d)
    minimum=6*n
    independent=[3*n,3*n]
    together=6*n
    hits=[]
    for perm in permutations(range(n)):
        charge()
        x=sum(v in a and perm[b[v]] not in [a[w] for w in range(3*(v//3),3*(v//3)+3)] for v in b)
        y=sum(perm[b[v]] not in [c[w] for w in range(3*(v//3),3*(v//3)+3)] for v in b)
        independent=list(map(min,independent,(x,y)))
        together=min(together,x+y)
        if x+y>minimum:continue
        choices=[opts(e,tuple(perm[b[j]] for j in range(3*e,3*e+3))) for e in range(n)]
        d=sum(v[0][0] for v in choices)
        if d<minimum:hits=[]
        if d<=minimum:
            minimum=d
            hits.append((perm,choices))
    print(n,independent,together,minimum,len(hits),units,flush=True)
    best=None
    for perm,choices in hits:
        for selected in product(*choices):
            charge()
            x=sum(z[1] for z in selected)
            y=sum(z[2] for z in selected)
            files=sum((z[3] for z in selected),())
            links={tuple(sorted((files[i],files[j]))) for i,j in q}
            churn=len(links^p)+len(links^r)
            rank=(max(x,y),churn,x,y,perm,files)
            if best is None or rank<best:best=rank
    m,churn,x,y,perm,files=best
    dest={files[i]:perm[j] for i,j in b.items()}
    assert sum(dest[i]!=j for i,j in a.items())==x
    assert sum(dest[i]!=c[i] for i in dest)==y
    print(best,'pre files',perm,'physical group rows',sorted((perm[j],tuple(files[v] for v in row)) for j,row in enumerate(mid)))
print('charged incl replay',2*units)
