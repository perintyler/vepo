from random import Random
rng=Random(162)
units=swaps=cases=0
def tick(n=1):
    global units
    units+=n
    assert units<=457000
def one(s):
    global swaps,cases
    cases+=1
    n=len(s)-1
    f=[[min(j,t-1) for j in range(k)] for k,t in zip(s,s[1:])]
    live=list(range(n))
    seen=[{} for i in range(n)]
    def carry(i,j,x):
        for k in range(i,j):
            tick()
            x=f[k][x]
        return x
    def domain(i):
        l=max((k+1 for k in live if k<i),default=0)
        return {carry(l,i,x) for x in range(s[l])}
    def audit():
        possible={0}
        for i in range(n):
            tick(s[i])
            assert all(f[i][a]==b for a,b in seen[i].items())
            assert (i in live)==bool(possible-seen[i].keys())
            if i in live:
                assert possible==domain(i)
                l=max((k+1 for k in live if k<i),default=0)
                assert len(possible)==min(s[l:i+1])
                possible=set(range(s[i+1]))
            else:
                possible={seen[i][a] for a in possible}
        for i in live:
            v=domain(i)
            b=len(v)
            for j in live:
                if j<=i:continue
                v={carry(i,j,x) for x in domain(i)}
                b=min(b,len(domain(j)))
                assert len(v)==b
    audit()
    r=[0]*n
    wave=0
    while live:
        wave+=1
        retire={i for i in live if rng.randrange(3)==0} or {rng.choice(live)}
        ask=[set() for i in range(n)]
        for i in live:
            tick(s[i])
            free=domain(i)-seen[i].keys()
            ask[i]=set(range(s[i]))-seen[i].keys()
            if i not in retire:
                j=max((k+1 for k in live if k<i and k not in retire),default=0)
                image={carry(j,i,x) for x in range(s[j])}
                hole=rng.choice(sorted((free-image) or free))
                ask[i].remove(hole)
                if rng.randrange(2):
                    ask[i]={x for x in ask[i] if rng.randrange(2)}
        for i in sorted(retire):
            free=domain(i)-seen[i].keys()
            assert free
            j=next((k for k in live if k>i),None)
            if j is not None:
                holes=domain(j)-seen[j].keys()
                if j not in retire:holes-=ask[j]
                S={carry(i,j,x) for x in domain(i)}
                if not S&holes:
                    x=min(free)
                    v=carry(i,j,x)
                    u=min(holes)
                    f[i][x]=next(y for y in range(s[i+1]) if carry(i+1,j,y)==u)
                    f[j][u]=f[j][v]
                    swaps+=1
            live.remove(i)
            r[i]=wave
        for i in range(n):
            for a in ask[i]:
                tick()
                seen[i][a]=f[i][a]
        audit()
    for i in range(n):
        l=max((k+1 for k in range(i) if r[k]>=r[i]),default=0)
        assert len(seen[i])>=min(s[l:i+1])
for s in [(1,4,2,4,2,4,3,2),(1,2,7,3,6,2,8,4,2),(1,3,3,3,3,3,3),(1,7,6,5,3,2),(1,2,3,4,5,6)]:
    for _ in range(40):one(s)
print('traces',cases,'reroutes',swaps,'units',units)

