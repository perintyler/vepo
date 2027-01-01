from itertools import combinations
units=0
def charge(k):
    global units
    assert units+k<=750000
    units+=k
def check(q,pairs,d,ternary):
    sites=[]
    adj=[0]*q
    for j,(a,b) in enumerate(pairs):
        for i in (a,b):
            sites.append((i,j))
            adj[i]|=1<<j
    seen=set()
    plans={}
    for k in range(d+1):
        for W in combinations(sites,k):
            charge(5+3*k)
            a=b=c=e=0
            for i,j in W:
                b|=a&(1<<i)
                e|=c&(1<<j)
                a|=1<<i
                c|=1<<j
            if a not in plans:
                charge(q)
                z=0
                for i,T in enumerate(adj):
                    if a>>i&1:z|=T
                plans[a]=z
            if plans[a].bit_count()>q:return 'quota'
            assert plans[a]&c==c
            key=(a,b,c,e) if ternary else (a,c)
            if key in seen:return 'collision'
            seen.add(key)
    print(q,len(sites),len(seen),max(z.bit_count() for z in plans.values()))
    return 'ok'
for q in (6,8,10,12):
    pairs=[(i,q//2+(i+j)%(q//2)) for i in range(q//2) for j in range(q//3)]
    assert check(q,pairs,3,True)=='ok'
    assert check(q,pairs,3,False)=='collision'
assert check(6,[(0,1),(1,2),(2,0)],3,True)=='collision'
assert check(8,[(0,1),(1,2),(2,3),(3,0)],4,True)=='collision'
print('with replay',2*units)
