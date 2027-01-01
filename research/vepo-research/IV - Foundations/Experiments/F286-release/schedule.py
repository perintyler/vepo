from heapq import heapify, heappop, heappush
from itertools import combinations, product
from random import Random
rng=Random(286)
count=0
def tick(n=1):
    global count
    assert count+n<=1600000
    count+=n
def schedule(P,w,policy='oldest'):
    m=len(P[0])
    n=sum(P[-1])
    suffix=[]
    offset=[-w*n]*m
    for p in reversed(P[1:]):
        t=sum(p)
        offset=[max(old,t-w*v) for old,v in zip(offset,p)]
        suffix.append(offset)
    k=[0]*m
    last=[0]*m
    seq=[]
    admissions=0
    for b,bias in zip(P[1:],reversed(suffix)):
        if any(v<u for u,v in zip(k,b)):return
        end=sum(b)
        pending=[(1+w*k[i]+bias[i],i) for i in range(m) if b[i]>k[i]]
        if policy=='blind':pending=[(0,i) for _,i in pending]
        heapify(pending)
        ready=[]
        for s in range(len(seq)+1,end+1):
            tick()
            while pending and pending[0][0]<=s:
                _,i=heappop(pending)
                heappush(ready,(last[i] if policy!='newest' else -last[i],i))
                admissions+=1
                assert admissions<=end
            if not ready:return
            _,i=heappop(ready)
            if s-last[i]>w:return
            k[i]+=1
            last[i]=s
            seq.append(i)
            if k[i]<b[i]:
                heappush(pending,(0 if policy=='blind' else 1+w*k[i]+bias[i],i))
        assert tuple(k)==b and not ready and not pending
    if min(last)<=n-w:return
    return seq

def gap(x,y,w):
    q,r=divmod(sum(y)-sum(x),w)
    v=[b-a for a,b in zip(x,y)]
    return min(v)>=q and v.count(q)<=w-r
def path(z,m):
    p=[0]*m
    P=[tuple(p)]
    for i in z:
        p[i]+=1
        P.append(tuple(p))
    return tuple(P)
def verify(P,w,z):
    m=len(P[0])
    A=path(z,m)
    assert all(A[sum(p)]==p for p in P)
    assert all(len(set(z[j:j+w]))==m for j in range(len(z)-w+1))
loss={'newest':0,'blind':0}
witness={}
checked=positive=0
def test(P,w,compare):
    global checked,positive
    tick()
    checked+=1
    yes=all(gap(x,y,w) for x,y in combinations(P,2))
    z=schedule(P,w)
    assert (z is not None)==yes,(P,w,z)
    if yes:
        positive+=1
        verify(P,w,z)
        if compare:
            for policy in loss:
                r=schedule(P,w,policy)
                if r is None:
                    loss[policy]+=1
                    witness.setdefault(policy,(P,w,z))
                else:verify(P,w,r)
for n,m in [(7,2),(6,3),(5,4),(6,4)]:
    panels=set()
    for z in product(range(m),repeat=n):
        tick()
        p=path(z,m)
        if p[-1][-1]==0 or p[-1]!=tuple(sorted(p[-1],reverse=True)):continue
        for mask in range(1<<(n-1)):
            tick()
            panels.add((p[0],)+tuple(p[j] for j in range(1,n) if mask>>(j-1)&1)+(p[-1],))
    for P in sorted(panels):
        for w in range(m,n+1):test(P,w,True)
    print(n,m,checked,positive,loss,count,flush=True)
print(witness)
for m in (3,7,19,53):
    for j in range(140):
        w=rng.randint(m,3*m)
        h=rng.randint(1,min(w-m+1,m))
        base=list(range(m))
        rng.shuffle(base)
        z=[]
        for _ in range(10):
            for s in range(0,m,h):
                q=base[s:s+h]
                z+=rng.sample(q,len(q))
        if j%2:rng.shuffle(z)
        P=path(z,m)
        sub=tuple(p for k,p in enumerate(P) if k in (0,len(z)) or rng.random()<0.03)
        test(sub,w,False)
    print(m,checked,positive,count,flush=True)
