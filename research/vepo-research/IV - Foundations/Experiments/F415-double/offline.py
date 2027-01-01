from itertools import combinations
units=0
def charge(k):
    global units
    assert units+k<=750000
    units+=k
def check(q,core,leaves=True):
    k=q//2 if leaves else 0
    items=[((1<<i)|(1<<j),0) for i,j in core]+[(1<<i,1<<(i*k+j)) for i in range(q) for j in range(k)]
    n=len(items)
    charge(4*(1+n+n*(n-1)//2))
    plans={}
    seen=set()
    for i in range(n+1):
        for j in range(-1,i):
            if i==n and j>=0:continue
            a,b=items[i] if i<n else (0,0)
            if j!=-1:a|=items[j][0];b|=items[j][1]
            if a not in plans:
                charge(10*q+len(core))
                ids={z for z in range(q) if a>>z&1}
                if len(ids)<=2:ask=ids
                elif len(ids)==3:
                    ask=set()
                    for x,y in core:
                        if {x,y}<=ids:ask.update(ids-{x,y})
                else:ask=set()
                plans[a]=sum(((1<<k)-1)<<(v*k) for v in ask)
            if plans[a].bit_count()>q:return False
            key=(a,plans[a]&b)
            if key in seen:return False
            seen.add(key)
    assert len(seen)==1+n+n*(n-1)//2
    print(q,n,len(plans),len(seen))
    return True
for p in (2,3):
    q=2*p*p
    inc=[(p*x+(m*x+c)%p,p*p+m*p+c) for x in range(p) for m in range(p) for c in range(p)]
    assert check(q,inc)
    assert check(q,inc,False)
assert not check(3,[(0,1),(1,2),(2,0)],False)
assert not check(4,[(0,1),(1,2),(2,3),(3,0)],False)
print('including replay',units*2)
