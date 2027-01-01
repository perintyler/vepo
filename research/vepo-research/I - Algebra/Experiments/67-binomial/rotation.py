from binary_normal import normalize_binary
from random import Random
from collections import Counter

def slow(stages,c):
    row=[]
    for g in stages:
        row.append(g)
        j=len(row)-1
        while j and len(row[j-1])==2:
            a=row[j-1][1]
            b=row[j][-1]
            if len(row[j])==1 and a[0]==b:
                row[j-1],row[j]=row[j],('',a[1:]+b)
                c['slides']+=1
            elif len(row[j])==2 and len(a)>len(b) and a+b==b+a:
                row[j-1],row[j]=row[j],row[j-1]
                c['swaps']+=1
            else:
                break
            j-=1
    return tuple(frozenset(map(tuple,g)) for g in row)
rng=Random(670)
c=Counter()
for _ in range(1000):
    row=[(rng.choice('ab'),) if rng.random()<.45 else
         ('',rng.choice(['a','b','ab','ba','aab','bab'])*rng.randint(1,5))
         for i in range(rng.randint(1,50))]
    x=normalize_binary(row,work=c)
    assert x==slow(row,c)
print(c)
for n in [8,32,128,512]:
    c=Counter()
    row=[('','a')]*n+[('a',)]*n
    assert normalize_binary(row,work=c)==slow(row,c)
    print(n,c)
