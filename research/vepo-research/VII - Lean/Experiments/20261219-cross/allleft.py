from functools import cache
from collections import Counter

@cache
def cap(t,k):
    if k==1:
        return 2**t
    if t==0:
        return 0
    return min(2**t//k,cap(t-1,k)+cap(t-1,k-1))

def norm(c):
    return tuple(sorted(((i,j) for i,j in c.items() if i>1 and j),reverse=True))

@cache
def tryit(t,key):
    if not key:
        return None
    if not t or sum(i*j for i,j in key)>2**t:
        return t,key
    if sum(n for k,n in key)<=cap(t,key[0][0]) and key!=((key[0][0],cap(t,key[0][0])),):
        return tryit(t,((key[0][0],cap(t,key[0][0])),))
    l,r = Counter(), Counter(dict(key))
    room=2**(t-1)
    need=max(key[0][1] if len(key)>1 else 0,sum(r.values())-cap(t-1,key[-1][0]-1))
    for k,n in key:
        a=min(n,need)
        need-=a
        if a*k>room or a+sum(l.values())>cap(t-1,k):
            return t,key,"overflow"
        l[k]=a
        r[k]-=a
        room-=a*k
    for k,n in key:
        b=min(n-l[k],room)
        room-=b
        r[k]-=b
        r[k-1]+=b
    result=tryit(t-1,norm(l)) or tryit(t-1,norm(r))
    if result:
        return [key,norm(l),norm(r),result]
    return None

for t in range(2,40):
    for k in range(2,t+2):
        result=tryit(t,((k,cap(t,k)),))
        if result:
            print("failed",t,k,result)
            break
    if result:break
print(tryit.cache_info())
