from itertools import product
from functools import cache
from collections import deque
count=0
def tick(n=1):
    global count
    assert count+n<=1000000
    count+=n
def add(x,y):return tuple(a+b for a,b in zip(x,y))
def search(w,cap,k,limit):
    @cache
    def trans(P,x):
        if not sum(x):return P
        tick()
        S=set()
        for i in range(3):
            if x[i]:
                y=list(x)
                y[i]-=1
                for p in trans(P,tuple(y)):
                    s=tuple(0 if j==i else v+1 for j,v in enumerate(p))
                    if max(s)<w:S.add(s)
        return tuple(sorted(s for s in S if not any(t!=s and all(a<=b for a,b in zip(t,s)) for t in S)))
    choices=sorted((p for p in product(range(cap+1),repeat=3) if 1<=sum(p)<=cap),key=sum)
    zero=(0,0,0)
    start=((zero,),zero,())
    pending=deque([(start,())])
    visited={start}
    at=count
    while pending:
        (P,v,H),trace=pending.popleft()
        U=trans(P,v)
        for x in choices:
            if count-at>=limit:
                print('capped',w,cap,k,len(visited),len(trace),count);return
            tick()
            if not trace and not x[0]>=x[1]>=x[2]:continue
            now=trans(U,x)
            prev=tuple(trans(S,x) for S in H)
            if not all(prev):continue
            for mark in range(1+int(bool(trace) and len(H)<k)):
                G=prev
                if mark:
                    merged=trans(P,add(v,x))
                    if not merged:continue
                    G=prev+(merged,)
                if any(s==now for s in G):continue
                if not now:
                    if len(G)==k:
                        print('found',w,cap,k,len(visited),count,trace+((mark,x),));return True
                    continue
                state=U,x,G
                if state not in visited:
                    visited.add(state)
                    pending.append((state,trace+((mark,x),)))
    print('exhausted',w,cap,k,len(visited),count)
for w,cap,limit in [(4,2,150000),(4,3,220000),(5,2,260000),(5,3,340000)]:
    if search(w,cap,3,limit):break
