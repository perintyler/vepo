from pathlib import Path
import hashlib
src=(Path(__file__).parent.parent/'views101/test.py').read_bytes()
assert hashlib.sha256(src).hexdigest()=='0fbcc9d7f4bb755901a1772e7056b0721a1d362460d614f2e22bf1a153a2bd8b'
exec(src.decode().split('\nfor k in range(4):')[0])
@lru_cache(None)
def route(xs,F):
    keep=()
    slots=[]
    for x in xs:
        if feasible(keep+(x,),F):
            keep+=(x,)
            slots.append(True)
        else:slots.append(False)
    matched=iter(assign(keep,F))
    return tuple(next(matched) if v else None for v in slots)
def execute(xs,F,mask,repair):
    order=route(xs,F)
    states=list(F)
    paid=[0]*3
    failed=[0]*3
    for i,x in enumerate(xs):
        j=order[i]
        if j is not None:assert not (states[j]>>x&1)
        if mask>>i&1:
            if j is not None:
                failed[x]+=1
                states[j]=0
                if repair:order=order[:i+1]+route(xs[i+1:],tuple(states))
        elif j is None:paid[x]+=1
        else:states[j]=1<<x
    target=opt(tuple(x for i,x in enumerate(xs) if not mask>>i&1),F)
    regret=tuple(a-b for a,b in zip(paid,target))
    assert all(d<=r for d,r in zip(regret,failed)),(xs,F,mask,order,regret,failed)
    return regret,tuple(failed),order
cnt=0
stats=[Counter(),Counter()]
examples={}
for n in range(7):
    starts=[q for k in range(3) for q in combinations_with_replacement(range(8),k)] if n<=4 else [(0,),(0,0),(1,2),(3,5),(0,0,0)]
    for F in starts:
        for xs in product(range(3),repeat=n):
            for mask in range(1<<n):
                prev=None
                for r in range(2):
                    regret,failed,order=execute(xs,F,mask,r)
                    if prev is not None:assert all(i<=j for i,j in zip(regret,prev))
                    prev=regret
                    stats[r][(sum(x for x in regret if x>0),sum(failed))]+=1
                    if max(regret)>0:
                        examples.setdefault((r,'positive'),(xs,F,mask,regret,failed,order))
                        if max(regret)>=2:examples.setdefault((r,'twice'),(xs,F,mask,regret,failed,order))
                cnt+=1
    print('through',n,cnt,flush=True)
print(examples)
print(stats)
size=sum(f.cache_info().currsize for f in (route,feasible,opt))
print('states',size)
assert cnt<=400000 and size<3000000
