from itertools import product
units=0
def charge(k):
    global units
    assert units+k<=750000
    units+=k
def paths(p):
    A=[]
    for i in range(1,len(p)):
        path=[]
        while i:
            if i in path:return None
            path.append(i)
            i=p[i]
        A.append(path)
    return sorted(A,key=len,reverse=True)
def price(C,W):
    left=C[:]
    cover=[]
    y=[]
    for w in W:
        d=min(left[i] for i in w)
        y.append(d)
        for i in w:
            left[i]-=d
            if left[i]==0 and i not in cover:cover.append(i)
    H=set(cover)
    for i in reversed(cover):
        if all(w&(H-{i}) for w in W):H.remove(i)
    assert all(w&H for w in W)
    assert all(sum(d for w,d in zip(W,y) if i in w)<=c for i,c in enumerate(C))
    assert sum(y)==sum(C[i] for i in H)
    return sum(y)
for n in range(2,7):
    total=positive=0
    for row in product(*(range(j) for j in range(1,n+1))):
        A=paths((0,)+row)
        for D in range(2,n+1):
            W=[set(r[1:D]) for r in A if len(r)>D]
            charge(3)
            for C in ([1]*(n+1),[i%3 for i in range(n+1)],[(7*i+sum(row))%5+1 for i in range(n+1)]):
                positive+=price(C,W)>0
                total+=1
    print('pricing',n,total,positive)

for n in range(2,4):
    V=list(product(range(3),repeat=n))
    Z=(0,)*n
    F=(2,)*n
    count=success=0
    for old in product(*(range(j) for j in range(1,n+1))):
        A=paths((0,)+old)
        worst=[0]*(1<<n)
        for new in product(range(n+1),repeat=n):
            charge(1)
            if paths((0,)+new) is None:continue
            charge(9**n)
            ok={v for v in V if paths((0,)+tuple((a,0,b)[s] for a,b,s in zip(old,new,v)))}
            edges=[]
            for x,y in product(V,repeat=2):
                if x>=y or any(a>b for a,b in zip(x,y)):continue
                if all(z in ok for z in product(*zip(x,y))):
                    edges.append((x,y,sum(1<<i for i,s in enumerate(y) if s==1)))
            charge(1<<n)
            for m in range(1<<n):
                d={Z:0}
                for x,y,t in edges:
                    if x in d and not t&~m:d[y]=min(d.get(y,n+1),d[x]+1)
                worst[m]=max(worst[m],d[F])
        for m,H in enumerate(worst):
            for D in range(2,n+1):
                pred=all(any(m>>(i-1)&1 for i in r[1:D]) for r in A if len(r)>D)
                assert pred==(H<=D)
                success+=pred
                count+=1
    print('universal',n,count,success)
print('units with replay',2*units)
