from itertools import product
units=0
def charge(k):
    global units
    assert units+k<=750000
    units+=k
def deadline(n,k):return 1+(n+k-1)//(k+1)
def depths(p):
    D=[0]
    for i in range(1,len(p)):
        j=i
        for t in range(1,len(p)):
            j=p[j]
            if j==0:
                D.append(t)
                break
        else:return None
    return D
for n in range(2,7):
    V=range(1,n+1)
    charge((n+1)**n+n*(n+1)**(n-1))
    trees=0
    for row in product(range(n+1),repeat=n):
        p=(0,)+row
        D=depths(p)
        if D is None:continue
        trees+=1
        for k in range(n):
            T=deadline(n,k)
            bins=[set() for _ in range(T-1)]
            for i in V:
                if D[i]>1 and i in p:bins[D[i]%(T-1)].add(i)
            C=min(bins,key=len)
            assert len(C)<=k
            a=[0]*(n+1)
            b=a.copy()
            for i in sorted(V,key=D.__getitem__):
                if i in C:a[i],b[i]=1,T
                else:a[i]=b[i]=a[p[i]]+1
                assert a[p[i]]<b[i] and 1<=a[i]<=b[i]<=T
    assert trees==(n+1)**(n-1)
    print('trees',n,trees,n*trees)

# Monotone paths 0=old,1=fallback,2=new. Every subset is tested.
for n in range(2,6):
    charge(n*9**n)
    V=list(product(range(3),repeat=n))
    def safe(x):
        p=[0]+[(i-1,0,i+1 if i<n else 0)[s] for i,s in enumerate(x,1)]
        return depths(p) is not None
    H={x for x in V if safe(x)}
    times=[]
    for k in range(n):
        d={(0,)*n:0}
        for x in sorted(H):
            if x not in d:continue
            for y in H:
                if any(a>b for a,b in zip(x,y)):continue
                if sum(a==1 or b==1 for a,b in zip(x,y))>k:continue
                if all(z in H for z in product(*zip(x,y))):
                    d[y]=min(d.get(y,n+1),d[x]+1)
        times.append(d[(2,)*n])
        assert times[-1]==deadline(n,k)
    print('reversal',n,times)
print('units with replay',2*units)
