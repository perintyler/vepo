from itertools import product
from evidence import partition,join,full
def flags(k,h):
    parts=sorted({partition(k,enumerate(p)) for p in product(range(k),repeat=k)})
    chains=[()]
    for _ in range(h):
        chains=[f+(p,) for f in chains for p in parts if not f or join(f[-1],p)==f[-1]]
    return chains
def rank(a,p):
    r=0
    for col in range(len(a)):
        for j in range(r,len(a)):
            if a[j][col]:break
        else:continue
        a[r],a[j]=a[j],a[r]
        s=pow(a[r][col],-1,p)
        basis=[x*s%p for x in a[r]]
        for i in range(r+1,len(a)):
            m=a[i][col]
            if m:a[i]=[(x-y*m)%p for x,y in zip(a[i],basis)]
        r+=1
    return r
for k,h in [(2,6),(3,1),(3,2),(3,3),(3,4),(3,5),(4,1),(4,2),(4,3),(5,1)]:
    f=flags(k,h)
    x=[[int(all(full(join(a,b)) for a,b in zip(row,reversed(col)))) for col in f] for row in f]
    print(k,h,len(f),[rank(x.copy(),p) for p in [2,3,5,101]])
