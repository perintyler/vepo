from itertools import product
from functools import lru_cache
from fractions import Fraction as F

@lru_cache(None)
def masks(m,lens):
    words=[]
    for p in product(range(2),repeat=m):
        text=[]
        for bit,n in zip(p,lens):
            text += [0]*(2-bit)+[0,1]*n
        words.append((sum(p),set(i for i,c in enumerate(text) if c)))
    counts={2**len(words)-1:1}
    for col in set.union(*(w for k,w in words)):
        s=sum(1<<i for i,(k,w) in enumerate(words) if col in w)
        for b,v in list(counts.items()):
            if b&s:
                counts[b&s]=counts.get(b&s,0)+v
    return [(min(k for i,(k,w) in enumerate(words) if b>>i&1),max(k for i,(k,w) in enumerate(words) if b>>i&1),v) for b,v in counts.items()]

@lru_cache(None)
def row(m,d,l,r):
    return [sum(v for lo,hi,v in masks(m,lens) if lo<=l and hi>=m-(d-r)) for lens in product([3,4],repeat=m)]

def orbit(a,b,d,s,w):
    out=[0]*(2**(a+b))
    for i in range(s-w+1):
        t=0
        for x in row(a,d,i,i+w):
            for y in row(b,d,s-i-w,s-i):
                out[t]+=x*y
                t+=1
    return out

def solve(a,b,d,queries):
    table={}
    for s,w in queries:
        r=list(map(F,orbit(a,b,d,s,w)+[int(w==d)]))
        for col in sorted(table):
            if r[col]:
                r=[x-r[col]*y for x,y in zip(r,table[col])]
        k=next((j for j,x in enumerate(r) if x),None)
        if k is None:continue
        if k==len(r)-1:return 'conflict',s,w,len(table)
        table[k]=[x/r[k] for x in r]
    x=[F(0)]*2**(a+b)
    for i in sorted(table,reverse=True):
        r=table[i]
        x[i]=r[-1]-sum(y*z for y,z in zip(x,r))
    return 'success',len(table),[(i,str(y)) for i,y in enumerate(x) if y]

if __name__=='__main__':
    d=16
    for a,b in [(1,1),(2,1),(2,2),(3,1),(3,2),(3,3)]:
        for step in (1,2):
            qs=[(s,w) for s in range(d+1) for w in range(0,s+1,step)]
            print(a,b,step,solve(a,b,d,qs))

