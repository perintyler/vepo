from limits import *
from itertools import combinations
def aspart(t):return tuple(map(tuple,t))
def plan(primary,others):
    needed=defaultdict(list)
    for q in others:
        extra=[i for i,(p,t) in enumerate(zip(primary,q)) if not dominates(p,t)]
        if len(extra)>1:return None
        if extra:needed[extra[0]].append(q)
    result={}
    for i,qs in needed.items():
        donors=[j for j,c in enumerate(primary) if j!=i and len(c)>1 and all(len(q[j])==1 for q in qs)]
        # The first m representatives in each block may suffice in aggregate.
        for m in range(1,max(s.bit_count() for s in primary[i])+1):
            present=sum(sum(list(bits(s))[:m]) for s in primary[i])
            if all(all(t&present for t in q[i]) for q in qs):break
        good=next((z for n in range(len(donors)+1) for z in combinations(donors,n)
                   if math.prod(len(primary[j]) for j in z)>=m),None)
        if good is None:return None
        result[i]=(good,m)
    return result
def run(fan):
    rawlow,rawhigh,top,base,P=json.loads(Path(str(fan)+'.json').read_text())
    lo={aspart(x):w for x,w in rawlow}
    hi={aspart(x):w for x,w in rawhigh}
    n=sum(hi.values())
    lb=[1]*(n+1)
    ub=[math.prod(map(len,top))]*(n+1)
    candidates=set(lo)|set(hi)|{aspart(P)}
    for x in candidates:
        c=sum(w for t,w in lo.items() if finer(t,x))
        for j in range(c):lb[j]=max(lb[j],size(x))
    for x in sorted(candidates,key=lambda t:(-size(t),t)):
        good=[t for t in hi if size(t)<=size(x) and sum(not dominates(a,b) for a,b in zip(x,t))<=1]
        extra=sorted((t for t in good if not finer(x,t)),key=lambda t:(-hi[t],-size(t),t))
        kept=[t for t in good if finer(x,t)]
        for t in extra:
            if plan(x,kept+[t]) is not None:kept.append(t)
        miss=n-sum(hi[t] for t in kept)
        for j in range(miss,n+1):ub[j]=min(ub[j],size(x))
    assert all(a<=b for a,b in zip(lb,ub))
    print('curve',fan,n,sum(a==b for a,b in zip(lb,ub)))
    print('lower',[(i,x) for i,x in enumerate(lb) if not i or lb[i-1]!=x])
    print('upper',[(i,x) for i,x in enumerate(ub) if not i or ub[i-1]!=x])
    return lb,ub
if __name__=='__main__':
    for fan in (1,10000):run(fan)
