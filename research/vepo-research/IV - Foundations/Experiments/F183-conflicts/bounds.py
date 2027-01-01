from solve import acts,split,nexts,lower
from functools import cache
units=0
def tick():
    global units
    units+=1
    if units>940000:raise RuntimeError(units)
@cache
def single(s,b):
    if lower(s)>b:return False
    if b>=sum(map(int,s)):return True
    n=len(s)
    def score(action):
        i,v=action
        return (-len(v),min(n-i,i+1),-i)
    for i,v in sorted(acts(s),key=score):
        nodes=sorted(nexts(s,v),key=lambda ls:sum(lower(t) for t in ls),reverse=True)
        for ts in nodes:
            tick()
            if not can(ts,b-1):break
        else:return True
    return False
def can(ts,b):
    if not ts:return b>=0
    if len(ts)==1:return single(ts[0],b)
    a,*z=sorted(ts,key=len)
    p=sum(lower(t) for t in z)
    for v in range(lower(a),b-p+1):
        if single(a,v):return can(z,b-v)
    return False
for n in range(23,42):
    b=n*3//4
    v=single('3'*(n-3),b)
    print(n,b,v,units,single.cache_info(),flush=True)
    if not v or units>270000:break
