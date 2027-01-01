from functools import cache
from collections import Counter
from grid import matching
ROWS=(5,5,6,9,10,10)
FULL=63
SIDE=(3,12)
def subs(x):
    a=x
    while True:
        yield a
        if not a:break
        a=(a-1)&x
def ids(x):return [j for j in range(6) if x>>j&1]
N=[]
D=[]
for a in range(64):
    b=0
    for i in ids(a):b|=ROWS[i]
    N.append(b)
    D.append(b.bit_count()-len(matching([ROWS[i] for i in ids(a)])))
low={(u,a):min(D[a|s] for s in subs(u)) for u in range(64) for a in subs(FULL^u)}
counts=Counter()
INF=(1000000,1000000)
plan={}
def step(key,n=1):
    counts[key]+=n
    assert counts.total()<=5000000
@cache
def edges(u,a,m):
    need=N[a]&~m
    out=[]
    for j,mask in enumerate(SIDE):
        for fresh in subs(u):
            h=[]
            for live in subs(fresh):
                step('response')
                h.append((a|live,m|(N[live]&mask)))
            for buy in subs(need&mask):
                if not (fresh|buy):continue
                step('action')
                out.append((j,fresh,buy,h))
    return out
@cache
def solve(u,a,m,b,k):
    step('nodes')
    assert solve.cache_info().currsize<=399999
    if b+low[u,a]<0:return INF
    need=N[a]&~m
    if not u and not need:return (0,0)
    if k<=0:return INF
    # even if all remaining rows die we must cover current needs
    if need.bit_count()>b+D[a] or sum(bool(need&j) for j in SIDE)>k:return INF
    if not a and k<2:return INF
    if not u and not need:return (0,0)
    best=INF
    key=(u,a,m,b,k)
    here=1<<u.bit_count()
    for j,fresh,buy,out in edges(u,a,m):
        step('trial')
        paid=buy.bit_count()
        if paid>b+low[u,a]:continue
        z=paid*here
        calls=here
        if (z,calls)>=best:continue
        for newa,newm in out:
            step('child')
            y,c=solve(u^fresh,newa,newm|buy,b-paid,k-1)
            z+=y
            calls+=c
            if (z,calls)>=best:break
        else:
            best=z,calls
            plan[key]=j,fresh,buy
    return best
def policy(k,limit):
    cost=solve(FULL,0,0,limit,k)
    if cost==INF:return None
    hist=Counter()
    table={}
    for live in range(64):
        u,a,m,b,h=FULL,0,0,limit,k
        while u or N[a]&~m:
            state=u,a,m,b,h
            j,fresh,buy=plan[state]
            table[','.join(map(str,state))]=plan[state]
            u^=fresh
            a|=fresh&live
            m|=buy|(N[fresh&live]&SIDE[j])
            b-=buy.bit_count()
            h-=1
        gap=limit-b-D[live]
        assert 0<=gap<=limit and a==live and h>=0
        hist[gap,k-h]+=1
    assert sum(gap*v for (gap,h),v in hist.items())==cost[0]-sum(D)
    return dict(calls=k,limit=limit,cost=cost,excess=cost[0]-sum(D),hist=[[g,h,v] for (g,h),v in hist.items()],plan=table)
if __name__=='__main__':
    import sys,json
    lim=int(sys.argv[1])
    print('offline',6*64+sum(D))
    for k in range(2,9):
        v=policy(k,lim)
        if v:
            print(k,v['cost'],v['excess'],len(v['plan']),v['hist'],counts,flush=True)
            with open(f'policy-{lim}-{k}.json','x') as out:json.dump(v,out,sort_keys=True)
        else:print(k,'infeasible',counts,flush=True)
    print('final',solve.cache_info(),counts)
